---
id: E63
title: One model for eight characters
date: 2026-12-29
status: running
result:
verdict:
runs: own-shared-2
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

## Result

## Verdict
