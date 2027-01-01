# Experimental protocol and reproducibility

## Which trials are included?

The project ran from August to November 2026. The five selected protocols below account for 66 analysed trials. Other attempts and hardware checks are outside this count. Each protocol addressed a different question. Pooling the five protocols into one performance estimate would be misleading.

| Protocol | Analysed trials | Scope |
|:--|--:|:--|
| Initial passive audio-visual matrix | 15 | Exploratory observations |
| Horizontal off-axis evaluation | 18 | **Included here** |
| Passive vertical cue tests | 9 | Cue transitions and controls |
| Laptop synchrony pilot 1 | 12 | Rejected the initial visual measurement method |
| Laptop synchrony pilot 2 | 12 | Identified a candidate for later evaluation |

In the horizontal test, one operator stood one metre from the robot at marked positions. Live speech was repeated three times at −20°, −10°, +10° and +20°. Silent trials used the two outer marks. In four playback controls, the operator stood silently at one outer mark with speech playing from a phone at the opposite mark. Positive yaw is right in the test diagram.

The original protocol accepted 18 of 21 attempts. Trial 17 superseded one attempt and trial 18 superseded two. The original reviews recorded all three as noncompliant on both position and speech/playback instructions. Four of seven playback attempts were accepted. The fixed order (live, silence, playback) confounds condition with time. Playback beside the face was never evaluated. Only accepted observations are included. Exclusions cannot be re-adjudicated from these files. Repeated measurements on one operator, robot and site constrain inference.

## Measurement decision

In the first laptop synchrony pilot (4 September), 0 of 240 predeclared settings passed the selection rule. The fixed mouth-region signal could respond to changes unrelated to speaking. I rejected that measurement method. The capture repeated for one scheduled trial gave the same rejection outcome under either inclusion choice. The second pilot nominated a candidate for later testing. Neither pilot contributed rows to this replay.

## Motion decision

An earlier physical pilot failed its mechanical check. Subsequent component checks of stock turning, face-following and the chime were separate. On 24 November a **different laptop cue**, using its own camera and microphone, triggered a fixed +15° turn on Reachy. It did not estimate speaker direction or run the horizontal study policy.

| Check | Recorded body-relative head yaw | Disposition |
|:--|:--|:--|
| Integrated live attempt | +8.85° at the early check | Stopped outside the ±5° tolerance |
| Later read, no new command | +15.95° | Time to reach the target unknown. The original failure stands |
| Motion only, 1.5 s command | About +7.9° | Outside tolerance over the observation window |
| Motion only, 3 s command after reset | About +7.1° | Same outcome on the same robot |

I paused integration. The turn, hold, chime and return sequence never completed in a live trial. There was no integrated phone-playback outcome. The discrepancy remains unexplained. Before resuming I would require repeatable endpoint measurements within the specified time and tolerance. These summaries describe project history from separate records, outside the public replay.

## Replay boundary

```mermaid
flowchart TD
  subgraph Replay["Offline replay of derived observations"]
    A[Acoustic hypotheses] --> G[Unique sound and face agreement]
    V[Calibrated visual heading] --> G
    G --> C[Speech check and temporal consensus]
    S[Recent speech flag] --> C
    C --> P[Software controller]
    P --> Y[Propose a target]
    P --> N[Withhold]
  end
  Y --> E[Trial scoring]
  N --> E
  L[Condition and marked position] --> E
```

The diagram shows the pre-set fusion path. The label file enters scoring only. No motor interface is present.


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

[reference.csv](data/reference.csv) preserves aggregate values from the original analysis. There are five policy variants, 25 tolerance/hit combinations and 33 one-factor sensitivity settings. There are 46 distinct settings after overlaps. These are replays of the same trials. Only the tests read this file. Blank timing and error cells mean there was no eligible live target.

## Policy comparison

Only the three-match rule at 10° was set before testing. All other rows are retrospective. Live coverage counts trials with a proposal, including any with wrong-direction proposals. Phone and silence columns count trials with false proposals. Error is the maximum absolute software target error across all live proposals. Time is the median time to first software proposal on responding live trials.

| Policy | Live trials with a proposal | Live trials with wrong direction | Opposite phone | Silence | Time | Error |
|:--|--:|--:|--:|--:|--:|--:|
| **Three matches (pre-set)** | **12/12** | **0** | **0/4** | **0/2** | **3.03 s** | **2.65°** |
| Two matches | 12/12 | 0 | 0/4 | 0/2 | 2.40 s | 2.65° |
| One match | 12/12 | 0 | 1/4 | 1/2 | 2.24 s | 2.63° |
| Speech check disabled | 12/12 | 0 | 0/4 | 0/2 | 3.03 s | 2.65° |
| Vision only | 12/12 | 0 | 4/4 | 2/2 | 0.31 s | 2.39° |
| Audio only, front hypothesis | 12/12 | 3 | 3/4 | 1/2 | 2.29 s | 37.04° |

