---
id: E75
title: Falco again at one frame, against the new Fox and Yoshi
date: 2027-01-02
status: running
result:
verdict:
runs: own-falco-2-d1
prs:
follows: E72, E73, E74
---

## Question

E72's Falco wins only 1 of 48 against E73's Yoshi and about as many against E74's Fox, and has the worst ladder record of our three at one frame: 12-5 on 2027-01-02, two of the losses to nescio's Fox and Falco. **Does another round bring it level with the other two?**

## Setup

`train/own/one-frame.sh falco2`: start and reference E72's Falco step 800, 800 steps, settings as E72. The 256 lanes: itself 64, `own-fox-x5` 32, `own-fox-x3` 32, E74's Fox steps 400 and 800 24 each, E73's Yoshi step 800 32, its start 8, the shared Puff 12, Marth 12, Sheik 8 and Peach 8.

## Judged by

48 farm games each at every 200 steps, at 1 frame. **Works** with 20 or more against both E74's Fox step 800 and E73's Yoshi step 800, 34 or more against its start, and no fall of more than 4 against the two Foxes without delay together. Then a short Dolphin check and the ladder.

## Result

## Verdict
