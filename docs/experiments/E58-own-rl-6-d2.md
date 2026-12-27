---
id: E58
title: Yoshi's third round, with our Falco and automatic opponents
date: 2026-12-26
status: done
result: step 400 wins 33 of 48 against the newest Fox (18 at the start), 43 against our Falco (24) and 37 against the live Yoshi, and 63 of 64 in Dolphin
verdict: Works; candidate for the ladder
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

Wins of 48 in the farm (stocks a game):

| Step | `own-fox-x5`, no delay | `own-falco-x2` step 700 | `own-fox-x4` | E57 step 400 | Phillip's Marth |
|---|---|---|---|---|---|
| 0 | 18 (-0.33) | 24 (+0.25) | 44 (+2.06) | 25 (+0.04) | 48 (+3.10) |
| 50 | 10 (-0.96) | 32 (+0.52) | 46 (+2.27) | 18 (-0.44) | 48 (+3.29) |
| 100 | 13 (-0.92) | 26 (+0.06) | 47 (+2.35) | 23 (-0.02) | 48 (+3.29) |
| 150 | 18 (-0.31) | 33 (+0.77) | 48 (+2.62) | 25 (+0.21) | 48 (+3.23) |
| 200 | 24 (-0.06) | 36 (+1.12) | 46 (+2.29) | 19 (-0.19) | 45 (+3.00) |
| 250 | 21 (-0.21) | 40 (+1.25) | 47 (+2.44) | 33 (+0.67) | 48 (+3.17) |
| 300 | 25 (+0.10) | 41 (+1.19) | 45 (+2.21) | 32 (+0.75) | 48 (+3.15) |
| 350 | 30 (+0.56) | 41 (+1.35) | 47 (+2.75) | 34 (+0.71) | 48 (+3.27) |
| 400 | 33 (+0.71) | 43 (+1.77) | 47 (+2.52) | 37 (+0.85) | 47 (+3.38) |

The first 150 steps gained only the Falco matchup; every goal is met from step 300, and step 400 is the best or level with the best everywhere.

**Dolphin league at 2 frames,** step 400, 12-27: 63 of 64 (one loss, to Faynt's Arena Fox). 1,465 Elo; E57's step 400, with 57 of 57, has 1,551 in the same fit. All our recent Yoshis win nearly every game there, so the league no longer separates them.

**Live, E57 step 400** (12-26 11:20 to 12-27 08:26): 172-11. ligma fox 21-5, nescio-marth1 0-3, nescio-peach1 1-1.

## Verdict

Works: better than the live Yoshi head to head, and against the newest Fox and our Falco. Nothing in the pool plays like nescio's Marth or Peach, so those matchups are not expected to change (E59, E60).

Live on stomped.dev as `m19182-yoshi` since 2026-12-27 11:34, in place of E57 step 400 (196-13 there).
