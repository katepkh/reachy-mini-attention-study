"""Read the original Stage 3V evidence directory. Emit only allowlisted numeric fields."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path


def csv_text(rows):
    output = io.StringIO()
    csv.writer(output, lineterminator="\n").writerows(rows)
    return output.getvalue()


def extract(evidence):
    source = evidence / "stage3v_v3"
    analysis = evidence / "analysis"
    validation = json.loads((analysis / "stage3v_confirmation_validation_v3.json").read_bytes())
    report = json.loads((analysis / "stage3v_trial_robustness_v1.json").read_bytes())
    accepted = json.loads((source / "progress.json").read_bytes())["accepted_csv_files"]
    if len(accepted) != 18 or [r["file"] for r in report["sources"]] != accepted:
        raise ValueError("unexpected accepted list")
    if validation["policy_fingerprint"] != report["frozen_policy"]["fingerprint"]:
        raise ValueError("inconsistent policy records")
    observations = [["trial", "ms", "speech", "audio", "a_deg", "b_deg", "visual_deg"]]
    updates = [["trial", "row", "detector_update"]]
    ledger = [["trial", "attempt", "condition", "disposition", "position_ok", "speech_or_playback_ok"]]
    counts = Counter()
    for path in sorted(source.glob("*.csv")):
        review = json.loads(path.with_name(path.stem + "_compliance.json").read_bytes())
        step = int(review["step_index"])
        if not 1 <= step <= 18 or review["protocol_fingerprint"] != validation["protocol_fingerprint"]:
            raise ValueError("unexpected trial or protocol")
        ok = path.name == accepted[step-1]
        if review["verdict"] != ("COMPLIANT" if ok else "NONCOMPLIANT"):
            raise ValueError("review disagrees with acceptance list")
        counts[step] += 1
        condition = "live" if step <= 12 else "silent" if step <= 14 else "phone_opposite"
        ledger.append([step, counts[step], condition, "accepted" if ok else "noncompliant",
                       int(review["position_instruction_followed"]),
                       int(review["speech_or_playback_instruction_followed"])])
    if len(ledger) != 22 or len(counts) != 18:
        raise ValueError("expected 21 attempts for 18 steps")
    for i, name in enumerate(accepted, 1):
        payload = (source / name).read_bytes()
        if hashlib.sha256(payload).hexdigest() != report["sources"][i-1]["sha256"]:
            raise ValueError(f"source checksum mismatch in trial {i}")
        ids = {}
        for j, row in enumerate(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))), 1):
            t = float(row["elapsed_ms"])
            if j == 1:
                start = t
            tracked = (row["acoustic_state"] == "TRACKING_AXIS" and
                       float(row["acoustic_confidence"]) >= 0.60)
            if row["http_status"] != "200":
                raise ValueError("unexpected network status in this archive")
            visible = (row["face_count"] == "1" and float(row["face_confidence"]) >= 0.55
                       and 0 <= float(row["face_age_ms"]) <= 1500)
            visual = -float(row["face_heading_deg"]) if visible else None
            observations.append([i, round(t-start, 6), int(row["speech_detected"] == "True"),
                                 "track" if tracked else "idle",
                                 float(row["hypothesis_a_deg"]) if tracked else None,
                                 float(row["hypothesis_b_deg"]) if tracked else None, visual])
            # Within-trial grouping only. No absolute times or hardware IDs leave the archive.
            if visible:
                key = (round(t-float(row["face_age_ms"]), 5), visual, float(row["face_confidence"]))
                updates.append([i, j, ids.setdefault(key, len(ids)+1)])
    return {"observations.csv": csv_text(observations), "attempt_ledger.csv": csv_text(ledger),
            "updates.csv": csv_text(updates),
            "source.json": json.dumps(dict(protocol=validation["protocol_fingerprint"],
                                           policy=validation["policy_fingerprint"],
                                           source_bundle=report["source_bundle_sha256"]),
                                      indent=2, sort_keys=True) + "\n"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("destination", type=Path, help="new empty directory outside the study")
    args = parser.parse_args()
    outputs = extract(args.evidence)
    args.destination.mkdir(parents=True, exist_ok=False)
    for name, text in outputs.items():
        (args.destination / name).write_text(text, encoding="utf-8", newline="\n")
