# When should Reachy Mini turn?

**Audio-visual sensor fusion · Offline policy replay · Kateryna Pakhomova**

A person stands to the robot’s right. A phone plays speech to its left. Should the robot turn towards the visible person?

In trial 16, a single audio-visual match would have sent a **+17.36°** target to the decision log. Waiting for repeated agreement prevented that false proposal. This repository lets you replay that failure, change the rule and inspect the effect on every trial. The robot stayed still throughout this evaluation.

[Open the interactive comparison locally](results/explore.html) · [Study design and data](METHODS.md) · [Inspect the trial outcomes](data/trials.csv)

![A trial-by-trial plot. One match produces two false proposals. Two and three matches preserve all 12 live trials with no control proposals.](results/attention.svg)

## Run the analysis

Use Python 3.10 or newer. No packages, network access, recordings or robot hardware are required. For a visual walkthrough, download the repository and open **results/explore.html** in a browser. GitHub shows the source of the HTML file.

```bash
python study.py
python study.py --trace 16 --hits 1
python study.py --trace 16 --hits 3
python study.py --angle 8 --hits 2
python study.py --export comparisons.csv
python -m unittest discover -s tests -v
```

The decision model consumes 1,077 time-ordered observations across 18 trials. It has no access to the condition, reference angle or expected decision. Tests compare the replay against the original per-trial outcomes and 63 archived comparisons, including overlapping settings.

## What changed the decision?

**The rule set before testing** required three consistent observations in 600 ms. It proposed the correct direction on all 12 live trials. It withheld proposals in four opposite-side phone trials and two silent trials. Across live targets the largest error relative to a marked position was **2.65°**.

**Diagnostic replays** use the same observations. Only the first row was specified before this test. Each fraction counts trials with at least one proposal. A proposal in a control is an error.

| Decision rule | Live speech | Controls | Median time¹ | Largest live target error |
|:--|--:|--:|--:|--:|
| Audio + vision, three matches | 12/12 | 0/6 | 3.03 s | 2.65° |
| Audio + vision, two matches | 12/12 | 0/6 | 2.40 s | 2.65° |
| Audio + vision, one match | 12/12 | 2/6 | 2.24 s | 2.63° |
| Audio + vision, speech check disabled | 12/12 | 0/6 | 3.03 s | 2.65° |
| Vision alone | 12/12 | 6/6 | 0.31 s | 2.39° |
| Audio alone, front hypothesis | 12/12 | 4/6 | 2.29 s | 37.04° |

¹ Time from the first recorded observation to the first proposal in live trials that triggered. The clock includes waiting before speech. The audio-only rule made four wrong-sign proposals. Detection counts alone conceal that failure.

### Why trial 16 matters

The face was at +20° and the phone at −20°. At 10.942 s the estimated acoustic heading briefly agreed with the face. The last speech flag was 789 ms old, just inside the 800 ms window. The next observation arrived after the window closed. With one match, the system proposed a turn. With three, it waited and never proposed one.

### What I would test next

Two matches preserved the same trial counts as three. The difference between the two medians was **0.63 s**. Pair each trial with itself and the median time saved was **0.20 s**. These answer different questions. I would compare both rules prospectively, with more speakers, rooms and playback positions, including a phone next to the visible face.

## Where the evidence stops

- The 18 accepted trials came from 21 attempts in one setup with one operator. All three exclusions were phone trials. With only six controls, the nominal 95% Wilson interval for the observed false-proposal fraction extends to **39.0%**. The experiment tests spatial agreement, and cannot establish who is speaking.
- The broader project covered 42 passive robot trials and 24 laptop trials across five protocols. Only the 18 horizontal trials are replayed here.
- In a separate hardware check, a 15° target produced about 9° of measured rotation. Two follow-up checks also fell short. I paused integration. The cause remains unresolved and the full interaction remains unverified.

## My contribution

I designed the experiments, ran the trials, assessed failures and made the decision to pause hardware testing. I used AI coding assistance for implementation, analysis and preparation of this independent replay. The release contains derived numeric observations and an offline reconstruction of the decision logic. It excludes raw media, device identifiers and robot control software.

[Decision logic](attention.py) · [Scoring and sweeps](study.py) · [Regression tests](tests/test_study.py) · [Reference results](data/reference.csv)
