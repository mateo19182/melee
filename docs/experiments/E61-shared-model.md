---
id: E61
title: One model for several characters, by self-play from the all-character base
date: 2026-12-27
status: running
result:
verdict:
runs: own-shared-1
prs:
follows: E27, E39, E47, E58
---

## Question

The goal is a bot for every competitive character that holds up against bots and people it never practised with. One specialist at a time, each trained on our own bots, is not getting there:

- Our Falco ties our Yoshi and goes 0-25 against `dragon` on stomped.dev; our Fox goes 1-21.
- Yoshi's last three long ladder runs won 95%, 93% and 94%, whatever the farm said about each new version.
- E58's Yoshi model asked to play another character, against that character's imitation-only specialist (32 farm games, 2 frames): Falco 17, Fox 12, Marth 0. A Yoshi fine-tune plus RL did not lift the others.
- Faynt's RL on Fox mirrors, from a model of all characters, lifted Yoshi, Marth and Falco too (E27). Phillip's strongest all-character models are trained to play and face 18 characters.

**Can one 10M model learn four characters at once by self-play, without spreading itself too thin, and does the gain show against bots it never trained on?**

## Setup

`train/own/shared.sh train`: `farm.rl own-shared-1` from the all-character base `own-pre2-10m` (E39), also the reference of the KL leash. 800 steps, `--lr 6e-5 --critic 4x256 --critic-opponent`.

- **Characters:** Fox, Falco, Marth, Yoshi. Every game draws both players' characters (`--characters`), so all 10 matchups are played.
- **Delay:** 0 to 4 frames, dealt over the learner's seats and told to each by its name code (`--delays`).
- **Lanes, 64:** itself 48, two of its own earlier checkpoints 6 each (`@past1`, `@past2`, drawn again at every save, newer ones likelier), the base under Platinum, Diamond, Master and pro name codes 4.
- **No outside bot in training.** Phillip, HAL and Faynt are only the exam.

Launched 2026-12-27 13:24, sharing the GPU with E59.

## Judged by

**Exam** (`shared.sh exam`), steps 0, 200, 400, 600 and 800 at 2 frames, 24 games as each of the four characters against Phillip's v6.2 Fox, Falco and Marth, its super-gm Sheik, HAL's Master Fox and Faynt's Arena Fox: 144 games a character.

While E59 trains on the same GPU only the four Phillip opponents play (`shared.sh tests`): HAL ran out of GPU memory. HAL and Faynt catch up on the saved checkpoints when E59 ends.

- **Works:** at step 800 every character wins at least 30 more of its 144 than at step 0, and none loses ground against any one opponent (4 games or more).
- **Not too thin:** a quarter of the learner's seats play Yoshi, so step 800 has had about as much Yoshi as `ctl-own-6e5` (Yoshi only, no delay) at step 225. Its Yoshi wins 24 or more of 48 against that checkpoint at no delay. `ctl-own-6e5` started from a Yoshi fine-tune, so this is a hard bar.
- **Learning carries over** if it also wins 24 of 48 against `ctl-own-6e5` step 400.
- **Stop at step 400** if fewer than two characters have gained 15 games on the exam.

If it works: add Sheik, Captain Falcon, Jigglypuff and Peach, and train a fresh opponent against the result to see how long it holds.

## Result

**Step 200 (12-27), the Phillip part of the exam,** wins of 96 (stocks a game):

| Playing as | Pilot, step 0 | Pilot, step 200 | Specialist, similar practice | Specialist, finished |
|---|---|---|---|---|
| Fox | 1 (-2.86) | 45 (-0.19) | | |
| Falco | 1 (-2.85) | 24 (-1.10) | 14 (-1.38), `own-falco-x2` step 100 | 84 (+1.47), step 700 |
| Marth | 0 (-3.14) | 25 (-0.88) | 8 (-1.89), `own-marth-x1` step 100 | 68 (+0.92), step 500 |
| Yoshi | 0 (-2.88) | 36 (-0.54) | 14 (-1.56), `ctl-own-6e5` step 75 | 96 (+3.35), E58 step 400 |

- All 16 pairings improved. Weakest: Falco against Phillip's Fox (0 of 24) and Yoshi against its Sheik (2 of 24).
- **Similar practice** counts policy steps times learner seats: about 5,000 to 5,900 a character, after the 23 warm-up steps. At that point the shared model is ahead at all three characters, though the specialists started from an imitation stage on their own character. The runs also differ in opponents, and `ctl-own-6e5` trained at no delay but played here at 2 frames.
- **The exam is too easy at the top.** The Falco that wins 84 of 96 went 0-25 against `dragon` on stomped.dev, and the live Yoshi wins all 96. It follows early progress; it does not predict the ladder.
- Step 0 wins almost nothing, so stocks a game are read next to wins.

## Verdict
