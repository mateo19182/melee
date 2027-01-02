---
id: E73
title: Yoshi at one frame of delay
date: 2027-01-01
status: running
result:
verdict:
runs: own-rl-9-d1
prs:
follows: E69, E71, E72
---

## Question

E69's Yoshi is 46-0 on the ladder on 2027-01-01, but has not met nescio's bots since they improved on 12-25, and E71's Fox beats it 45 of 48 when both play at one frame. **Does training at one frame, against that Fox and E72's Falco, close the gap?**

## Setup

`train/own/one-frame.sh yoshi`, after E72: start and reference E69's Yoshi step 400, settings and lanes as E72, with E72's Falco step 800 (32) in the Yoshi's place.

## Judged by

48 farm games each at every 200 steps, at 1 frame. **Works** with 36 or more against its start, 15 or more wins above step 0 against E71's Fox steps 400 and 800 together (of 96), and no fall of more than 4 against the two Foxes without delay together. Then a short Dolphin check and the ladder.

## Result

Wins of 48 (stocks a game), all at 1 frame:

| Step | Its start | E72's Falco | `own-fox-x5`, no delay | `own-fox-x3`, no delay | E71's Fox, step 400 | E71's Fox, step 800 | Shared Puff |
|---|---|---|---|---|---|---|---|
| 0 | 22 (+0.00) | 8 (-1.48) | 47 (+2.17) | 48 (+2.27) | 13 (-0.83) | 7 (-1.50) | 14 (-0.81) |
| 200 | 43 (+1.48) | 19 (-0.42) | 45 (+2.21) | 48 (+2.29) | 23 (-0.10) | 12 (-0.69) | 23 (+0.02) |
| 400 | 47 (+2.10) | 40 (+1.19) | 47 (+2.52) | 47 (+2.62) | 38 (+1.19) | 29 (+0.35) | 37 (+1.23) |
| 600 | 44 (+1.73) | 45 (+1.85) | 48 (+2.88) | 48 (+2.96) | 42 (+1.60) | 42 (+1.31) | 42 (+1.73) |
| 800 | 47 (+2.02) | 47 (+2.40) | 48 (+2.90) | 48 (+3.06) | 45 (+1.77) | 47 (+2.06) | 45 (+1.90) |
All goals met: 47 against its start; 92 of 96 against E71's Fox steps 400 and 800, 20 at step 0; 96 of 96 against the two Foxes without delay. It is now our strongest bot by far, but every opponent here was also in its training pool.

## Verdict
