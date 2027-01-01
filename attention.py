"""Offline decision model. Input: derived sensor observations. Output: yaw proposals."""
from collections import deque
from dataclasses import dataclass
from math import inf, isfinite
from typing import Iterable, Iterator


@dataclass(frozen=True)
class Sample:
    ms: float
    speech: bool
    audio: str
    a: float | None
    b: float | None
    visual: float | None


@dataclass(frozen=True)
class Policy:
    required_hits: int = 3
    maximum_geometry_error_deg: float = 10
    face_heading_offset_deg: float = -4
    window_ms: float = 600
    heading_tolerance_deg: float = 8
    disagreement_lockout_ms: float = 1500
    speech_latch_ms: float = 800
    mode: str = "fusion"

    def __post_init__(self):
        if type(self.required_hits) is not int or self.required_hits < 1:
            raise ValueError("required_hits must be a positive integer")
        if self.mode not in {"fusion", "vision", "sound", "ignore_speech"}:
            raise ValueError("unknown evidence mode")
        for key, value in vars(self).items():
            if key != "mode" and (not isfinite(value) or
                                  (key != "face_heading_offset_deg" and value < 0)):
                raise ValueError(key)


def distance(a: float, b: float) -> float:
    """Shortest angular distance, including across the ±180° seam."""
    return abs((a - b + 180) % 360 - 180)


def candidate(s: Sample, p: Policy) -> tuple[str, float | None]:
    face = None if s.visual is None else s.visual + p.face_heading_offset_deg
    if p.mode == "vision":
        return ("match", face) if face is not None else ("fault", None)
    if s.audio == "fault":
        return "fault", None
    if s.audio == "idle":
        return "idle", None
    if p.mode == "sound":
        return ("match", s.a) if s.a is not None else ("idle", None)
    if face is None:
        return "fault", None
    matches = sum(distance(face, h) <= p.maximum_geometry_error_deg
                  for h in (s.a, s.b) if h is not None)
    if matches == 0:
        return "disagree", None
    if matches > 1:
        return "ambiguous", None
    return "match", face


@dataclass(frozen=True)
class Decision:
    ms: float
    reason: str
    target: float | None = None


def replay(samples: Iterable[Sample], p: Policy = Policy()) -> Iterator[Decision]:
    """Reset all state per trial. No condition labels or reference angles enter here."""
    hits: deque[tuple[float, float]] = deque()
    last_speech = blocked_until = last_change = last_confirmed = previous = -inf
    yaw = 0.0
    unimodal = p.mode in {"vision", "sound"}
    for s in samples:
        t = s.ms
        if (not isfinite(t) or t < 0 or t <= previous or
                s.audio not in {"idle", "track", "fault"} or
                any(x is not None and not isfinite(x) for x in (s.a, s.b, s.visual))):
            raise ValueError("invalid observation or non-increasing trial clock")
        previous = t
        if s.speech or p.mode == "ignore_speech":
            last_speech = t
        reason, heading = candidate(s, p)
        if unimodal and heading is None:
            hits.clear()
        elif reason in {"disagree", "fault"}:
            hits.clear()
            last_speech = -inf
            if reason == "disagree":
                blocked_until = t + p.disagreement_lockout_ms
        while hits and t - hits[0][0] > p.window_ms:
            hits.popleft()
        if t < blocked_until:
            reason = "lockout"
        elif heading is not None:
            if p.mode != "vision" and t - last_speech > p.speech_latch_ms:
                reason = "no_recent_speech"
            else:
                hits.append((t, heading))
                count = sum(distance(h, heading) <= p.heading_tolerance_deg for _, h in hits)
                reason = "confirmed" if count >= p.required_hits else "pending"

        # Simulate the downstream controller's memory, including recentering.
        # Only a new off-centre target counts in the study outcome.
        target = None
        if reason == "confirmed":
            assert heading is not None
            last_confirmed = t
            bounded = max(-20.0, min(20.0, (heading + 180) % 360 - 180))
            if abs(bounded - yaw) <= 3:
                reason = "aligned"
            elif t - last_change < 2000:
                reason = "cooldown"
            else:
                yaw = target = bounded
                last_change = t
                reason = "propose"
        elif (reason not in {"fault", "ambiguous", "disagree", "lockout"}
              and abs(yaw) > 3 and t - last_confirmed >= 1500 and t - last_change >= 2000):
            yaw = 0.0
            last_change = t
            reason = "recenter"
        yield Decision(t, reason, target)
