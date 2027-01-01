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

## Verdict
