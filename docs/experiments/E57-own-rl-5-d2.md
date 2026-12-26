---
id: E57
title: Yoshi's second round against our Foxes
date: 2026-12-25
status: done
result: step 400 wins 44 and 32 of 48 against the two new Foxes (23 and 4 at the start), 35 against E54 step 200 and 57 of 57 in Dolphin; a third new Fox reaches 36 of 48 against it in 150 steps
verdict: Works, live since 12-26; still exploitable, a little more slowly
runs: own-rl-5-d2
prs:
follows: E54
---

## Question

E54's step 200 resists a new Fox better than E51's step 800 did, but the Fox still gets there: 42 of 48 at no delay after 150 steps. **Does a second round close the rest without reopening the first?**

## Setup

`farm.rl own-rl-5-d2`: start and reference E54 step 200, settings as E54 (`--critic 4x256 --critic-opponent`), 400 steps. Pool of 64 lanes: itself 13; the new Foxes `own-fox-x4` step 100 (2 frames) 16 and `own-fox-x3` step 150 (no delay) 10; the first round's `own-fox-x2` and `own-fox-x1` step 100, 3 each; Faynt's Arena Fox 2 and Falco 5; E51 step 800 2; Phillip's Falco 3, Marth 3, Sheik 2, Peach 1, Yoshi 1. Our own Falco ([E56](E56-own-falco.md)) is not strong enough yet.

## Judged by

- `farm.rl_eval` every 50 steps, 48 games against both new Foxes, `own-fox-x2`, E54 step 200, Faynt's Falco and Phillip's Marth.
- **Works:** 36 or more against `own-fox-x4`, 24 or more against `own-fox-x3`, 42 or more against `own-fox-x2`, Falco and Marth, and 30 or more in 48 against E54 step 200 twice in a row.
- A third new Fox: slower again than `own-fox-x4`.
- Live record against `nescio-fox1`, to compare with E51 step 800's 0-11 and E54 step 200's.

## Result

Wins of 48 in the farm (stocks a game):

| Step | `own-fox-x4` | `own-fox-x3`, no delay | `own-fox-x2` | E54 step 200 | Faynt's Falco | Phillip's Marth |
|---|---|---|---|---|---|---|
| 0 | 23 (-0.17) | 4 (-1.73) | 47 (+2.31) | 24 (-0.04) | 45 (+2.35) | 48 (+3.00) |
| 50 | 22 (-0.04) | 5 (-1.56) | 45 (+2.08) | 22 (-0.12) | 47 (+2.56) | 47 (+2.83) |
| 100 | 30 (+0.50) | 16 (-0.71) | 48 (+2.42) | 29 (+0.33) | 48 (+2.69) | 48 (+3.08) |
| 150 | 38 (+1.12) | 17 (-0.60) | 48 (+2.48) | 27 (+0.23) | 47 (+2.40) | 48 (+3.17) |
| 200 | 43 (+1.54) | 19 (-0.38) | 48 (+2.69) | 27 (+0.19) | 48 (+2.50) | 48 (+3.10) |
| 250 | 43 (+1.60) | 30 (+0.33) | 48 (+2.62) | 35 (+0.67) | 46 (+2.67) | 48 (+2.96) |
| 300 | 48 (+2.27) | 26 (+0.15) | 48 (+2.96) | 22 (+0.02) | 48 (+2.79) | 48 (+3.50) |
| 350 | 46 (+2.19) | 31 (+0.77) | 48 (+3.06) | 37 (+0.73) | 46 (+2.48) | 48 (+3.19) |
| 400 | 44 (+2.06) | 32 (+0.96) | 48 (+2.94) | 35 (+0.81) | 48 (+2.65) | 48 (+3.10) |

Steps 350 and 400 meet every goal, both in a row against E54 step 200. Unlike E54's round, this one is also better head to head. Step 100 was tested late: `farm.rl_eval` crashed on a half-written checkpoint (fixed in #188).

**Dolphin league at 2 frames,** step 400, 12-26: 57 of 57 (Faynt's Arena Fox 16, Phillip's anti-Yoshi Fox 15, his Master Fox 15, HAL's aMSa Yoshi 11; seven more games could not connect to Dolphin). 1,556 Elo, a lower bound as for E54's (1,545 in the same fit).

**Live, E54 step 200** (12-25 to 12-26 11:00): 186-26. nescio-fox1 0-1, nescio-falco1 0-2, nescio-peach1 2-7, nescio-marth1 9-5, ligma fox 20-8 (E51 step 800: 55-11 since 12-22). Against ligma fox it uses 2.5 down smashes a minute (7 games), where E51 step 800 used 6.6.

**A third new Fox,** `own-fox-x5`: no delay, from Faynt's Arena as `own-fox-x3`, 40 lanes against step 400 and 12 each against E54 and E51. Wins of 48:

| Step | `own-fox-x3` against E54 step 200 | `own-fox-x5` against step 400 | `own-fox-x5` against E54 step 200 |
|---|---|---|---|
| 0 | 0 (-2.31) | 1 (-2.42) | 0 (-2.31) |
| 50 | 13 (-0.92) | 2 (-2.04) | 8 (-1.12) |
| 100 | 32 (+0.65) | 17 (-0.60) | 31 (+0.46) |
| 150 | 42 (+1.54) | 36 (+0.90) | 42 (+1.60) |

A new Fox still finds a way through, about 50 steps later than before.

**Live, step 400** (from 12-26 11:20): 33-4 by 15:18, with ligma fox 4-2, nescio-peach1 1-1 and nescio-marth1 0-1; nescio's Fox and Falco were not playing.

## Verdict

The round works: better against every Fox and head to head, and harder to exploit, but not closed: 150 steps still give a Fox 36 of 48. More rounds, and more characters in them (E58).
