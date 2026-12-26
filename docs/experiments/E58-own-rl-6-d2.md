---
id: E58
title: Yoshi's third round, with our Falco and automatic opponents
date: 2026-12-26
status: running
result:
verdict:
runs: own-rl-6-d2
prs:
follows: E56, E57
---

## Question

[E57](E57-own-rl-5-d2.md)'s Yoshi loses 36 of 48 to a Fox trained against it for 150 steps, and our Falco ([E56](E56-own-falco.md)) now wins half its games against the Yoshi before. **Does a third round close both, without losing what the second gained?**

## Setup

E57's settings, starting from its step 400 (also the reference), 400 steps, with `--balance`: lanes are dealt again at each checkpoint towards the opponents Yoshi beats about half the time.

| Opponent | First lanes |
|---|---|
| Itself | 12 |
| `own-fox-x5` step 150, no delay | 12 |
| `own-falco-x2` step 700, 2 frames | 12 |
| `own-fox-x4` step 100, 2 frames | 8 |
| `own-fox-x3` step 150, no delay | 8 |
| E57 step 400 | 6 |
| Faynt's Falco; Phillip's Marth, Peach | 2 each |

## Judged by

- `farm.rl_eval` every 50 steps, 48 games against `own-fox-x5`, `own-falco-x2` step 700, `own-fox-x4`, E57 step 400 and Phillip's Marth.
- **Works:** 24 or more against `own-fox-x5`, 36 or more against the Falco and 42 or more against `own-fox-x4` and Marth, and 30 or more in 48 against E57 step 400 twice in a row.
- Then Dolphin, and live against nescio's bots.

## Result

## Verdict
