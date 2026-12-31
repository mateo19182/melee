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

## Verdict
