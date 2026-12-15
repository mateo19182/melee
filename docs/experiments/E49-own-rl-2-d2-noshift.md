---
id: E49
title: RL under delay: is the shifted credit what degrades it?
date: 2026-12-15
status: done
result: without the shift the run stays stable (drift 0.064 at step 200 against 0.351) and wins 47, 48, 48, 48 of 48 at step 150 (start 34, 47, 46, 40)
verdict: the shifted credit was the cause; RL at a delay with `own` runs with --no-shift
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

Same run as E48 with `--no-shift`, 200 steps at 2 frames. Wins of 48 against Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master Fox and Faynt's line at 2 frames:

| Step | No shift (this run) | Shifted (E48) | Randomness, no shift / shifted | Drift, no shift / shifted |
|---|---|---|---|---|
| 0 | 34, 47, 46, 40 | same | | |
| 50 | 38, 48, 47, 35 | 37, 47, 48, 42 | 0.75 / 0.76 | 0.014 / 0.015 |
| 100 | 43, 47, 48, 48 | 37, 47, 45, 41 | 0.75 / 1.06 | 0.038 / 0.093 |
| 150 | **47, 48, 48, 48** | 38, 44, 48, 39 | 0.79 / 1.13 | 0.054 / 0.234 |
| 200 | 44, 47, 48, 48 | 27, 47, 44, 38 | 0.76 / 1.09 | 0.064 / 0.351 |

- Randomness is the policy's entropy and drift its KL from the starting policy.
- Step 100 has been live on stomped.dev at 2 frames since 2026-12-15, served from us-east-1: 18 wins and 5 losses in its first 23 full matches, no missed frames.

## Verdict

**The shifted credit was what degraded RL under delay.** With the policy and the value net both reading the pending pads, the advantage at a frame already belongs to the pad chosen at that frame; moving it by the delay pairs each choice with noise, and the policy only grows more random.

- `--no-shift` is how any run with a delay and `own` is launched from now on.
- Best checkpoint: step 150 (191 of 192). The anti-Yoshi Fox went from 34 to 47 of 48.
- Not measured: Dolphin at 2 frames (E48's start rated 1,167), and whether Faynt's own delay run (E33) failed for the same reason; it had no shift.
