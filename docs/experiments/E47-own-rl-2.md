---
id: E47
title: Our own model: RL against itself, its past checkpoints and the opponents it still loses to
date: 2026-12-12
status: running
result:
verdict:
runs: own-rl-2
prs:
follows: E46, E44
---

## Question

[E44](E44-own-rl-0.md)'s late checkpoints cycle: step 1,900 beats `yoshi-rl-1` 41 of 64 where steps 1,800 and 2,000 win 8 and 9, yet step 2,000 beats step 1,900 55 of 64. Its pool was half self-play and half Phillip agents it beat 99% of the time. **Does the model climb past Faynt's RL Yoshi, without the cycling, when every training game is against itself, a past checkpoint, or an opponent it still loses to?**

## Setup

`farm.rl own-rl-2`, from `ctl-own-6e5` step 1,900, at no delay, `--name 35 --items 4`, rate 6e-5, 2,000 steps. The leash's reference stays the imitation model (`own-yoshi2-ft` step 15,258).

**Why step 1,900.** `train/own/rate-ckpts.sh`, 64 farm games each at no delay, wins:

| Step | `yoshi-rl-1` s1000 | Faynt Arena Fox | `yoshi-rl-1` s400 |
|---|---|---|---|
| 1,500 | 3 | 10 | 64 |
| 1,600 | 1 | 7 | 61 |
| 1,700 | 6 | 15 | 64 |
| 1,800 | 8 | 19 | 64 |
| 1,850 | 20 | 9 | 64 |
| 1,875 | 21 | 13 | 64 |
| **1,900** | **41** | 18 | 63 |
| 1,925 | 14 | 16 | 62 |
| 1,950 | 11 | 16 | 64 |
| 1,975 | 8.5 | 11 | 64 |
| 2,000 | 9 | 16 | 63 |

The checkpoints differ only against `yoshi-rl-1` step 1,000, and step 1,900 is far ahead there. The Dolphin league agrees (16 games each, no delay, 12-12): 7 against `yoshi-rl-1` step 1,000, 5 against Arena Fox, 16 against each of Phillip's anti-Yoshi Fox, Yoshi and Master Fox; **1,473 Elo over 80 games**, third in the league behind Arena Fox (1,556) and `yoshi-rl-1` (1,499). Our previous best was 672.

**The one thing that changes is the pool,** 64 lanes:

| Opponent | Lanes | Why |
|---|---|---|
| Self-play | 32 | always at its own level |
| `ctl-own-6e5` steps 1,700, 1,800, 1,900, 2,000 | 4 each | past selves: a new strategy must keep beating the old ones, which is what stops cycling |
| `yoshi-rl-1` step 1,000, Yoshi | 8 | loses to it at most steps |
| Faynt 10M Arena, Fox | 8 | wins 18 of 64 |

No opponent it already beats is in the pool; those are in the evaluation only. The past selves are fixed at launch: checkpoints of this run are not added as it goes.

## Judged by

- **`farm.rl_eval` every 100 steps,** 48 games each at no delay: `yoshi-rl-1` step 1,000, Faynt Arena Fox, `ctl-own-6e5` step 2,000 (beat step 1,900 55 of 64), and two opponents outside the pool, Phillip's anti-Yoshi Fox and Phillip's Yoshi, to see that it does not forget them.
- **Training log:** win rate per pool opponent, entropy (fell 0.70 to 0.50 over E44's last 200 steps). Two evaluations in a row below the best stop the run for a look.
- **Success:** above half against both `yoshi-rl-1` and Arena Fox at the same checkpoint, held over two evaluations, then the Dolphin league against 1,473.

## Result

## Verdict
