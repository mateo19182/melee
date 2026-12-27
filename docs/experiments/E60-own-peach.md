---
id: E60
title: Our own Peach to practise against, imitation and then RL
date: 2026-12-27
status: running
result:
verdict:
runs: own-peach-ft
prs:
follows: E55, E59
---

## Question

`nescio-peach1` went 7-2 against E54's Yoshi and is level with us on stomped.dev; our Yoshi has only practised against Phillip's Peach, which it beats. **Does the recipe of E55 and E59 give a Peach that wins half its games against our Yoshi?**

## Setup

1. `train/own/finetune-chars.sh PEACH`: E55's imitation stage, 1 billion frames of human Peach games.
2. `farm.rl --character PEACH --balance` from it, with E59's settings and first lanes.

## Judged by

- Stage 1: validation loss against the base's on the same games, and 48 farm games against `ctl-own-6e5` step 300 as the RL run's step 0.
- Stage 2: `farm.rl_eval` every 50 steps, 48 games against `ctl-own-6e5` step 300 and the live Yoshi. **Works:** 24 of 48 against the live Yoshi; then it joins Yoshi's pool.

## Result

## Verdict
