---
id: E64
title: The ladder Yoshi trains against the shared model's characters
date: 2026-12-30
status: running
result:
verdict:
runs: own-rl-7-d2
prs:
follows: E58, E63
---

## Question

[E63](E63-eight-characters.md)'s shared model has characters that beat the ladder Yoshi (E58 step 400): Jigglypuff wins 44 of 48, Peach 35, Falco 28, Fox 27. **Does the ladder Yoshi become clearly better by training against them?** Its last three rounds (E54, E57, E58) each worked this way, against Foxes and a Falco only.

## Setup

`train/own/yoshi7.sh train`: `own-rl-7-d2`, 400 steps from the ladder Yoshi (also the reference), Yoshi only, at 2 frames, Adam at 6e-5, on E62's trainer (256 lanes of 512 frames). `--balance` deals the opponents' lanes again at each checkpoint, towards those it beats about half the time.

| Opponent, all at 2 frames | First lanes |
|---|---|
| Itself | 64 |
| Shared model step 3,800: Jigglypuff, Fox, Falco, Peach | 40, 32, 32, 28 |
| Shared model step 3,800: Sheik, Falcon, Marth | 16, 16, 12 |
| The ladder Yoshi, unchanged | 16 |

## Judged by

`yoshi7.sh checks`, 48 games at 2 frames at the start and every 100 steps: the ladder Yoshi, the shared model as all eight, `own-fox-x4` step 100 and Phillip's Marth (E58's: 47 and 47).

- **Works** if at one checkpoint it wins 30 or more against the ladder Yoshi and 24 or more against each of the shared Jigglypuff, Fox, Falco and Peach, with 42 or more against `own-fox-x4` and Marth.
- **Stop** if step 200 has gained neither 15 games in total against those four nor 30 against the ladder Yoshi.
- All of these are our own bots but one, so a pass is followed by the Dolphin league, and only then a proposal for the ladder.

If it works, the shared model gets it as an opponent and teacher, so that one model holds the better Yoshi too.

## Result

## Verdict
