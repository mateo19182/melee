---
id: E48
title: Our own model: the 2-frame stage on top of the stronger no-delay model
date: 2026-12-14
status: done
result: the stage added nothing. At step 0, before any RL under delay, the model already wins 40 of 48 against Faynt's line at 2 frames; 200 steps later 38, with the anti-Yoshi Fox down from 34 to 27
verdict: the strong no-delay model plays at 2 frames by its name code alone and needs no delay stage. Its weak spot at 2 frames is the anti-Yoshi Fox. Dolphin rating at 2 frames pending
runs: own-rl-2-d2
prs: 158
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

200 steps, none undone. `farm.rl_eval`, wins of 48 at 2 frames:

| Step | Anti-Yoshi Fox | Phillip's Yoshi | Master Fox | Faynt's line at 2 frames |
|---|---|---|---|---|
| 0 | 34 | 47 | 46 | 40 |
| 25 | 35 | 45 | 48 | 38 |
| 50 | 37 | 47 | 48 | 42 |
| 75 | 38 | 48 | 47 | 39 |
| 100 | 37 | 47 | 45 | 41 |
| 125 | 28 | 46 | 48 | 37 |
| 150 | 38 | 44 | 48 | 39 |
| 175 | 24 | 45 | 45 | 31 |
| 200 | 27 | 47 | 44 | 38 |

Step 0 is `own-rl-2` step 1,100 itself, asked to play at 2 frames with name code 37. Entropy rose to 1.09 by step 200.

## Verdict

- **No.** The stage does not improve the model, and from step 125 it swings downward, as in E45's last checkpoint and E43.
- **It was not needed:** the no-delay model already beats Faynt's line at 2 frames 40 of 48, where E45's start won 6. Strength at no delay carried over to 2 frames.
- **The anti-Yoshi Fox is the weak spot at 2 frames** (34 of 48, against 46 at no delay).
- Pending: the Dolphin league at 2 frames for step 0.
