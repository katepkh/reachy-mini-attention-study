"""Run the held-out policy and diagnostic comparisons using the standard library."""
import argparse
import csv
from dataclasses import dataclass, replace
from math import isfinite, sqrt
from pathlib import Path
from statistics import median
from typing import Iterable

from attention import Policy, Sample, replay

ROOT = Path(__file__).resolve().parent
VARIANTS = {
    "full_frozen_v3": Policy(),
    "single_frame_audio_visual": Policy(required_hits=1),
    "audio_visual_without_speech_gate": Policy(mode="ignore_speech"),
    "visual_only_temporal": Policy(mode="vision"),
    "audio_only_front_hypothesis": Policy(mode="sound"),
}


def read(name):
    with (ROOT / "data" / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def validate_sample(s):
    if (s.audio not in {"idle", "track", "fault"} or
            any(x is not None and not isfinite(x) for x in (s.a, s.b, s.visual)) or
            not isfinite(s.ms) or s.ms < 0):
        raise ValueError("invalid observation")
    if (s.a is not None, s.b is not None) != (s.audio == "track",) * 2:
        raise ValueError("tracking status and angle fields disagree")


def load():
    records = {}
    for r in read("observations.csv"):
        angles = [float(r[k]) if r[k] else None for k in ("a_deg", "b_deg", "visual_deg")]
        sample = Sample(float(r["ms"]), {"0": False, "1": True}[r["speech"]], r["audio"], *angles)
        validate_sample(sample)
        records.setdefault(int(r["trial"]), []).append(sample)
    if set(records) != set(range(1, 19)):
        raise ValueError("expected trial IDs 1–18")
    trials = []
    for i, r in enumerate(read("trials.csv"), 1):
        if i not in records:
            raise ValueError("extra trial metadata")
        rows = records[i]
        expected = "live" if i <= 12 else "silent" if i <= 14 else "phone_opposite"
        mark = float(r["face_deg"])
        sound = float(r["sound_deg"]) if r["sound_deg"] else None
        if (r["condition"] != expected or
                mark != ((-20, -10, 10, 20)[(i-1) % 4] if i <= 12 else (-20 if i % 2 else 20)) or
                sound != {"live": mark, "silent": None, "phone_opposite": -mark}[expected] or
                any(b.ms <= a.ms for a, b in zip(rows, rows[1:]))):
            raise ValueError(f"schedule or clock mismatch in trial {i}")
        if int(r["trial"]) != i or len(rows) != int(r["samples"]) or rows[0].ms != 0:
            raise ValueError(f"invalid trial {i}")
        trials.append(Trial(i, r["condition"], float(r["face_deg"]), tuple(rows)))
    if len(trials) != len(records):
        raise ValueError("trial metadata missing")
    return trials


@dataclass(frozen=True)
class Trial:
    index: int
    condition: str
    mark: float
    rows: tuple[Sample, ...]


@dataclass(frozen=True)
class Outcome:
    trial: int
    condition: str
    latency: float | None
    first: float | None
    wrong_sign: int
    max_error: float | None


def score(trial: Trial, policy: Policy) -> Outcome:
    proposals = [d for d in replay(trial.rows, policy) if d.target is not None]
    live = trial.condition == "live"
    errors = [abs(d.target - trial.mark) for d in proposals] if live else []
    return Outcome(trial.index, trial.condition,
                   proposals[0].ms if proposals else None,
                   proposals[0].target if proposals else None,
                   sum(d.target * trial.mark < 0 for d in proposals) if live else 0,
                   max(errors, default=None))


def wilson(k, n):
    """Nominal 95% interval. Repeated trials share one operator and site."""
    if not 0 <= k <= n or not n:
        raise ValueError("invalid binomial counts")
    z = 1.959963984540054
    centre = (k + z*z/2) / (n + z*z)
    width = z * sqrt(k*(1-k/n) + z*z/4) / (n + z*z)
    return max(0, centre - width), min(1, centre + width)


def summary(outcomes: Iterable[Outcome]):
    selected = [o for o in outcomes if o.first is not None]
    live = [o for o in selected if o.condition == "live"]
    return dict(live=len(live), controls=len(selected)-len(live),
                phone=sum(o.condition == "phone_opposite" for o in selected),
                silent=sum(o.condition == "silent" for o in selected),
                wrong_trials=sum(o.wrong_sign > 0 for o in live),
                wrong_sign=sum(o.wrong_sign for o in live),
                median_ms=median(o.latency for o in live) if live else None,
                max_error_deg=max((o.max_error for o in live), default=None))


def shortest_span(t, count=5):
    """Minimum elapsed ms spanning count consecutive recorded updates."""
    return min(b.ms-a.ms for a, b in zip(t.rows, t.rows[count-1:]))


def first_support(t):
    """Indices (one-based) of matching updates supporting the first pre-set proposal."""
    from attention import distance
    matches = []
    p = Policy()
    for index, (row, decision) in enumerate(zip(t.rows, replay(t.rows, p)), 1):
        if decision.reason in {"fault", "lockout", "disagree"}:
            matches.clear()
        if decision.reason in {"pending", "propose"}:
            matches.append((index, row))
        if decision.reason == "propose":
            return [j for j, m in matches if row.ms-m.ms <= p.window_ms and
                    distance(m.visual, row.visual) <= p.heading_tolerance_deg]
    return []


def diagnostics(trials):
    live = [t for t in trials if t.condition == "live"]
    ids = {(int(r["trial"]), int(r["row"])): int(r["detector_update"])
           for r in read("updates.csv")}
    support = {t.index: [ids[t.index, j] for j in first_support(t)] for t in live}
    times = {t.index: score(t, Policy()).latency for t in live}
    def savings(policy):
        return {t.index: times[t.index] - score(t, policy).latency for t in live}
    return dict(min_span=min(shortest_span(t) for t in live),
                reuse=[i for i, group in support.items() if len(set(group)) < len(group)],
                support=support, paired=savings(Policy(2)),
                speech=savings(Policy(mode="ignore_speech")),
                distinct=len({p for _, _, p in settings()}))


def settings():
    for key, policy in VARIANTS.items():
        yield "variant", key, policy
    for angle in (6., 8., 10., 12., 14.):
        for hits in range(1, 6):
            yield "grid", f"{angle}/{hits}", Policy(hits, angle)
    for field, values in {
        "face_heading_offset_deg": (-6, -5, -4, -3, -2),
        "maximum_geometry_error_deg": (6, 8, 10, 12, 14),
        "required_hits": (1, 2, 3, 4, 5),
        "window_ms": (400, 600, 800, 1000),
        "heading_tolerance_deg": (4, 6, 8, 10, 12),
        "disagreement_lockout_ms": (0, 750, 1500, 2250),
        "speech_latch_ms": (0, 400, 800, 1200, 1600),
    }.items():
        for value in values:
            key = str(value) if field == "required_hits" else str(float(value))
            yield "sensitivity", f"{field}/{key}", replace(Policy(), **{field: value})


def speech_sensitivity(trials):
    """Post-hoc interaction check, separate from the 63 archived comparisons."""
    archived = {p for _, _, p in settings()}
    for lifetime in (0, 400, 600, 800, 900, 1200, 1600):
        for hits in (1, 2, 3):
            policy = Policy(required_hits=hits, speech_latch_ms=lifetime)
            status = ("pre-set" if policy == Policy() else
                      "archived exploratory" if policy in archived else "new exploratory")
            yield dict(setting=f"{lifetime} ms / {hits}   {status}",
                       speech_latch_ms=lifetime, hits=hits,
                       **summary(score(t, policy) for t in trials))


def compare(trials):
    for group, key, policy in settings():
        yield dict(group=group, setting=key, **summary(score(t, policy) for t in trials))


def show(rows):
    print(f"{'Policy':36} {'Live':>6} {'Wrong*':>7} {'Phone':>6} {'Silent':>7} {'Median':>10} {'Max error':>10}")
    for row in rows:
        ms, err = row["median_ms"], row["max_error_deg"]
        latency = "—" if ms is None else f"{ms/1000:.3f} s"
        error = "—" if err is None else f"{err:.3f}°"
        print(f"{row['setting']:36} {row['live']:3}/12 {row['wrong_trials']:7} "
              f"{row['phone']:4}/4 {row['silent']:5}/2 {latency:>10} {error:>10}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hits", type=int, choices=range(1, 6), default=3)
    parser.add_argument("--angle", type=float, default=10, help="audio/vision tolerance in degrees")
    parser.add_argument("--trace", type=int, choices=range(1, 19), help="show every decision for one trial")
    parser.add_argument("--export", type=Path, help="write all 63 comparisons to a new CSV")
    parser.add_argument("--speech-sensitivity", action="store_true",
                        help="compare speech flag lifetimes and match counts at 10 degrees")
    args = parser.parse_args()
    trials = load()
    policy = Policy(args.hits, args.angle)
    if args.trace:
        for d in replay(trials[args.trace - 1].rows, policy):
            print(f"{d.ms:10.3f} ms  {d.reason:20}", "" if d.target is None else f"{d.target:+.3f}°")
        return
    if args.speech_sensitivity:
        print("Speech flag lifetime / matches required. Retrospective comparison at 10 degrees.")
        print("Live, playback and silence count trials with proposals. Wrong* counts live trials")
        print("with a wrong direction. Median time and maximum error cover live proposals.")
        show(speech_sensitivity(trials))
        return
    table = list(compare(trials))
    if args.export:
        with args.export.open("x", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=list(table[0]))
            writer.writeheader()
            writer.writerows(table)
    print("Trials with a proposal. Median time and maximum error use live proposals only.")
    print("* Live trials with any wrong-direction proposal. Time starts at first observation.")
    show(table[:5])
    print("\nSweep at the pre-set 10° tolerance, listed as degrees/hits")
    show(r for r in table if r["group"] == "grid" and r["setting"].startswith("10.0/"))
    outcomes = [score(t, policy) for t in trials]
    print("\nRequested setting")
    show([dict(setting=f"{args.angle:g}° / {args.hits} hit(s)", **summary(outcomes))])
    for label, key, n in [("Live", "live", 12), ("Pooled controls", "controls", 6), ("Playback", "phone", 4)]:
        low, high = wilson(summary(outcomes)[key], n)
        print(f"{label} nominal 95% Wilson interval: {low:.1%} to {high:.1%}")
    audit = diagnostics(trials)
    print(f"Minimum live five-update span: {audit['min_span']:.1f} ms (window 600 ms)")
    print("Inferred detector reuse at first proposal in trials:", audit["reuse"])
    print(f"Paired median saving at two matches: {median(audit['paired'].values())/1000:.2f} s")
    changed = [x for x in audit["speech"].values() if x != 0]
    print(f"Removing speech check changed {len(changed)} live times by up to {max(map(abs, changed))/1000:.2f} s")
    print(f"{len(table)} comparisons, {audit['distinct']} distinct settings.")
    print("One operator, one setup. Offline replay only.")


if __name__ == "__main__":
    main()
