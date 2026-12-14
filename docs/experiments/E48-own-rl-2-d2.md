---
id: E48
title: Our own model: the 2-frame stage on top of the stronger no-delay model
date: 2026-12-14
status: running
result:
verdict:
runs: own-rl-2-d2
prs:
follows: E47, E45
---

## Question

[E45](E45-own-rl-0-d2.md)'s 2-frame stage started from a model that lost to `yoshi-rl-1` (9 of 48) and reached 1,259 Elo at 2 frames, about 100 below Faynt's line. [E47](E47-own-rl-2.md)'s step 1,100 beats `yoshi-rl-1` 46 of 48 at no delay. **Does the same stage on the stronger model pass Faynt's line at 2 frames?**

## Setup

`farm.rl own-rl-2-d2`: E45's command with one change, the start. Start and reference `own-rl-2` step 1,100, `--name 37 --items 4 --delay 2`, rate 6e-5, the default pool, 200 steps, a checkpoint every 25. It shares the GPU with `own-rl-2`.

## Judged by

- **`farm.rl_eval` every 25 steps,** 48 games each at 2 frames, E45's four opponents: Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master Fox, Faynt's line at 2 frames. E45's best was 39, 45, 46, 32 at step 150.
- **Dolphin league at 2 frames** for the best checkpoint, E45's five opponents, against 1,259 (E45) and 1,353 (Faynt's line).

## Result

## Verdict
