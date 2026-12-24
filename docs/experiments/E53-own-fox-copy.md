---
id: E53
title: Copies of ligma fox and nescio-fox1 from their public replays
date: 2026-12-24
status: done
result: copies win 7 (ligma fox) and 1 (nescio-fox1) of 96 against E51 step 800; Yoshi's down smash still hits 75% and 66% of the time
verdict: too weak to practise against, and a longer run overfits; dropped for a Fox trained by RL against our Yoshi (E52)
runs: own-fox-copy, own-fox-copy2
prs: 177, 178
follows: E51, E52
---

## Question

`nescio-fox1` and `ligma fox` are the bots that beat our Yoshi, and no Fox we can train against plays like them ([E52](E52-own-fox-exploiter.md)). stomped.dev publishes every match and its rules allow imitating any bot. **Does a copy from replays keep what makes them hard, above all shielding the down smash?** If it does, it goes into Yoshi's pool, directly or after RL against our Yoshi.

## Setup

- **Data:** `own.stomped_replays`: 411 games of `nescio-fox1` (all it has played, 45 of them since 12-16) and about 2,000 of `ligma fox` since 12-04. `own.slp` reads them; `tests/test_own_slp.py` checks it field by field against libmelee and the live parser. One game in twelve is held out.
- **Model:** one fine-tune of our all-character base (E39) for both bots, each under its own unused name code: 50 `ligma fox`, 51 `nescio-fox1`. Both codes start as 37 (a winning Master at 2 frames). The games of `nescio-fox1` are repeated so both get the same share.
- **Delay:** 2 frames, as our bot plays. The delay the two bots really play at is not known.
- `own.train own-fox-copy --init <E39 step 99,182> --copy "ligma fox:50,nescio-fox1:51" --name-from 37 --delays 2 --scale 0.1 --frames 6e7`, a tenth of the pretraining rate as in E40.

Held-out loss before training: 0.970 for `ligma fox`, 0.938 for `nescio-fox1`.

## Judged by

- Held-out loss, to pick the checkpoint: `nescio-fox1` has few games and may overfit.
- 96 farm games of each copy against E51 step 800 at 2 frames: wins and margin (Faynt's Arena Fox at 2 frames: 0 of 48, -3.02), and how much of Yoshi's down smash hits or starts on a shield. Live: 80% and 7% against `ligma fox`, 24% and 45% against `nescio-fox1`.

## Result

**First run (12-24, 25 minutes):** held-out loss fell at every check, from 0.527 at step 100 to 0.458 at step 900, still falling. `train/own/eval-copy.sh`, step 900 as each bot, 96 farm games against E51 step 800, both at 2 frames; `own.smash` for the down smash, with the live games to compare:

| | Wins | Margin | Down smash hits | Started on a shield |
|---|---|---|---|---|
| Copy of `ligma fox` | 7 | -2.00 | 75% | 16% |
| Copy of `nescio-fox1` | 1 | -2.17 | 66% | 31% |
| Live `ligma fox` | 16 of 70 | | 80% | 7% |
| Live `nescio-fox1` | 4 of 4 | | 25% | 45% |

Both start closer to our Yoshi than any Fox at 2 frames in E52. The copy of `nescio-fox1` shields more, but far from what the real one gets out of it. A longer run at a higher rate follows: `own-fox-copy2`, `--scale 0.3 --frames 2.4e8`.

**Second run:** stopped at step 800 of 3,662. It was overfitting: training loss 0.364, held-out loss 0.475, above the first run's 0.458.

## Verdict

**Copies are dropped** (Mateo's call, 12-24). They take on some of the style but little of the strength, and there is not enough data to push them further, above all for `nescio-fox1`. The opponent for Yoshi will be our own Fox, trained by RL to beat it ([E52](E52-own-fox-exploiter.md)).
