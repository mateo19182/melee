---
id: E65
title: The new Yoshi and the shared Fox and Falco in Dolphin, then on the ladder
date: 2026-12-30
status: running
result:
verdict:
runs:
prs:
follows: E63, E64
---

## Question

[E63](E63-eight-characters.md) and [E64](E64-own-rl-7-d2.md) were judged in our simulator, nearly always against our own bots. **Do their gains hold in Dolphin, and against other people's bots on stomped.dev?**

## Setup

Three bots at 2 frames, in place of the ones on the ladder until 12-28:

| Bot | Before | Now |
|---|---|---|
| `m19182-yoshi` | `own-rl-6-d2` step 400 (176-9) | `own-rl-7-d2` step 400 |
| `m19182-fox` | `own-fox-x4` step 100 | the shared model, step 3,800 |
| `m19182-falco` | `own-falco-x2` step 700 | the shared model, step 3,800 |

The shared model reads Fountain's platform heights. Our ladder replays carry them (over 1,000 events a game in three Fountain replays).

## Judged by

- **Dolphin** (`train/own/real-dolphin.sh`), 12 games against each opponent: Yoshi against Phillip's anti-Yoshi Fox and Marth, his Master Fox, HAL's aMSa and Faynt's Arena Fox; Fox and Falco against Phillip's v6.2 Fox, Falco and Marth and HAL's Master Fox. **Pass:** Yoshi 54 of 60, Fox and Falco 40 of 48 each. A bot that fails stays off the ladder.
- **The ladder,** once Dolphin passes: rating and record per opponent against each bot's predecessor, after a day or 50 matches. Losses by opponent decide what the next run trains against.

## Result

## Verdict
