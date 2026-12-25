---
id: E55
title: Specialists for the other characters, the imitation stage
date: 2026-12-24
status: done
result: all three beat the base at their character (Marth 52 of 64, Fox 45, Falco 44), a smaller gain than Yoshi's 56; the Fox still wins 0 of 48 against our Yoshi
verdict: Good enough to start RL from; imitation alone does not make a sparring partner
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

Validation loss on the character's held-out games (`own.check`), and 64 farm games against the base playing the same character, at 2 frames:

| | base, 0 / 2 frames | fine-tuned, 0 / 2 frames | against the base | stocks a game |
|---|---|---|---|---|
| Falco | 0.844 / 0.844 | 0.813 / 0.813 | 44 of 64 | +0.73 |
| Marth | 0.762 / 0.762 | 0.732 / 0.732 | 52 of 64 | +1.27 |
| Fox | 0.830 / 0.829 | 0.802 / 0.801 | 45 of 64 | +0.72 |
| Yoshi (E40, no delay) | 0.792 | 0.694 | 56 of 64 | |

The loss falls by about 0.03 for each, against 0.10 for Yoshi. Probably because the base has seen far more of these characters than of Yoshi, so there was less left to learn (not tested).

Fox against E51 step 800: 0 of 48 (-3.46 stocks a game), as the base (-3.52).

## Verdict

The imitation stage works for every character tried, with a smaller gain than for Yoshi. It does not move the matchup against our Yoshi at all: that comes from RL, which starts from these weights (Falco in [E56](E56-own-falco.md)).
