---
id: E53
title: Copies of ligma fox and nescio-fox1 from their public replays
date: 2026-12-24
status: running
result:
verdict:
runs: own-fox-copy
prs:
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

## Verdict
