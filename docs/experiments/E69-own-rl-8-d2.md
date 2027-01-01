---
id: E69
title: Yoshi against the Foxes without delay and the new Fox and Falco
date: 2026-12-31
status: running
result:
verdict:
runs: own-rl-8-d2
prs:
follows: E64, E68
---

## Question

E64's Yoshi beats E58's (74 of 96), but its pool had no Fox without delay, and it lost ground there. 96 farm games each at 2 frames, seed 60,000:

| Yoshi | `own-fox-x5` | `own-fox-x3` |
|---|---|---|
| E58 step 400 | 67 (+0.86) | 84 (+1.73) |
| E64 step 400 | 49 (-0.06) | 65 (+0.55) |

E67's Fox (41 of 48) and Falco (72 of 96) beat it too. nescio's Fox, rank 1, is 14-0 against our Yoshis since 12-22, and its Falco 4-0 since 12-25. **Does a round against fast Foxes and our new Fox and Falco win that back and keep the rest?**

## Setup

`train/own/yoshi8.sh`: start and reference E64 step 400, 400 steps, settings as E68. The 256 lanes: itself 48, `own-fox-x5` 40, `own-fox-x3` 24, E68's Fox 36, E67's Falco 36, the shared Peach 16, Puff 16, Marth 12, Sheik 8 and Falcon 8, `own-fox-x4` 8, E58's Yoshi 4.

## Judged by

48 farm games each at every 100 steps. **Works** with 72 or more of 96 against the two Foxes without delay together (57 expected from the table above), 24 or more against E67's Falco, 30 or more against its start, and no fall of more than 6 games against the shared Puff and Peach. Then a short Dolphin check that nothing is broken, and the ladder.

## Result

Wins of 48 (stocks a game):

| Step | E64's Yoshi | `own-fox-x5`, no delay | `own-fox-x3`, no delay | E68's Fox | E67's Falco | Shared Puff | Shared Peach |
|---|---|---|---|---|---|---|---|
| 0 | 27 (+0.17) | 25 (-0.06) | 33 (+0.65) | 2 (-1.92) | 10 (-1.00) | 10 (-1.33) | 34 (+0.65) |
| 100 | 17 (-0.46) | 41 (+1.15) | 38 (+1.06) | 7 (-1.48) | 12 (-0.81) | 11 (-1.23) | 31 (+0.48) |
| 200 | 24 (+0.04) | 31 (+0.58) | 40 (+1.35) | 12 (-0.90) | 16 (-0.60) | 13 (-1.12) | 26 (+0.17) |
| 300 | 27 (+0.21) | 39 (+1.23) | 40 (+1.67) | 20 (-0.27) | 18 (-0.48) | 19 (-0.56) | 39 (+0.94) |
| 400 | 33 (+0.54) | 44 (+1.69) | 45 (+2.04) | 16 (-0.56) | 21 (-0.23) | 10 (-1.23) | 40 (+1.06) |

89 of 96 against the two Foxes without delay, where 72 was asked. It misses one goal, 21 of 48 against E67's Falco where 24 was asked (10 at the start). E68's Fox still beats it 32 of 48. Short Dolphin check: 12 of 12.

## Verdict
