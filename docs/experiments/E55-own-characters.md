---
id: E55
title: Specialists for the other characters, the imitation stage
date: 2026-12-24
status: running
result:
verdict:
runs: own-falco-ft, own-marth-ft, own-fox-ft
prs:
follows: E40, E52
---

## Question

[E52](E52-own-fox-exploiter.md) showed how much one good opponent teaches us about our Yoshi. The plan (12-24) is a specialist per character, all practising against each other, each made as our Yoshi was. **Does our Yoshi's imitation stage give an equally good start for the other characters?**

## Setup

`train/own/finetune-chars.sh FALCO MARTH FOX`: our all-character base (E39) fine-tuned on one character's human games with E40's settings (1 billion frames, a tenth of the pretraining rate, games won by a Master or a pro used twice, delays 0 to 4). Falco and Marth because they come after Fox on the ladder; Fox to compare with E52's, which started from Faynt's Arena.

All three have more data than Yoshi (player sides): Fox 619k, Falco 465k, Marth 297k, Yoshi 73.5k. A billion frames is a fraction of one pass for them. Validation uses one game in six.

The runs share the GPU with E54.

## Judged by

- Validation loss at 0 and 2 frames against the base's on the same games (step 500 is the first check; `own.check` for the base). E40: 0.792 to 0.694.
- 64 farm games of each against the base playing the same character, at 2 frames with the Master-winner code 37. E40's won 56 of 64 at no delay.
- Fox: 48 games against E51 step 800 at 2 frames, where the base won 0 (-3.52) and Faynt's Arena Fox 0 (-3.02).

After this, each goes to RL at 2 frames against our Yoshi and the other specialists. Our Yoshi had about 3,700 steps of RL at no delay first (E44, E47); at about 100 steps in 3 hours that is too slow to repeat for everyone, so RL starts at 2 frames, which has been stable since E49.

## Result

## Verdict
