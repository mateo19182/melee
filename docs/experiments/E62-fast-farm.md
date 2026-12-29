---
id: E62
title: A faster trainer, then Muon and more updates per step
date: 2026-12-28
status: done
result: a step takes 17 s instead of 95 s with the GPU to itself, 27 to 30 s with it shared, and learns the same (109 of 192 against the pilot at step 200, 115 against its 130 of 384 on the Phillip exam); four minibatches lose 41-151 to the plain recipe; Muon ties, 99 of 192 and 122 of 384
verdict: Use the new trainer with the pilot's recipe: Adam, two updates a step
runs: rcp-adam, rcp-adam-mb4, rcp-muon
prs: 202, 203
follows: E61, E39, E42
---

## Question

E61 works, and the next stage adds four characters. At 95 s a step it would take 3.5 days to give each character a finished Falco's practice, and 20 times that for the ladder Yoshi's.

1. **Can the same step run several times faster without changing what is learned?**
2. **Does the policy learn more from the same games** with Muon, or with more updates per step? Our imitation training uses Muon (E39); RL has always used Adam, and makes two updates from 229,000 decisions, each moving the policy by a KL of about 0.00003 against a guard at 0.005.

## Setup

**The trainer.** Three quarters of a step went on playing the games, nearly all of it on building Python objects seat by seat around the GPU call. Changes:

- **Inputs, pads and rewards for all seats at once** (`farm/columns.py`), instead of through libmelee and slippi-ai objects. `tests/test_columns.py` plays 12 games on all stages, Ice Climbers and item users among them, and requires every input and every pressed pad to be equal to the old path's, and rewards to within 1e-12.
- **256 lanes for 512 frames** instead of 64 for 2,048: the same games' worth of data a step. A model's step costs the GPU about 5 ms however few seats it has.
- **Models of a frame side by side** on the GPU, each on its own stream, with one upload and one download each.
- **The simulator on 8 threads** (`farm/envs.py`; games are byte-identical to one thread's).
- **`--compile`** for the update (3 to 6 times faster a pass, outputs equal to 5e-5 on logits of up to 66), and the actors' caches stay on the GPU (2.4 GB).

In short runs a step took about 17 s with the GPU nearly to itself, and 36 s with another job using it fully. The first step also compiles, for up to three minutes when nothing is cached. With `--seat-groups 16` the trainer peaks at 7.8 GB; at 4 groups the first launch ran out of memory next to other jobs holding 15 GB.

**The runs** (`train/own/recipes.sh all`), 200 steps each from `own-pre2-10m` with the pilot's settings:

| Run | Change |
|---|---|
| `rcp-adam` | none: the pilot's recipe on the new trainer |
| `rcp-adam-mb4` | `--minibatches 4`: eight policy updates a step instead of two |
| `rcp-muon` | `--muon 0.0017`: Muon on the backbone's attention and feed-forward matrices, Adam on the rest. The rate gives those matrices Adam's root-mean-square step at 6e-5 |

## Judged by

At step 200, 2 frames:

- **Same learning:** `rcp-adam` wins 77 to 115 of 192 in the four mirrors against the pilot's step 200 (even, two standard errors and a little), and about as many of the 384 Phillip exam games as the pilot's 130 (100 or more).
- **A better recipe:** 115 or more of 192 in the mirrors against `rcp-adam`, and no fewer Phillip wins. If both win, a fourth run combines them.
- No step undone by the guard.

One seed each: a small difference would not show.

## Result

**Mirrors at step 200** (2 frames, wins of 48, stocks a game):

| | Fox | Falco | Marth | Yoshi | Of 192 |
|---|---|---|---|---|---|
| `rcp-adam` against the pilot's step 200 | 29 (+0.48) | 27 (+0.29) | 28 (+0.27) | 25 (+0.02) | **109** |
| `rcp-adam-mb4` against `rcp-adam` | 9 (-1.46) | 16 (-0.90) | 9 (-1.29) | 7 (-1.25) | **41** |
| `rcp-muon` against `rcp-adam` | 31 (+0.62) | 30 (+0.44) | 16 (-0.71) | 22 (-0.25) | **99** |

- **The new trainer learns the same,** inside the band set before. KL from the base at step 200: 0.0345 against the pilot's 0.0350.
- **Four minibatches are clearly worse** at every character. The policy moved further from the base (KL 0.048) and its entropy fell (0.66 against 0.74).
- **Muon ties** overall, below the bar of 115: ahead at Fox and Falco, behind at Marth, about level at Yoshi. It moved the policy twice as far from the base (KL 0.078).
- No step undone in any run. With other jobs on the GPU a step averaged 27 to 30 s.

**The Phillip exam at step 200**, wins of 96 a character:

| | Fox | Falco | Marth | Yoshi | Of 384 |
|---|---|---|---|---|---|
| Pilot | 45 | 24 | 25 | 36 | 130 |
| `rcp-adam` | 41 | 25 | 27 | 22 | 115 |
| `rcp-adam-mb4` | 36 | 9 | 13 | 17 | 75 |
| `rcp-muon` | 52 | 29 | 30 | 11 | 122 |

`rcp-adam` passes the bar of 100. Its Yoshi is the one character well below the pilot's, though level with it head to head.

**Platform input for the next run.** Our imitation data has no Fountain of Dreams platform heights, so our models do not read them. `own/widen.py` adds that input to a finished model with zero weights: `own-pre2-10m-fod` plays like `own-pre2-10m` (logits equal to 1e-5 with the platforms moved) and can learn to use it in RL.

## Verdict

The next run (E63) uses the new trainer with the recipe unchanged. More updates from the same games hurt. Muon is not worse overall but uneven across characters, at one rate and one seed; nothing here argues for switching.
