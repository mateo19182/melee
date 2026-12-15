---
id: E50
title: Delay: the no-delay model reading a simulated future
date: 2026-12-15
status: running
result:
verdict:
runs: own-ahead
prs:
follows: E48, E47
---

## Question

`own-rl-2` step 1,100 rates 1,916 at no delay and 1,167 at 2 frames (E48), where it is only told the delay by its name code. **How much of that loss comes back if the no-delay model reads a prediction of the frame its pad will land on?** This is the ceiling of any world model, measured before building one: the simulator is the model, and the only guess is the opponent's inputs.

## Setup

`farm.run` with the new player option `ahead=N`: the player has N frames of input delay; each frame a second simulator batch copies the lane, lands the player's N pending pads while the opponent holds its last input, and the model (name code 35, no delay) reads that frame. With a right guess this is exactly no-delay play. `train/own/eval-ahead.sh`, 64 games a match, the model three ways:

- **Look-ahead:** `ahead=2`, name code 35.
- **Told the delay:** `delay=2,own=1`, name code 37 (today's way).
- **No delay:** the ceiling.

Opponents: Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master Fox, Faynt's line at 2 frames. Then look-ahead at 1, 4, 6 and 10 frames against the first two.

## Judged by

- Wins of 64 per way and opponent, and the share of frames where both players were as guessed N frames earlier (position, action, percent, stocks).
- Look-ahead near the no-delay number means a predictor is worth building for live play, where the simulator cannot be used and a learned one would stand in. Near the told-the-delay number means the opponent's unpredictability is the cost and a predictor will not recover it.
- The 4, 6 and 10 frame matches show how far it carries; from this server stomped is 10.

## Result

## Verdict
