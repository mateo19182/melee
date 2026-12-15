---
id: E47
title: Our own model: RL against itself, its past checkpoints and the opponents it still loses to
date: 2026-12-12
status: done
result: 2,000 steps; step 1,100 rates 1,917 in Dolphin at no delay (79 of 80, first in the league); step 1,800 wins 333 of 336 farm games and beats step 1,100 48 to 0
verdict: the pool of itself, its past checkpoints and the opponents it still loses to works; step 1,800 is the base for the 2-frame runs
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

**Pool refresh at step 675 (12-13).** By step 600 the training win rate was 1.00 against every past checkpoint and `yoshi-rl-1`, and 0.82 against Arena Fox, so 24 of 64 lanes had nothing left to teach. Same run, resumed with:

| Opponent | Lanes |
|---|---|
| Self-play | 40 |
| This run's steps 200, 400, 500, 600 | 4 each |
| Faynt 10M Arena, Fox | 8 |

`yoshi-rl-1` and E44's checkpoints stay in the evaluation only. Nothing local is left that beats the model, so most of the signal is now self-play.

**Second refresh at step 1,200 (12-14).** Training win rate reached 0.94 to 1.00 against Arena Fox and every past checkpoint. Resumed with self-play 48 and this run's steps 600, 900, 1,100, 1,200 at 4 lanes each: no outside opponent is left that it loses to (step 600 also won 64, 64, 63 of 64 against Faynt 75M Arena as Fox, Falco, Marth, and 59, 64 against 10M Arena as Falco, Marth). The evaluation adds this run's steps 600 and 1,100, since the outside opponents are near 48 of 48.

**Third change at step 1,450 (12-14).** Since step 1,200 every training game is Yoshi against Yoshi. To keep other matchups in training: self-play 40, this run's steps 1,100, 1,200, 1,400 at 4, 2, 2 lanes, and 16 lanes of other characters (Arena Fox, Falco, Marth 4 each; Phillip's anti-Yoshi Sheik and Peach 2 each). These are beaten opponents, kept for coverage, not strength.

## Judged by

- **`farm.rl_eval` every 100 steps,** 48 games each at no delay: `yoshi-rl-1` step 1,000, Faynt Arena Fox, `ctl-own-6e5` step 2,000 (beat step 1,900 55 of 64), and two opponents outside the pool, Phillip's anti-Yoshi Fox and Phillip's Yoshi, to see that it does not forget them.
- **Training log:** win rate per pool opponent, entropy (fell 0.70 to 0.50 over E44's last 200 steps). Two evaluations in a row below the best stop the run for a look.
- **Success:** above half against both `yoshi-rl-1` and Arena Fox at the same checkpoint, held over two evaluations, then the Dolphin league against 1,473.

## Result

Running. `farm.rl_eval`, wins of 48 at no delay, first pool:

| Step | `yoshi-rl-1` s1000 | Arena Fox | E44 step 2,000 | Anti-Yoshi Fox | Phillip's Yoshi |
|---|---|---|---|---|---|
| 0 | 25 | 14 | 6 | 47 | 48 |
| 100 | 30 | 17 | 19 | 45 | 48 |
| 200 | 42 | 18 | 43 | 47 | 48 |
| 300 | 46 | 30 | 48 | 46 | 48 |
| 400 | 47 | 22 | 48 | 46 | 48 |
| 500 | 46 | 24 | 48 | 45 | 48 |
| 600 | 46 | 35 | 48 | 44 | 48 |
| 700 | 47 | 41 | 48 | 46 | 48 |
| 800 | 48 | 44 | 48 | 45 | 48 |
| 900 | 48 | 41 | 46 | 48 | 48 |
| 1,000 | 45 | 44 | 48 | 48 | 48 |
| 1,100 | 46 | 46 | 46 | 46 | 48 |
| 1,200 | 47 | 45 | 48 | 46 | 48 |
| 1,300 | 48 | 45 | 48 | 48 | 48 |
| 1,400 | 44 | 45 | 43 | 46 | 48 |
| 1,500 | 47 | 44 | 46 | 47 | 48 |
| 1,600 | 43 | 46 | 42 | 47 | 48 |
| 1,700 | 43 | 44 | 48 | 47 | 48 |
| 1,800 | 46 | 48 | 47 | 48 | 48 |
| 1,900 | 45 | 47 | 48 | 47 | 48 |
| 2,000 | 43 | 48 | 47 | 47 | 48 |

Against this run's own step 1,100: 20 of 48 at step 1,100 (itself), then 30, 37, 40 at steps 1,200, 1,300, 1,400. Self-play alone keeps improving it against its past self while the outside opponents hold.

Steps 1,500 to 2,000 against step 1,100: 44, 44, 45, 48, 47, 48 of 48. Against step 600: 47, 47, 47, 48, 45, 48. The run ended at step 2,000 on 12-15; entropy 0.64 to 0.69 over the last 500 steps.

Entropy 0.57 to 0.66 throughout, no fall. Steps 700 on are with the pool of the first refresh.

**Dolphin league, step 1,100, no delay** (16 games each, 12-14): 15 against Arena Fox, 16 against each of `yoshi-rl-1` step 1,000, `yoshi-rl-1` step 400, Phillip's anti-Yoshi Fox and Phillip's Yoshi. **1,917 Elo over 80 games, first in the league,** ahead of Arena Fox (1,508) and `yoshi-rl-1` (1,451). With 79 wins of 80 the Elo is a lower bound more than a measure.

## Verdict

**The pool works: itself, its own past checkpoints, and only the outside opponents it still loses to.** From a model that rated 1,473 the run reached first place in the Dolphin league at no delay by step 1,100, and kept improving against its own past through step 1,800 with no fall in entropy.

- Best checkpoint: step 1,800 (333 of 336 over the seven farm opponents; step 2,000 has 329). It is the start of E51.
- The farm opponents are saturated: every one is at 43 or more of 48, so later checkpoints can only be told apart by playing each other.
- At 2 frames the same model is far weaker (E48: 1,167), which E49 traced to the shifted credit and E51 follows up.
- Not measured: Dolphin for any checkpoint after step 1,100.
