"""Run the held-out policy and diagnostic comparisons using the standard library."""
import argparse
import csv
from dataclasses import dataclass, replace
from math import sqrt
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


def load():
    records = {}
    for r in read("observations.csv"):
        angles = [float(r[k]) if r[k] else None for k in ("a_deg", "b_deg", "visual_deg")]
        sample = Sample(float(r["ms"]), {"0": False, "1": True}[r["speech"]], r["audio"], *angles)
        records.setdefault(int(r["trial"]), []).append(sample)
    if set(records) != set(range(1, 19)):
        raise ValueError("expected trial IDs 1–18")
    trials = []
    for i, r in enumerate(read("trials.csv"), 1):
        rows = records[i]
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
                wrong_sign=sum(o.wrong_sign for o in live),
                median_ms=median(o.latency for o in live) if live else None,
                max_error_deg=max((o.max_error for o in live), default=None))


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


def compare(trials):
    for group, key, policy in settings():
        yield dict(group=group, setting=key, **summary(score(t, policy) for t in trials))


def show(rows):
    print(f"{'Policy':36} {'Live':>6} {'Control':>8} {'Median':>10} {'Max error':>10}")
    for row in rows:
        ms, err = row["median_ms"], row["max_error_deg"]
        latency = "—" if ms is None else f"{ms/1000:.3f} s"
        error = "—" if err is None else f"{err:.3f}°"
        print(f"{row['setting']:36} {row['live']:3}/12 {row['controls']:6}/6 {latency:>10} {error:>10}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hits", type=int, choices=range(1, 6), default=3)
    parser.add_argument("--angle", type=float, default=10, help="audio/vision tolerance in degrees")
    parser.add_argument("--trace", type=int, choices=range(1, 19), help="show every decision for one trial")
    parser.add_argument("--export", type=Path, help="write all 63 comparisons to a new CSV")
    args = parser.parse_args()
    trials = load()
    policy = Policy(args.hits, args.angle)
    if args.trace:
        for d in replay(trials[args.trace - 1].rows, policy):
            print(f"{d.ms:10.3f} ms  {d.reason:20}", "" if d.target is None else f"{d.target:+.3f}°")
        return
    table = list(compare(trials))
    if args.export:
        with args.export.open("x", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=list(table[0]))
            writer.writeheader()
            writer.writerows(table)
    print("Trials with a proposal. Median time and maximum error use live proposals only.")
    show(table[:5])
    print("\nSweep at the pre-set 10° tolerance, listed as degrees/hits")
    show(r for r in table if r["group"] == "grid" and r["setting"].startswith("10.0/"))
    outcomes = [score(t, policy) for t in trials]
    print("\nRequested setting")
    show([dict(setting=f"{args.angle:g}° / {args.hits} hit(s)", **summary(outcomes))])
    for label, key, n in [("Live", "live", 12), ("Control", "controls", 6)]:
        low, high = wilson(summary(outcomes)[key], n)
        print(f"{label} nominal 95% Wilson interval: {low:.1%} to {high:.1%}")
    print("One operator, one setup. Offline replay only.")


if __name__ == "__main__":
    main()
