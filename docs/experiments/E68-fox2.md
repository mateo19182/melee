---
id: E68
title: Fox again, mostly against the Foxes without delay that beat it
date: 2026-12-31
status: running
result:
verdict:
runs: own-fox-s2
prs:
follows: E67
---

## Question

[E67](E67-spacies.md)'s Fox beats our Yoshi 41 of 48 but wins only 9 and 7 of 48 against our two Foxes without delay (`own-fox-x5` and `own-fox-x3`), the closest we have to ligma fox. `--balance` gave each of them only 7 to 31 of the 256 lanes, because it favours even opponents. **Does it learn to beat them if it meets them much more often?**

## Setup

`train/own/fox2.sh`: start and reference E67's Fox step 400, 400 steps, settings as E67 but a fixed split of the 256 lanes: itself 48, `own-fox-x5` 56, `own-fox-x3` 40, E67's Falco 32, E64's Yoshi 24, `own-fox-x4` 8, and the shared Puff 12, Marth 12, Sheik, Peach and Falcon 8 each.

## Judged by

48 farm games each at every 100 steps. **Works** with 36 or more of 96 against the two Foxes together (16 now), 30 or more against its start, and 34 or more against E64's Yoshi (41 now). Then Dolphin as in E67.

## Result

**It works.** Wins of 48 (stocks a game):

| Step | Its start | E64's Yoshi | `own-fox-x5`, no delay | `own-fox-x3`, no delay | E67's Falco | Shared Puff |
|---|---|---|---|---|---|---|
| 0 | 17 (-0.56) | 41 (+1.27) | 9 (-1.29) | 7 (-1.62) | 35 (+1.06) | 44 (+2.42) |
| 100 | 28 (+0.33) | 40 (+1.17) | 10 (-1.48) | 15 (-1.12) | 43 (+1.67) | 46 (+2.40) |
| 200 | 35 (+0.98) | 39 (+1.27) | 17 (-0.58) | 17 (-0.67) | 37 (+1.17) | 46 (+2.06) |
| 300 | 24 (+0.15) | 42 (+1.58) | 18 (-0.73) | 24 (-0.21) | 41 (+1.58) | 45 (+2.46) |
| 400 | 35 (+1.25) | 43 (+1.81) | 27 (+0.29) | 25 (+0.04) | 42 (+1.48) | 44 (+2.35) |

52 of 96 against the two Foxes without delay, where it started at 16 and 36 was asked, with nothing lost elsewhere. Short Dolphin check: 12 of 12.

## Verdict
