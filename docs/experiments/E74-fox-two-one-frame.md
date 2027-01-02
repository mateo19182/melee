---
id: E74
title: Fox again at one frame, against the new Yoshi
date: 2027-01-02
status: running
result:
verdict:
runs: own-fox-2-d1
prs:
follows: E71, E72, E73
---

## Question

E73's Yoshi beats E71's Fox 47 of 48 and E72's Falco 47 of 48, where E71's Fox beat its predecessor 45 of 48. **Does the Fox answer it in another round, without losing the rest?**

## Setup

`train/own/one-frame.sh fox`: start and reference E71's Fox step 800, 800 steps, settings as E72. The 256 lanes: itself 64, `own-fox-x5` 32, `own-fox-x3` 32, E73's Yoshi steps 400 and 800 24 each, E72's Falco 32, its start 8, the shared Puff 12, Marth 12, Sheik 8 and Peach 8.

## Judged by

48 farm games each at every 200 steps, at 1 frame. **Works** with 20 or more against E73's Yoshi step 800, 34 or more against its start, and no fall of more than 4 against the two Foxes without delay together or against E72's Falco. Then a short Dolphin check and the ladder.

## Result

Wins of 48 farm games, the two Foxes without delay together of 96:

| Opponent | Step 0 | 200 | 400 | 600 | 800 |
|---|---|---|---|---|---|
| its start (E71) | 23 | 33 | 37 | 43 | 44 |
| E73's Yoshi, step 800 | 2 | 8 | 32 | 40 | 43 |
| E73's Yoshi, step 400 | 19 | 25 | 37 | 44 | 45 |
| E72's Falco | 37 | 41 | 41 | 48 | 47 |
| Foxes without delay | 89 | 92 | 93 | 94 | 95 |
| Jigglypuff | 46 | 47 | 44 | 48 | 48 |

All three goals are met and nothing was lost. The server rebooted at step 703; the run went on from the checkpoint at step 700.

## Verdict
