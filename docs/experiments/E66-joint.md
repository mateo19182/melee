---
id: E66
title: The shared model learns on, with the new Yoshi as teacher and opponent
date: 2026-12-30
status: done
result: stopped at step 1,099 of 2,400; step 800 beats the start and step 400 (246, then 214 of 384); its Yoshi wins 3 of 48 against E64's
verdict: still improving but slowly; a teacher did not help in 100 steps; specialists come first
runs: own-shared-3-none, own-shared-3-light, own-shared-3-strong
prs:
follows: E63, E64
---

## Question

[E63](E63-eight-characters.md)'s shared model is strong with seven characters, but its Yoshi loses every game to [E64](E64-own-rl-7-d2.md)'s. **Can one model hold that Yoshi too, while the other seven keep improving against it?**

## Setup

`train/own/joint.sh`: `own-shared-3-ARM`, from the shared model's step 3,800 (also the reference), with E63's trainer and Adam at 6e-5.

- **Teacher** (`farm.rl --teach`, new): on frames where the learner plays Yoshi at 2 frames of delay, the teacher's own, the loss adds KL(teacher || learner), averaged over all frames. Its weight falls to 0 at step 1,200, so that Yoshi can go past the teacher. The teacher reads the 128 frames before each rollout instead of a cache; with the learner's own start as teacher that costs a KL of 0.003 at most.
- **Opponents,** 256 lanes: itself 176, two of its past selves 24 each, E64's Yoshi 24, the imitation base 8. Every game draws the learner's character, Yoshi twice as often.
- **Delays:** 0 to 4 as before, but 3 seats in 7 play at 2 frames, the ladder's delay (1 in 5 before).

**The pilot** (`joint.sh pilot`): 100 steps each without a teacher, at weight 0.03 (light) and at 0.1 (strong).

## Judged by

48-game mirrors at 2 frames.

- **Pilot:** the arm whose Yoshi does best against E64's (stocks a game) goes on, if its other seven characters win 168 or more of 336 against the start. Without that, or if no teacher does as well, the arm without one goes on.
- **Then every 400 steps to 2,400** (`joint.sh checks`): all eight against E64's Yoshi, and against the check before. At the end also against the start.
- **Works** if at the end its Yoshi wins 20 or more of 48 against E64's, and the other seven win 200 or more of 336 against the start.
- **Stop and rethink** if two checks in a row win fewer than 212 of 384 against the check before.

## Result

**Pilot (2026-12-31): the arm without a teacher goes on.** After 100 steps, 48 games a cell:

| Arm | KL to the teacher | Yoshi against E64's (won, stocks a game) | Yoshi against the start | Other seven against the start |
|---|---|---|---|---|
| none | not measured | 1, -2.29 | 28 | 178 of 336 |
| light, 0.03 | 1.11 → 0.55 | 0, -2.40 | 14 | 179 of 336 |
| strong, 0.1 | 1.11 → 0.44 | 0, -2.67 | 9 | 157 of 336 |

Imitation did pull the policy towards the teacher's, but halfway there Yoshi plays worse than either. 100 steps cannot tell whether it would come out ahead later; the strong arm also cost the other characters.

The light and strong arms first ran after a fix (#218): the teacher came with its own copy of the controller classes and stopped the first taught step.

**Checks of the long run,** games won of 48:

| Step | Against | Fox | Falco | Marth | Sheik | Falcon | Puff | Peach | Yoshi | All |
|---|---|---|---|---|---|---|---|---|---|---|
| 400 | E64's Yoshi | 20 | 20 | 4 | 2 | 10 | 26 | 16 | 1 | 99 |
| 400 | the start | 36 | 33 | 28 | 30 | 25 | 27 | 30 | 37 | 246 |
| 800 | E64's Yoshi | 22 | 21 | 2 | 1 | 10 | 40 | 15 | 3 | 114 |
| 800 | step 400 | 19 | 28 | 26 | 31 | 27 | 28 | 27 | 28 | 214 |

**Stopped at step 1,099 on 2026-12-31** to give the GPU to the specialists ([E67](E67-spacies.md)), which start from step 1,075. `joint.sh train none` takes it up again from there.

## Verdict