The audio baseline made four wrong-direction proposals across trials 1, 5 and 10. The one-match errors came from silent trial 14 and playback trial 16. In trial 16 the speech flag was still eligible at 10.942 s. The next update fell outside the speech window.

Disabling the speech check left coverage and control rejection unchanged but brought first proposals forward on trials 3, 4, 7, 11 and 12 by up to 2.61 s. These data cannot resolve the value of the check in other environments.

## Speech timing and repeated agreement

How long should an earlier speech flag count as evidence? This retrospective check varies that lifetime and the number of required matches together. The match window stays at 600 ms and the angular tolerance at 10°. Each cell counts **control trials with a false proposal out of six**. All nine settings below proposed in all 12 live trials with no wrong-direction proposals.

| Speech flag lifetime | One match | Two matches | Three matches |
|:--|--:|--:|--:|
| 600 ms | 0 | 0 | 0 |
| 800 ms (original lifetime) | 2 | 0 | **0 (pre-set)** |
| 900 ms | 2 | 2 | 0 |

The two affected controls were silence in trial 14 and opposite-side playback in trial 16. In each case the detector had flagged speech earlier. The following ages are measured from that flag. The first update met the one-match rule at the original 800 ms lifetime. At the next update the geometry still agreed, but the flag was too old.

| Trial | First eligible match for the one-match proposal | Age of flag | Next update | Age of flag |
|:--|--:|--:|--:|--:|
| 14 | 8.783 s | 639 ms | 9.003 s | 859 ms |
| 16 | 10.942 s | 789 ms | 11.029 s | 875 ms |

At 600 ms both initial flags were already too old. At 900 ms both second matches were eligible. The result depends on both settings. A positive detector flag alone cannot establish who spoke or what caused the flag.

Run `python study.py --speech-sensitivity` to inspect all 21 combinations, including cases with missed live trials. Seven settings overlap the 63 archived comparisons and 14 are additional. This analysis used the same trials after inspecting the outcomes. It cannot establish an optimal setting or provide independent validation.

## Timing

The clock starts at the first observation and includes waiting before speech. Two matches led three on all 12 live trials. The median of the 12 paired differences is 0.20 s. Subtracting the two group medians gives 0.63 s, a different statistic.

| Trial | Second hit | Next recorded update | First three-hit proposal | Difference |
|:--|--:|:--|--:|--:|
| 3 | 1.468 s | 1.671 s, visual input unavailable | 3.479 s | 2.01 s |
| 11 | 5.475 s | 5.676 s, speech evidence expired | 8.289 s | 2.81 s |

In each case the pre-set rule had to wait for a later opportunity. The gap includes time without eligible evidence. The [explorer](https://katepkh.github.io/reachy-mini-attention-study/) shows all paired times and the decision traces.

## Sampling and detector reuse

Five consecutive recorded updates spanned at least 629.8848 ms in the live data. No live trial could satisfy five matches within 600 ms even with perfect agreement. This concerns the recorded decision stream only. It establishes neither camera frame rate nor the value of widening the window.

In trials 4, 7, 8, 9 and 12 the first proposal appears to reuse a detector update. In trial 12 all three hits share one inferred update. The extraction groups logged elapsed time minus face age (rounded to five decimal places in ms) together with matching heading and confidence. [Update groups](data/updates.csv) are local to each trial, with one-based row numbers and only usable detections. These reconstructed groups cannot establish physical camera exposures without frame IDs. The replay never uses group IDs to decide.

For a fresh comparison I would fix both policies in advance, randomise condition order, record speech onset and detector IDs, vary speakers and rooms, and include playback beside the face. Compare paired timings only alongside coverage, wrong direction and each control type. The current study has no independent validation of the two-match candidate.

## Metrics

The unit of analysis is the trial. A single false proposal makes the whole control trial a failure. Wrong-sign counts refer to individual proposals. Maximum absolute error uses all proposed live targets against the marked heading. These are bounded software targets. No motion commands were sent.

Timing uses the first recorded observation as zero. For the pre-set rule the live times range from 2.10 to 10.66 seconds. The median hides substantial variation. A two-sided Wilson interval gives a descriptive sensitivity check for small counts. The upper limits for zero observed false proposals are 39.0% for the pooled six controls and 49.0% for four playback trials alone. Shared participant and environment effects are outside that model.

## Verification

Run `python -m unittest discover -s tests -v` from the root. The tests compare individual directions, decisions, time to first proposal and maximum error with the accepted trial log. They also verify five metrics across all 63 archived rows. Rounded individual values use a tolerance of 0.000001 seconds or degrees and comparisons use 0.00001 milliseconds or degrees.

Run `python figure.py` and `python explorer.py` to rebuild the SVG and local HTML explorer. The PNG is a pre-rendered copy of the SVG for sharing. The HTML contains derived replay results for 25 combinations and three fixed alternatives and runs entirely in the browser. The Python code performs the actual replay.
