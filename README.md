# Audio-visual attention on Reachy Mini

**Kateryna Pakhomova · Offline perception study · 2026**

Can a robot avoid turning towards a silent person when a phone plays speech across the room? I tested a rule that required the estimated sound direction to agree with a visible face three times within 600 milliseconds.

**The software proposed the correct direction in all 12 live speech trials.** It proposed no turns in four opposite-side playback trials or two silent trials. The robot received no motor commands.

[**Explore the trials**](https://katepkh.github.io/reachy-mini-attention-study/) · [Methods and comparisons](METHODS.md) · [Data provenance](PROVENANCE.md) · [Decision logic](attention.py)

![First software targets in 12 live trials at four marked speaker positions. The largest error across all proposed live targets was 2.65°.](results/attention.svg)

## Why require repeated agreement?

In **trial 16**, a phone played speech on the left. For one update, the estimated sound direction aligned with a silent person on the right. A rule accepting one match would have proposed a turn 17.36° to the right, towards that person. By the next update, the last speech signal was too old to count.

The three-match rule was set before testing. In a retrospective comparison, accepting one match produced false proposals in trial 16 and a silent trial. Requiring two matches avoided both and gave earlier proposals in all 12 live trials, with a median paired saving of 0.20 s. When I extended the speech signal’s validity from 800 to 900 ms, both false proposals returned under the two-match rule.

**Decision.** Keep three matches as the benchmark and test the faster alternative on fresh recordings. Multiple updates can reuse one face detection. This study measured directional agreement with one operator in one setting and cannot establish who spoke.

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
