---
id: E63
title: One model for eight characters
date: 2026-12-29
status: running
result:
verdict:
runs: own-shared-2, own-shared-2-muon, own-shared-2-adam
prs:
follows: E61, E62
---

## Question

The pilot (E61) learned four characters at once and passed its exam, but stayed behind our finished specialists. **With all eight characters and about a finished Falco's practice each, does one model reach the specialists?** The goal is a Yoshi better than the ladder's (E58), and better versions of the others too.

## Setup

`train/own/eight.sh train`: `own-shared-2`, 3,800 steps with E62's trainer and the pilot's recipe (delays 0 to 4 dealt over the seats, self-play plus its own past and the base).

- **Optimizer:** Muon at 0.0017 on the backbone's matrices, Adam at 6e-5 on the rest. E62 found it level with Adam alone (99 of 192 head to head; 122 against 115 of 384 in the exam), and Mateo prefers it. Yoshi was its weakest character there (11 against 22 of 96), so Yoshi is what to watch.
- **Characters:** Fox, Falco, Marth, Sheik, Captain Falcon, Jigglypuff, Peach, Yoshi. Every game draws both players' characters, Yoshi twice as often as each other one (2 in 9).
- **Start and leash reference:** `own-pre2-10m-fod`, the all-character base with Fountain's platform heights as an input. It starts over rather than from the pilot, which lacks that input.

## Judged by

`eight.sh checks`, at 2 frames, every 400 steps and at the end:

- **Mirrors against the finished specialists,** 48 games each: Fox (E55), Falco (E56), Marth step 650 (E59) and the ladder Yoshi (E58). The pilot's step 800 won 10, 18, 12 and 0.
- **Mirrors against the checkpoint of the check before,** 48 games as each of the eight.
- **The Phillip exam,** 24 games as each character against four agents. The pilot's step 800 won 92, 80, 80 and 71 of 96.

**Works** if at the end it wins 24 or more of 48 against the Fox, Falco and Marth specialists. **The Yoshi goal** is 25 or more of 48 against the ladder Yoshi. That one has had many times the practice, so it may take a second, Yoshi-heavier run from this model.

**Stop and rethink** if two checks in a row show no progress: neither more specialist wins in total nor 212 or more of 384 (55%) against the check before.

## Notes

- **GPU faults (2026-12-29).** From step 400 the checks ran next to training and crashed 23 times, and training twice (it resumes from its last checkpoint), each with an NVIDIA Xid 31 page fault at an address of the other process. Two plain `farm.run` matches side by side reproduce it: 7 faults in 170 s with each model's CUDA graph replayed on its own stream (E62's trainer), none in 95 s on the default stream. `GraphStep` replays on the default stream now. The cause below that, driver or card, is unknown. `results.jsonl` also holds the games of crashed attempts: count the last 48 of each pairing.

- **Muon's rate was too high (2026-12-29).** Stopped at step 1,200. The Phillip exam stood still from step 400 to 800 (Fox 65 and 60 of 96, Falco 38 and 39, Marth 28 and 37, Sheik 55 and 54, Falcon 19 and 23) and Yoshi's 23 at step 400 was half the pilot's 46. Step 800 won 218 of 384 against step 400, but only 11 of 192 against the specialists (6 before). E62 matched Muon's rate to Adam's by the size of the weight step; the policy moves 5 to 7 times as far a step (KL old to new 1.6e-4 against 2.4e-5) and twice as many samples are clipped (0.20 against 0.11).
- **Two branches from step 1,200** (`eight.sh branches`), 200 steps each: Muon at 0.0007, which by the square of the rate should move the policy about as far as Adam did, and Adam alone at 6e-5 (starting its averages fresh). Then 48-game mirrors as all eight, against each other and against step 1,200. The winner goes on as the main run. Muon keeps its place unless Adam wins 212 or more of 384 against it.
- **Adam won all eight characters** (wins of 48, stocks a game):

| | Fox | Falco | Marth | Sheik | Falcon | Puff | Peach | Yoshi | All, of 384 |
|---|---|---|---|---|---|---|---|---|---|
| Adam against Muon 0.0007 | 42 | 38 | 41 | 38 | 39 | 33 | 38 | 36 | 305 (+1.13) |
| Adam against step 1,200 | 42 | 46 | 44 | 45 | 44 | 41 | 47 | 44 | 353 (+1.77) |
| Muon 0.0007 against step 1,200 | 39 | 38 | 39 | 31 | 37 | 32 | 33 | 34 | 283 (+0.95) |

- **The run goes on from the Adam branch** as `own-shared-2-adam`, to step 3,800, with checks at 1,400 (its mirrors against step 1,200 are the ones above), 1,600 and every 400 after. How much of the jump is Adam and how much is the smaller step after a too large one isn't separated; only one Muon rate below 0.0017 was tried.

## Result

## Verdict
