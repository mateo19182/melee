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

## Verdict
