# Experimental protocol and reproducibility

## Which trials are included?

The project ran from August to November 2026. The count of 66 describes the breadth of the work. Each protocol addressed a different question. Pooling the five protocols into one performance estimate would be misleading.

| Protocol | Analysed trials | Scope |
|:--|--:|:--|
| Initial passive audio-visual matrix | 15 | Exploratory observations |
| Horizontal off-axis evaluation | 18 | **Included here** |
| Passive vertical cue tests | 9 | Cue transitions and controls |
| Laptop synchrony pilot 1 | 12 | Rejected the initial visual measurement method |
| Laptop synchrony pilot 2 | 12 | Identified a candidate for later evaluation |

In the horizontal test, one operator stood one metre from the robot at marked positions. Live speech was repeated three times at −20°, −10°, +10° and +20°. Silent trials used the two outer marks. In four playback controls, the operator stood silently at one outer mark with speech playing from a phone at the opposite mark. Positive yaw is right in the test diagram.

The original protocol accepted 18 of 21 attempts. Trial 17 superseded one attempt and trial 18 superseded two. Position and speech/playback requirements were unconfirmed in all three. Only accepted observations are included. Exclusions cannot be re-adjudicated from these files. Repeated measurements on one operator, robot and site constrain inference.

## Replay boundary

The decision rule was fixed before the horizontal evaluation. This package reconstructs it from derived samples. It starts after feature extraction. An independent reader can reproduce the decisions and parameter comparisons, but cannot estimate raw camera or microphone quality from this extract.

1. Express face position in the test frame, then apply a −4° calibration. Retain a single usable face with confidence ≥0.55 and age between 0 and 1,500 ms. Audio tracking requires a valid sample, a tracked axis and confidence ≥0.60.
2. Require exactly one of the acoustic direction hypotheses to fall within 10° of the face using circular distance. The calibrated visual angle supplies the target. A disagreement clears past matches and speech evidence and starts a 1,500 ms lockout. An ambiguous match supplies no target.
3. A positive speech flag remains eligible for 800 ms. Among matches in a 600 ms window, require three within 8° of the current heading, counting the current observation. These samples can reuse the same camera observation.
4. A software-only controller limits yaw to ±20°, suppresses changes of 3° or less and enforces 2,000 ms between state changes. A simulated return to centre after 1,500 ms without confirmation respects the cooldown and fault checks. It changes simulated state without counting as a new turn proposal. State resets at each trial.

The single-match variant changes only the hit count. The speech ablation forces the speech flag on. The vision baseline uses calibrated visual headings. The sound baseline assumes the front acoustic hypothesis and requires recent speech. Both single-modality baselines require temporal agreement and clear history when their signal drops. These exploratory variants differ in available information. They do not isolate causal effects.

## Data dictionary

[observations.csv](data/observations.csv) contains only decision inputs and trial indices. Times reset to zero at the first sample of each trial.

| Field | Meaning |
|:--|:--|
| trial, ms | Study index and relative milliseconds, rounded to six decimal places |
| speech | Recorded speech detection flag, 0 or 1 |
| audio | track for accepted acoustic tracking, idle otherwise, fault for invalid input |
| a_deg, b_deg | Acoustic headings while tracking. Blank means absent |
| visual_deg | Visual angle after sign conversion and before the calibration offset. Blank means unusable |

[trials.csv](data/trials.csv) contains the study labels, reference outcomes and sample counts. The scoring code uses condition and marked face angle only after generating proposals. The phone direction is a protocol label. No reference outcome is an input to the policy.

[reference.csv](data/reference.csv) preserves aggregate values from the original analysis. There are five policy variants, 25 tolerance/hit combinations and 33 one-factor sensitivity settings. Some repeat the pre-set rule. These are replays of the same trials. Only the tests read this file. Blank timing and error cells mean there was no eligible live target.

## Metrics

The unit of analysis is the trial. A single false proposal makes the whole control trial a failure. Wrong-sign counts refer to individual proposals. Maximum absolute error uses all proposed live targets against the marked heading. These are bounded software targets. No motion commands were sent.

Timing uses the first recorded observation as zero. For the pre-set rule the live times range from 2.10 to 10.66 seconds. The median hides substantial variation. A two-sided Wilson interval gives a descriptive sensitivity check for small counts. Shared participant and environment effects are outside that model.

## Verification

Run `python -m unittest discover -s tests -v` from the root. The tests compare individual directions, decisions, latency and maximum error with the accepted trial log. They also verify five metrics across all 63 archived rows. Rounded individual values use a tolerance of 0.000001 seconds or degrees and comparisons use 0.00001 milliseconds or degrees.

Run `python figure.py` and `python explorer.py` to rebuild the SVG and local HTML explorer. The PNG is a pre-rendered copy of the SVG for sharing. The HTML contains derived replay results for 25 combinations and runs entirely in the browser. The Python code performs the actual replay.
