---
id: E61
title: One model for several characters, by self-play from the all-character base
date: 2026-12-27
status: done
result: from 2 to 323 of 384 against four Phillip agents it never met in training and from 4 to 93 of 96 against HAL; its Yoshi wins 31 of 48 against a Yoshi-only run with as much Yoshi practice; its characters win 10, 18, 12 and 0 of 48 against our finished Fox, Falco, Marth and Yoshi
verdict: Works; sharing a model does not slow the characters down. Next, all eight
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

**All steps,** wins of 96 against the four Phillip agents (stocks a game), and of 24 against HAL:

| Step | Fox | Falco | Marth | Yoshi | HAL: Fox, Falco, Marth, Yoshi |
|---|---|---|---|---|---|
| 0 | 1 (-2.86) | 1 (-2.85) | 0 (-3.14) | 0 (-2.88) | 2, 2, 0, 0 |
| 200 | 45 (-0.19) | 24 (-1.10) | 25 (-0.89) | 36 (-0.54) | 23, 19, 20, 16 |
| 400 | 82 (+1.49) | 65 (+0.66) | 60 (+0.58) | 46 (-0.10) | 24, 23, 23, 21 |
| 600 | 81 (+1.69) | 66 (+0.81) | 70 (+1.06) | 60 (+0.54) | 24, 23, 24, 22 |
| 800 | 92 (+2.32) | 80 (+1.45) | 80 (+1.56) | 71 (+0.98) | 24, 22, 23, 24 |

No pairing ended below step 0. Yoshi against Phillip's Sheik went 0, 2, 2, 3, 12 of 24. Faynt's Arena Fox lost all 24 to every character from step 0 on: it does not cope with the 2 frames of delay it was given, so it measures nothing.

**Mirror matches against our finished specialists,** wins of 48 at 2 frames (stocks a game):

| Step | Fox, `own-fox-x4` s100 | Falco, `own-falco-x2` s700 | Marth, `own-marth-x1` s650 | Yoshi, E58 s400 |
|---|---|---|---|---|
| 400 | 2 (-2.27) | 12 (-1.00) | 7 (-1.50) | 0 (-3.27) |
| 600 | 5 (-2.00) | 14 (-0.94) | 15 (-1.08) | 0 (-3.08) |
| 800 | 10 (-1.25) | 18 (-0.38) | 12 (-0.83) | 0 (-3.08) |

**Against the Yoshi-only run** at no delay, step 800's Yoshi: 31 of 48 (+0.71) against `ctl-own-6e5` step 225, which had as much Yoshi practice, and 18 of 48 (-0.46) against step 400, which had about twice as much.

**The run:** no step undone; entropy rose from 0.70 at step 100 to 0.78, KL from the base from 0.01 to 0.12. About 95 s a step alone on the GPU, 75 of them playing games. systemd-oomd killed it twice on 12-28 when other jobs filled the machine's memory; it resumed from its last checkpoint.

## Verdict

Works: every character passed the exam bar and none is held back by sharing. "Learning carries over" is not met: the Yoshi does not beat a run with twice its practice, so the gain over equal practice is moderate. It is far from our ladder Yoshi, which has had more than 20 times the Yoshi practice.

The Phillip and HAL exam is nearly used up; mirror matches against our specialists are the yardstick for the next run.
