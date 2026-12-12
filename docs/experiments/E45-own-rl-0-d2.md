---
id: E45
title: Our own model: 2 frames of delay after the no-delay RL
date: 2026-12-12
status: done
result: wins against Faynt's line at 2 frames rose from 6 to 32 of 48 by step 150 (farm), then 17 at step 170. Step 150 rates 1,259 Elo in the Dolphin league at 2 frames, against 672 for our earlier 2-frame model and 1,353 for Faynt's line
verdict: a short stage at 2 frames closes most of the gap to Faynt's line. The gain came between steps 75 and 150 and the last checkpoint fell on every opponent, so the stage needs an evaluation every 25 steps and the best checkpoint, not the last
runs: own-rl-0-d2
prs: 151
follows: E44, E43, E33
---

## Question

[E44](E44-own-rl-0.md)'s model plays at 2 frames by its name code alone and loses 2 of 64 to Faynt's line at 2 frames. **Does a short RL stage at 2 frames close that gap, before the fall-back that long RL under delay brings (E43, E41)?**

## Setup

`farm.rl own-rl-0-d2`: start and reference `ctl-own-6e5` step 2,000, `--name 37 --items 4 --delay 2`, rate 6e-5, the default pool, 170 steps (20 of value warm-up, 3 that only measure, 147 of policy). Faynt's line had about 100 policy steps under delay before its 2-frame level (E33). A checkpoint every 25 steps.

## Judged by

- **`farm.rl_eval` every 25 steps,** 48 games each at 2 frames: Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master Fox, and Faynt's line at 2 frames.
- **Dolphin league at 2 frames** for the best checkpoint, 16 games each against E41's five opponents, against 672 (E41), and 1,391 (Faynt's line).

## Result

170 steps, none undone. `farm.rl_eval`, wins of 48 at 2 frames:

| Step | Anti-Yoshi Fox | Phillip's Yoshi | Master Fox | Faynt's line at 2 frames |
|---|---|---|---|---|
| 0 | 43 | 47 | 47 | 6 |
| 25 | 40 | 45 | 47 | 2 |
| 50 | 43 | 48 | 48 | 9 |
| 75 | 43 | 48 | 48 | 9 |
| 100 | 45 | 47 | 48 | 16 |
| 125 | 41 | 45 | 46 | 25 |
| **150** | 39 | 45 | 46 | **32** |
| 170 | 35 | 42 | 42 | 17 |

Entropy 1.36 to 1.37 at the end, no rise.

**Dolphin league at 2 frames,** step 150, 16 games against each (12-12):

| Opponent | Step 150 | Our E41 step 700 | `yoshi-rl-2-delay` step 125 |
|---|---|---|---|
| CPU 9 Fox | 16 | 15 | 16 |
| HAL's aMSa Yoshi | 16 | 14 | 16 |
| Phillip's Master Fox | 16 | 11 | 16 |
| Phillip's anti-Yoshi Fox | 11 | 0 | 14 |
| Phillip's Yoshi | 14 | 0 | 14 |
| **Elo (80 games)** | **1,259** | 672 | 1,353 (1,391 on 12-06) |

The league did not play step 150 against Faynt's line directly.

## Verdict

- **Yes, a short stage at 2 frames closes most of the gap:** from 672 to 1,259 Elo, about 100 below Faynt's line at the same delay.
- **The route is no-delay RL first, then about 150 steps at the served delay.** The no-delay model can keep improving (E47) and the delay stage is cheap to redo on top of it.
- **Take the best checkpoint, not the last.** Step 170 fell on all four opponents. One evaluation does not say whether that is cycling (E44) or the fall-back of long RL under delay (E43).
- Not tested: starting the stage from step 1,900 instead of step 2,000, and the delay of 1 frame.
