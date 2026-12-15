---
id: E49
title: RL under delay: is the shifted credit what degrades it?
date: 2026-12-15
status: running
result:
verdict:
runs: own-rl-2-d2-noshift
prs:
follows: E48, E45, E43
---

## Question

Every RL run under delay degrades after 100 to 400 steps (E43, E45, E48), and none at no delay does (E44, E47). **Is the cause the way the trainer credits actions under delay?**

**The suspect.** Since PR #128 `farm.rl` shifts advantages by the delay: the pad chosen at frame t gets the advantage measured at t + N (`learner.shift`, slippi-ai's alignment). That is right when the model does not see its pending pads. Ours does: with `own` (the default under delay) the policy and the value network read the pads already chosen, so the value at t + N already knows the pad chosen at t. The advantage at t + N is then the credit of the pad chosen at t + N, and its expectation given the pad chosen at t is zero when the value network is exact. The shift hands each action the credit of the one chosen N frames later: signal only as far as held inputs repeat, noise otherwise. With `own`, the advantage at t is already the right one. The shift was never compared with no shift.

**What the logs show, same learning rate, step 150:**

| Run | Delay | Distance from start (KL) | Entropy, step 24 to 150 |
|---|---|---|---|
| `ctl-own-6e5` (E44) | 0 | 0.030 | 0.66 to 0.56 |
| `own-rl-0-d2` (E45) | 2 | 0.211 | 0.56 to 1.33 |
| `own-rl-2-d2` (E48) | 2 | 0.234 | 0.74 to 1.12 |

Under delay the policy leaves its start seven times faster and gets more random, which is what a noisy gradient does.

## Setup

`farm.rl own-rl-2-d2-noshift`: E48's command with one change, `--no-shift`. Start and reference `own-rl-2` step 1,100, `--name 37 --items 4 --delay 2`, rate 6e-5, the default pool, 200 steps, a checkpoint every 25. It shares the GPU with `own-rl-2`, as E48 did.

## Judged by

- **Training log at steps 50, 100, 150, 200** against E48's: distance from start 0.015, 0.093, 0.234, 0.351; entropy 0.76, 1.06, 1.12, 1.09. The suspect is confirmed if both stay near the no-delay run's (KL 0.03 at step 150, entropy flat).
- **`farm.rl_eval` every 25 steps,** 48 games each at 2 frames, E48's four opponents. E48: anti-Yoshi Fox 34 at step 0, 27 at step 200; Faynt's line at 2 frames 40, then 38. A fix shows as no fall, and a rise against the anti-Yoshi Fox, which is in the pool.
- If it holds, the Dolphin league at 2 frames against 1,167 (E48) and 1,336 (Faynt's line).

## Result

## Verdict
