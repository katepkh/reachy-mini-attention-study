# When should Reachy Mini turn?

**Audio-visual perception · Offline decision study · Kateryna Pakhomova**

A person stands silently on the right. A phone plays speech on the left. Should the robot turn towards the person?

In **trial 16**, a single moment of agreement between sound and face direction would have produced a **+17.36°** target. The rule set before testing required three matching updates within 600 ms. It withheld the turn. With speech flags valid for 800 ms, the three-match rule avoided both false proposals seen with one match and still proposed a turn in every live speech trial.

| Live speech, correct direction | Opposite-side playback, false proposals | Silence, false proposals | Motor commands |
|:---:|:---:|:---:|:---:|
| **12/12** | **0/4** | **0/2** | **0** |

The largest software target error was **2.65°** against a marked position. The robot stayed still. Three updates could reuse a face detection. This tests spatial agreement with one operator in one setup. It cannot identify the speaker.

**Recommendation.** Keep three matches as the benchmark. Two matches proposed sooner in all 12 live trials, with a median paired saving of 0.20 s. Test that advantage on fresh recordings before changing the rule. Keep the separate physical demonstration paused until motion checks reliably meet the timing and angle criteria.

[**Explore the trials**](https://katepkh.github.io/reachy-mini-attention-study/) · [Methods and comparisons](METHODS.md) · [Data provenance](PROVENANCE.md) · [Decision logic](attention.py)

![One match triggered a false proposal during silence and another during phone playback. Two and three matches preserved live coverage with neither false proposal.](results/attention.svg)

Of 21 attempts, 18 met the protocol. All three exclusions were playback attempts, leaving **four of seven** for scoring. The [redacted ledger](data/attempt_ledger.csv) records each disposition.

## Decisions I made

The wider project included 66 analysed trials across five selected protocols. This release replays only the 18 horizontal trials. Two decisions from separate parts of the project explain how I handled evidence that fell short.

**Reject the first laptop measurement method.** None of 240 predeclared threshold combinations met the selection rule in a 12-trial pilot. I replaced the fixed mouth-region measurement and kept the second pilot exploratory. [Measurement decision](METHODS.md#measurement-decision)

**Pause the physical demonstration.** In November a separate laptop camera and microphone cue triggered a preset +15° turn. The controller stopped the sequence on an early pose reading outside tolerance. A later reading was near the target, but the arrival time was unknown. Two motion-only checks on the same robot also fell short. No live sequence completed, and there was no integrated phone-playback outcome. The cause remains unresolved. This prototype never ran the policy evaluated here. [Motion record summary](METHODS.md#motion-decision)

## What the replay changed about the next test

- **Test two versus three matches on fresh trials.** Two matches produced an earlier first proposal in all 12 live trials. The median paired difference was 0.20 s. The largest difference was 2.81 s. This comparison came after collection. [Inspect the timing](METHODS.md#timing)
- **Test speech timing alongside match count.** With a 600 ms speech flag, even one match avoided both errors. At 900 ms, two matches produced both errors. This retrospective check used the same recordings. [See the comparison](METHODS.md#speech-timing-and-repeated-agreement)
- **Check whether a rule can fire before judging it.** The shortest span of five recorded updates in any live trial was 629.9 ms. Five recorded updates never fit within 600 ms in the live trials. [Sampling and detector reuse](METHODS.md#sampling-and-detector-reuse)

## Reproduce the study

Python 3.10+ with the standard library is sufficient. No robot, media files or network connection are needed after download.

```bash
python study.py
python study.py --trace 16 --hits 1
python study.py --trace 16 --hits 3
python study.py --angle 8 --hits 2
python study.py --speech-sensitivity
python study.py --export comparisons.csv
python -m unittest discover -s tests -v
```

For offline use, download the repository and open `results/explore.html` in a browser. The [replay](study.py) scores the same 1,077 updates across 63 archived comparison rows representing 46 distinct settings. [Verification workflow](.github/workflows/replay.yml)

## My contribution

I set the research goals, designed the experimental protocols, ran the trials, reviewed failures and decided when to stop testing. I used AI coding assistance for implementation, analysis, documentation and preparation of the offline replay. The public extract excludes raw media, device identifiers and robot control software.
