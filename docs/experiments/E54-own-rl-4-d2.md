---
id: E54
title: Yoshi learns the matchup against our own Fox
date: 2026-12-24
status: running
result:
verdict:
runs: own-rl-4-d2
prs:
follows: E51, E52
---

## Question

[E52](E52-own-fox-exploiter.md)'s Fox went from 2 to 48 of 48 against our live Yoshi in 100 steps, winning the way `nescio-fox1` does. **Does Yoshi learn that matchup by training against it, without losing what it had, and does it then beat `nescio-fox1` live?**

## Setup

`farm.rl own-rl-4-d2`, started when E52's 2-frame Fox is done:

- Start and reference: E51 step 800. `--name 37 --items 4 --delay 2 --lr 6e-5 --seat-groups 2 --steps 800`, as in E51.
- Pool of 64 lanes: itself 14; E52's Fox at no delay (`own-fox-x1` step 100) 12 and at 2 frames (`own-fox-x2` step 100) 18; Faynt's Arena Fox 3 and Falco 4; E51 step 800 3; Phillip's Falco 3, Marth 3, Sheik 2, Peach 1, Yoshi 1.
- **A bigger critic that is told its opponent:** `--critic 4x256 --critic-opponent`. The policy, and so the live bot, does not change.

**The critic test** (`train/own/critic-test.sh`): three critics, 20 value-only steps each on the same games, step 800 against a pool like the one above. Mean value loss over the last 5 steps:

| Critic | Value loss |
|---|---|
| 2 layers of 128, as until now | 0.0891 |
| 4 layers of 256 | 0.0765 |
| **4 layers of 256, told the opponent** | **0.0746** |

The loss is against returns that lean on each critic's own forecast, so it is a sign of a better critic, not proof.

## Judged by

- `farm.rl_eval` every 50 steps, 48 games at 2 frames against both of E52's Foxes, E51 step 800, Faynt's Arena Fox and Falco, and Phillip's Marth.
- **Works:** 24 of 48 or more against both Foxes and 36 or more against step 800 (raised from 30 after step 0 won 31 against itself), with 42 or more against each of the others.
- **A new Fox trained against the result** (E52's recipe) should need clearly more than 100 steps to beat it. If it does not, the hole only moved.
- Live, after asking: `nescio-fox1` (0-4 with step 800).

## Result

**Stopped at step 226 of 800:** both Foxes passed at step 200 and the gain had slowed. `farm.rl_eval`, wins of 48 at 2 frames:

| Step | Fox, 2 frames | Fox, no delay | E51 step 800 | Arena Fox | Arena Falco | Phillip's Marth |
|---|---|---|---|---|---|---|
| 0 | 1 (-2.25) | 2 (-2.25) | 31 (+0.35) | 48 (+2.08) | 47 (+2.38) | 48 (+3.38) |
| 50 | 8 (-1.40) | 4 (-1.92) | 27 (+0.19) | 46 (+2.00) | 46 (+2.56) | 48 (+3.35) |
| 100 | 37 (+1.08) | 5 (-1.48) | 31 (+0.38) | 46 (+2.10) | 47 (+2.27) | 48 (+3.25) |
| 150 | 46 (+1.96) | 14 (-0.75) | 33 (+0.54) | 47 (+2.10) | 47 (+2.56) | 48 (+3.25) |
| 200 | 47 (+2.31) | 28 (+0.31) | 29 (+0.42) | 47 (+2.29) | 45 (+2.35) | 48 (+3.00) |

Step 200 against the 2-frame Fox again, with other seeds: 48 of 48 (+2.40). Yoshi changed how it plays: 2.3 down smashes a minute against that Fox and 9% of its damage, where E51's step 800 used 7.0 and 17%. Against step 800 itself it is not better, 29 of 48.

**Dolphin league at 2 frames,** step 200, 12-25: 58 of 58 (Phillip's anti-Yoshi Fox 16, his Master Fox 15, HAL's aMSa Yoshi 15, Faynt's Arena Fox 12; six more games could not connect to Dolphin). 1,562 Elo, against 1,621 and 1,534 for E51's steps 350 and 800 in the same fit: a lower bound for all three.

**Next round, running:** `own-fox-x3`, a new Fox with E52's no-delay recipe but step 200 in the main 40 lanes, to see how long the new Yoshi holds. The Falco is [E56](E56-own-falco.md).

## Verdict
