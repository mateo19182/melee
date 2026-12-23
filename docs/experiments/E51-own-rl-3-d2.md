---
id: E51
title: RL at 2 frames from the best no-delay model, unshifted credit
date: 2026-12-15
status: done
result: step 800 beats step 350 in 41 of 48 farm games; in Dolphin at 2 frames they win 93 of 94 and 96 of 96; live on stomped 153-11 and 222-12, rank 1 when stopped
verdict: best 2-frame model, but step 800 does no better live than step 350 against the top Fox; the local pool is used up and the next lever is a copy of that bot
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

All 800 steps ran and stayed stable: entropy 0.74 to 0.80 throughout, KL from the start 0.13 at step 800.

**The regular tests saturated from step 450:** 46 to 48 of 48 against the two Phillip Foxes, Phillip's Yoshi and Faynt's line, 42 to 47 against E49 step 150. So the checkpoints also played step 350, which was live, and Faynt's Arena Fox and Falco (48 games each, 2 frames, 12-17):

| Step | Step 350 | Arena Fox | Arena Falco |
|---|---|---|---|
| 0 | 0 | 36 | 39 |
| 200 | 11 | 35 | 43 |
| 400 | 30 | 42 | 42 |
| 500 | 38 | 43 | 46 |
| 600 | 40 | 47 | 48 |
| 700 | 39 | 46 | 47 |
| 800 | 41 | 48 | 47 |

Most of the gain over step 350 is there by step 500.

**Dolphin league at 2 frames** (`train/own/rl3-dolphin.sh`, 16 games against each, 12-23):

| Opponent | Step 800 | Step 350 | E48's start |
|---|---|---|---|
| CPU 9 Fox | 16 | 16 | 16 |
| HAL's aMSa Yoshi | 15 of 15 | 16 | 16 |
| Phillip's Master Fox | 15 of 15 | 16 | 15 |
| Phillip's anti-Yoshi Fox | 16 | 16 | 9 |
| Phillip's Yoshi | 16 | 16 | 14 |
| Faynt's Arena Fox | 15 | 16 | not played |
| **Elo** | **1,553 (94 games)** | **1,639 (96 games)** | 1,146 (80 games) |

Dolphin failed to start for the two missing games. All three Elo figures come from the same fit. With one loss in 190 games the panel no longer separates the two checkpoints, and their Elo is a lower bound.

**Live on stomped.dev at 2 frames:** step 350 from 12-16 to 12-17 and briefly on 12-22, step 800 from 12-22 to 12-23. The bot was rank 1 (rating 59.7) when stopped on 12-23.

| | Step 350 | Step 800 |
|---|---|---|
| All matches | 222-12 | 153-11 |
| `ligma fox` | 24-8 | 18-6 |
| `dragon` (Falco) | 28-3 | 20-3 |
| `nescio-falco1` | 1-0 | 10-0 |

**Where `ligma fox` beats us** (`python -m own.stomped_stages "ligma fox"`, 56 matches, both checkpoints):

| Stage | Record | Against everyone else | Damage a minute, dealt / taken | Its back air + up air |
|---|---|---|---|---|
| Final Destination | 12-0 | 69-2 | 226 / 159 | 36 |
| Fountain of Dreams | 10-1 | 58-2 | 178 / 165 | 60 |
| Dream Land | 9-1 | 58-1 | 170 / 164 | 57 |
| Pokemon Stadium | 4-2 | 45-0 | 178 / 167 | 66 |
| Yoshi's Story | 6-5 | 59-4 | 181 / 172 | 70 |
| Battlefield | 1-5 | 44-0 | 150 / 191 | 73 |

Its aerials do twice the damage on Battlefield and Yoshi's Story as on Final Destination, which has no platforms. Its up smash takes about 6 in 10 of our stocks on every stage.

**The farm does not show this:** step 800 against Faynt's Arena Fox, 96 games a stage, wins 93 on Battlefield, 92 on Yoshi's Story and 92 on Final Destination.

## Verdict

- **Best 2-frame line so far:** both checkpoints are far ahead of our earlier 2-frame model in Dolphin, and the bot reached rank 1 on stomped. Only the farm puts step 800 ahead of step 350.
- **Beating step 350 in 41 of 48 farm games did not show live:** both win 75% against `ligma fox` and about 90% against `dragon`. Strength against our own line and our local opponents no longer predicts results against the best stomped bots.
- **Battlefield is a problem against `ligma fox`, not a general one.** Six matches there is a small sample; the platform pattern rests on all 56.
- **More steps on this pool are unlikely to fix it.** No local Fox punishes platforms the way that bot does. The next lever is a copy of it, trained on its public replays, as an opponent.
