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

`train/own/spacies.sh`: start and reference E66 step 1,075; one character at 2 frames, 400 steps each, Fox first, settings as in E64. Pool of 256 lanes, dealt again towards the harder opponents at each checkpoint:

- **Fox:** itself 64, E64's Yoshi 40, the shared Falco 32, our three up-smash Foxes (E57's `own-fox-x5` 28, `own-fox-x3` 20, both without delay, and `own-fox-x4` 16), the shared Puff 16, Peach 12, Marth 12, Sheik 8 and Falcon 8.
- **Falco:** the same, with the new Fox (48) in place of the shared Falco, Yoshi 32 and `own-fox-x5` 20.

Those three Foxes beat our Yoshi with up smash and shine too (E52). They are the closest we have to ligma fox; copying it from replays was tried and is weak (E53).

## Judged by

- **Farm,** every 100 steps, 48 games each: **works** with 32 or more of 48 against its own start, and more wins than the start against `own-fox-x5` and E64's Yoshi.
- **Dolphin,** as E65: 40 of 48 against Phillip's Fox, Falco and Marth and HAL's Master Fox.
- **Ladder,** the real test, 50 matches after a swap Mateo approves: any wins against ligma fox (0-25 now), more than half against dragon (8-17), and a better rating than Fox 33.0 and Falco 30.3.

## Result

## Verdict
