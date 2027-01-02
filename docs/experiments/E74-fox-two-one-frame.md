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

## Verdict
