---
id: E63
title: One model for eight characters
date: 2026-12-29
status: planned
result:
verdict:
runs: own-shared-2
prs:
follows: E61, E62
---

## Question

The pilot (E61) learned four characters at once and passed its exam, but stayed behind our finished specialists. **With all eight characters and about a finished Falco's practice each, does one model reach the specialists?**

## Setup

`train/own/eight.sh train`: `own-shared-2`, 3,800 steps with E62's trainer and the pilot's recipe (Adam at 6e-5, delays 0 to 4 dealt over the seats, self-play plus its own past and the base).

- **Characters:** Fox, Falco, Marth, Sheik, Captain Falcon, Jigglypuff, Peach, Yoshi. Every game draws both players' characters.
- **Start and leash reference:** `own-pre2-10m-fod`, the all-character base with Fountain's platform heights as an input. It starts over rather than from the pilot, which lacks that input.

## Judged by

`eight.sh checks`, at 2 frames, every 400 steps and at the end:

- **Mirrors against the finished specialists,** 48 games each: Fox (E55), Falco (E56), Marth step 650 (E59) and the ladder Yoshi (E58). The pilot's step 800 won 10, 18, 12 and 0.
- **Mirrors against the checkpoint of the check before,** 48 games as each of the eight.
- **The Phillip exam,** 24 games as each character against four agents. The pilot's step 800 won 92, 80, 80 and 71 of 96.

**Works** if at the end it wins 24 or more of 48 against the Fox, Falco and Marth specialists. Yoshi is not expected to get there: the ladder Yoshi has had many times the practice.

**Stop and rethink** if two checks in a row show no progress: neither more specialist wins in total nor 212 or more of 384 (55%) against the check before.

## Result

## Verdict
