---
id: E72
title: Falco at one frame of delay
date: 2027-01-01
status: running
result:
verdict:
runs: own-falco-d1
prs:
follows: E70, E71
---

## Question

800 steps at one frame of delay took our Fox from 50 to 89 of 96 against the Foxes without delay and to 47 of 48 against its start ([E71](E71-fox-one-frame.md)). On the ladder on 2027-01-01, E70's Falco is 40-8, and 6 of the 8 losses are to ligma fox (1-6). **Does the same training do as much for Falco?**

## Setup

`train/own/one-frame.sh falco`: start and reference E70's Falco step 400, settings as E71. The 256 lanes: itself 64, `own-fox-x5` 32, `own-fox-x3` 32, E71's Fox steps 400 and 800 24 each, E69's Yoshi 32, its start 8, the shared Puff 12, Marth 12, Sheik 8 and Peach 8.

## Judged by

48 farm games each at every 200 steps, at 1 frame. **Works** with 40 or more against its start, 20 or more wins above step 0 against the two Foxes without delay together (of 96), and no fall of more than 4 against E69's Yoshi. Then a short Dolphin check and the ladder.

## Result

Wins of 48 (stocks a game), all at 1 frame:

| Step | Its start | E69's Yoshi | `own-fox-x5`, no delay | `own-fox-x3`, no delay | E71's Fox, step 400 | E71's Fox, step 800 | Shared Puff |
|---|---|---|---|---|---|---|---|
| 0 | 20 (-0.40) | 31 (+0.56) | 41 (+1.50) | 34 (+1.02) | 6 (-1.98) | 1 (-2.73) | 33 (+0.65) |
| 200 | 30.5 (+0.40) | 29 (+0.31) | 35 (+1.38) | 42 (+1.88) | 4 (-2.10) | 3 (-2.50) | 34 (+0.75) |
| 400 | 39 (+1.25) | 37 (+0.88) | 35 (+1.02) | 38 (+1.38) | 12 (-1.06) | 4 (-1.85) | 38 (+1.29) |
| 600 | 40 (+1.46) | 36 (+0.98) | 41 (+1.62) | 42 (+1.81) | 12 (-1.31) | 9 (-1.42) | 40 (+1.67) |
| 800 | 43 (+1.92) | 37 (+1.27) | 43 (+2.06) | 43 (+1.96) | 20 (-0.33) | 11 (-1.15) | 40 (+1.12) |

Meets two of its three goals: 43 against its start and 37 against E69's Yoshi (31 at step 0). The third, 20 wins above step 0 against the two Foxes without delay, was badly set: it started at 75 of 96, so it asked for 95; it ends at 86. Against E71's Fox it goes from 7 to 31 of 96. Still rising at the end. Short Dolphin check: 12 of 12.

## Verdict
