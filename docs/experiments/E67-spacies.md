---
id: E67
title: Fox and Falco specialists from the shared model, for the ladder
date: 2026-12-31
status: running
result:
verdict:
runs: own-fox-s1, own-falco-s1
prs:
follows: E65, E66
---

## Question

On stomped.dev the shared model is a better Fox (63-26) and Falco (63-24) than our earlier specialists, but they are ranked 9 and 11 while our Yoshi, a specialist, is 3. **Does training Fox and Falco alone from the shared model take them up the ladder?** Mateo asked on 2026-12-31 to put the ladder first.

**What beats them** (`own.moves` on the 25 games lost to ligma fox since 2026-12-31, all by 2 to 4 stocks): up smash is 52% of ligma fox's damage against our Fox and 44% against our Falco, 6 to 7 a minute, and 88% hit; its other KOs are back air and shine. It deals 192% a minute to our Fox, which deals 65% back.

## Setup

`train/own/spacies.sh`: start and reference E66 step 1,075; one character at 2 frames, 400 steps each, Fox first, settings as in E64. Pool of 256 lanes, dealt again (`--balance`) towards the opponents it beats about half the time at each checkpoint:

- **Fox:** itself 64, E64's Yoshi 40, the shared Falco 32, our three up-smash Foxes (E57's `own-fox-x5` 28, `own-fox-x3` 20, both without delay, and `own-fox-x4` 16), the shared Puff 16, Peach 12, Marth 12, Sheik 8 and Falcon 8.
- **Falco:** the same, with the new Fox (48) in place of the shared Falco, Yoshi 32 and `own-fox-x5` 20.

Those three Foxes beat our Yoshi with up smash and shine too (E52). They are the closest we have to ligma fox; copying it from replays was tried and is weak (E53).

## Judged by

- **Farm,** every 100 steps, 48 games each: **works** with 32 or more of 48 against its own start, and more wins than the start against `own-fox-x5` and E64's Yoshi.
- **Dolphin,** as E65: 40 of 48 against Phillip's Fox, Falco and Marth and HAL's Master Fox.
- **Ladder,** the real test, 50 matches after a swap Mateo approves: any wins against ligma fox (0-25 now), more than half against dragon (8-17), and a better rating than Fox 33.0 and Falco 30.3.

## Result

**Fox passes in the farm.** Wins of 48 (stocks a game):

| Step | Its start | E64's Yoshi | `own-fox-x5`, no delay | `own-fox-x3`, no delay | Shared Puff | Phillip's Fox |
|---|---|---|---|---|---|---|
| 0 | 24 (+0.17) | 23 (-0.17) | 1 (-2.40) | 1 (-2.46) | 46 (+2.31) | 48 (+3.33) |
| 100 | 37 (+1.29) | 25 (+0.08) | 4 (-2.19) | 2 (-2.48) | 45 (+2.08) | 48 (+3.35) |
| 200 | 43 (+1.81) | 33 (+0.71) | 5 (-2.15) | 5 (-1.92) | 44 (+2.25) | 48 (+3.35) |
| 300 | 47 (+2.54) | 28 (+0.42) | 8 (-1.50) | 5 (-2.04) | 43 (+2.06) | 48 (+3.60) |
| 400 | 43 (+2.21) | 41 (+1.27) | 9 (-1.29) | 7 (-1.62) | 44 (+2.42) | 48 (+3.56) |

At step 0 the two no-delay Foxes beat it by 2.4 stocks, much as ligma fox beat the shared Fox live. Nothing had levelled off at step 400.

**Falco passes in the farm too:**

| Step | Its start | E64's Yoshi | `own-fox-x5`, no delay | `own-fox-x3`, no delay | Shared Puff | Phillip's Fox |
|---|---|---|---|---|---|---|
| 0 | 28 (+0.40) | 26 (+0.23) | 2 (-2.27) | 4 (-2.19) | 19 (-0.46) | 48 (+3.15) |
| 100 | 30 (+0.54) | 28 (+0.48) | 5 (-2.12) | 6 (-1.75) | 27 (+0.21) | 48 (+2.88) |
| 200 | 34 (+0.98) | 32 (+0.54) | 11 (-1.17) | 11 (-1.46) | 26 (+0.42) | 48 (+3.00) |
| 300 | 42 (+1.44) | 36 (+1.08) | 20 (-0.81) | 14 (-0.94) | 35 (+0.92) | 48 (+3.08) |
| 400 | 36 (+1.12) | 35 (+0.88) | 14 (-0.90) | 9 (-1.19) | 34 (+0.98) | 48 (+3.10) |

**Dolphin:** Fox 47 of 48 (one loss to Phillip's Marth), Falco 48 of 48. Both are ready for the ladder, which is off until Mateo wants it back; Fox gets a second round first ([E68](E68-fox2.md)).

**Two hours on the ladder,** 2026-12-31 19:20 to 21:19 UTC: Fox 14-4 (rank 9, 33.9), Falco 14-5 (rank 10, 31.7), and E64's Yoshi 17-0 (rank 3, 57.6). Against ligma fox 0-2, 0-3 and 2-0; against dragon 1-2, 1-1 and 2-0. nescio's bots were not playing. Too few games to compare with the shared model's 71% and 73%, but ligma fox still beats both by 2 to 4 stocks.

## Verdict
