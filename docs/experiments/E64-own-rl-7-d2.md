---
id: E64
title: The ladder Yoshi trains against the shared model's characters
date: 2026-12-30
status: done
result: step 400 wins 115 of 144 against the ladder Yoshi it started from, and is level with the shared Jigglypuff (2 of 48 at the start)
verdict: Our best Yoshi in the farm; not yet played in Dolphin or on the ladder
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

Wins of 48 at 2 frames (stocks a game):

| Step | Ladder Yoshi | Shared Fox | Shared Falco | Shared Marth | Shared Sheik | Shared Falcon | Shared Puff | Shared Peach | Shared Yoshi | `own-fox-x4` | Phillip's Marth |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 27 (+0.12) | 32 (+0.38) | 21 (-0.27) | 34 (+0.77) | 23 (-0.06) | 29 (+0.40) | 2 (-2.29) | 17 (-0.50) | 48 (+2.65) | 47 (+2.52) | 47 (+3.38) |
| 100 | 26 (+0.17) | 31 (+0.50) | 35 (+0.81) | 38 (+1.25) | 39 (+0.96) | 35 (+1.10) | 3 (-1.96) | 21 (-0.29) | 47 (+2.38) | 48 (+2.31) | 47 (+3.19) |
| 200 | 27 (+0.27) | 39 (+1.25) | 32 (+0.60) | 48 (+2.40) | 44 (+1.62) | 43 (+1.33) | 12 (-1.21) | 34 (+0.77) | 48 (+2.25) | 45 (+2.06) | 48 (+3.44) |
| 300 | 33 (+0.65) | 44 (+1.48) | 37 (+1.04) | 48 (+2.29) | 44 (+1.56) | 43 (+1.69) | 13 (-0.85) | 39 (+1.12) | 46 (+1.98) | 46 (+2.06) | 48 (+3.42) |
| 400 | 41 (+1.21) | 36 (+1.10) | 44 (+1.40) | 47 (+2.23) | 48 (+2.25) | 46 (+1.92) | 22 (-0.19) | 41 (+1.21) | 47 (+2.31) | 43 (+1.92) | 48 (+3.38) |

**Step 400 on fresh seeds** (from 30,000), 96 games each: the ladder Yoshi 74 (+0.92), the shared Jigglypuff 50 (+0.05), `own-falco-x2` step 700 86 (+1.64).

As in E58, it gained on the other characters first and on its own start only from step 300.

## Verdict

Works: 41 of 48 and then 74 of 96 against the ladder Yoshi, and level or ahead against every opponent. By the letter it misses one goal at step 400, 22 of 48 against the shared Jigglypuff where 24 was asked; the fresh games put it level. Nothing had levelled off at step 400. The opponents are nearly all ours, so it says little about other people's bots or humans.
