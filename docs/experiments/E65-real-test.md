---
id: E65
title: The new Yoshi and the shared Fox and Falco in Dolphin, then on the ladder
date: 2026-12-30
status: done
result: all three pass Dolphin; on the ladder Yoshi 83-5 (rank 3), the shared model's Fox 65-27 (9) and Falco 65-24 (10)
verdict: the shared model is a better Fox and Falco than their own runs were; ligma fox still beats both every time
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

**Dolphin, 2026-12-31: all three pass.** Games won of 12:

| Yoshi (`own-rl-7-d2`) | 59 of 60 | | Shared model as | Fox 48 of 48 | Falco 47 of 48 |
|---|---|---|---|---|---|
| all five opponents together | 59 | | Phillip's Marth | 12 | 11 |
| | | | Phillip's Fox, Phillip's Falco, HAL's Master Fox | 12 each | 12 each |

**Ladder:** Yoshi and Fox play since 2026-12-31 00:37 UTC, Falco since 00:46 UTC, 2 frames behind, decisions 8.6 ms at p95. Their matches start at line 1534 of `matches.jsonl`, 356 of `matches-fox.jsonl` and 376 of `matches-falco.jsonl` on the host.

Records after 7 hours (06:56 UTC), against the bots they replaced:

| Bot | Before | Now | dragon | ligma fox | ligma |
|---|---|---|---|---|---|
| Yoshi | 177-9 | 49-3 | 25-1 → 6-1 | 24-3 → 5-2 | 23-1 → 7-0* |
| Fox | 203-152 | 40-17 | 1-45 → 3-5 | 0-52 → 0-9 | 23-22 → 6-1* |
| Falco | 199-176 | 39-14 | 1-49 → 3-5 | 1-50 → 0-7 | 6-38 → 6-0* |

\* as of 06:25 UTC.

The shared model is a better Fox and Falco than their own runs were, but still does not beat ligma fox. None of the three has met nescio's bots yet; the old Fox and Falco went 0-13 against them.

**Final, 2026-12-31 11:06 UTC** (bots paused at Mateo's request until new characters are ready): Yoshi 83-5, rank 3 at 57.3 (177-9 and 59.1 before); Fox 65-27, rank 9 at 32.9; Falco 65-24, rank 10 at 30.9. Against ligma fox 9-4, 0-14 and 0-12; against dragon 10-1, 5-8 and 3-9. No match against nescio's bots.

## Verdict

The gains hold: all three pass Dolphin, and the shared model wins 71% as Fox and 73% as Falco where their own runs won 57% and 53%. The new Yoshi does as well as the old one. ligma fox wins every game against Fox and Falco, which [E67](E67-spacies.md) takes on.
