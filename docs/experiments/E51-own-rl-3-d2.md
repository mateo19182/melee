---
id: E51
title: RL at 2 frames from the best no-delay model, unshifted credit
date: 2026-12-15
status: running
result:
verdict:
runs: own-rl-3-d2
prs:
follows: E49, E47
---

## Question

E49 showed that RL at 2 frames works once the credit is not shifted: 200 steps took `own-rl-2` step 1,100 from 34 to 47 of 48 against Phillip's anti-Yoshi Fox. Its step 150 is the bot live on stomped.dev, which plays 2 frames behind from us-east-1. **How strong does the 2-frame bot get with a longer run from our best no-delay model?**

## Setup

`farm.rl own-rl-3-d2`, alone on the GPU once `own-rl-2` ends:

- Start and reference: `own-rl-2` step 1,800, the best no-delay checkpoint (333 of 336 in its farm evals; it beats step 1,100 48 to 0).
- `--name 37 --items 4 --delay 2 --lr 6e-5 --seat-groups 2 --steps 800`, own pads read, credit not shifted (now the default with own pads).
- Pool of 64 lanes: itself 30; Phillip's anti-Yoshi agents (Fox 8, Falco 4, Marth 4, Sheik 2, Peach 2, Yoshi 2); the live bot (E49 step 150) 4; Faynt's line at 2 frames 2; Faynt's Arena Fox 3 and Falco 3. Fox and Falco are weighted up because the live bot's losses are to a Fox and a Falco.

**Pool change at step 475 (12-16).** Step 350 went live on stomped.dev, where every loss but three in 134 matches was to two bots, a Fox and a Falco ranked 2 and 3. `train/own/eval-foxfalco.sh` played step 350 at 2 frames against the 17 Fox and Falco models we have, 48 games each: 46 or more against every Phillip agent and every Faynt 75M or Expert model, 43 against Faynt's 10M Arena Fox and 44 against its Falco. So nothing local is close to those two bots; the Arena Fox and Falco are the least beaten and get 8 lanes each. New pool: itself 30; Arena Fox 8 and Falco 8; step 350 4; E49 step 150 2; Phillip's Fox 4, Falco 2, Marth 2, Sheik 1, Peach 1, Yoshi 1; Faynt's line at 2 frames 1.

What changes against E49: the starting model, the length and the pool.

## Judged by

- `farm.rl_eval` every 50 steps, 48 games at 2 frames against Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master Fox, Faynt's line at 2 frames and the live bot (E49 step 150). E49's best was 47, 48, 48, 48.
- A candidate must beat the live bot clearly (36 of 48 or more) and not fall against the others before it replaces it on stomped.
- Randomness and drift from the start each step: E48's failure showed as entropy above 1.0 and KL above 0.09 by step 100.
- Dolphin at 2 frames for the best checkpoint (E48's start rated 1,167, Faynt's line 1,336).

## Result

## Verdict
