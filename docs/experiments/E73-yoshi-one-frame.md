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

## Verdict
