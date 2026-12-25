---
id: E56
title: A Falco to practise against
date: 2026-12-25
status: running
result:
verdict:
runs: own-falco-x1, own-falco-x2
prs:
follows: E52, E55
---

## Question

[E52](E52-own-fox-exploiter.md)'s Fox started from Faynt's Arena, which already had RL. The other specialists start from our imitation stage ([E55](E55-own-characters.md)). **Can RL at 2 frames take our imitation Falco to beating our Yoshi?**

## Setup

`farm.rl --character FALCO`, start and reference `own-falco-ft` step 15,258, `--name 37 --items 4 --delay 2 --lr 6e-5 --critic 4x256 --critic-opponent`, the no-shift default.

**First try, `own-falco-x1`, stopped at step 33:** 64 lanes of our Yoshis, 56 of them RL-trained. Falco won 1 of 700 games against those and 22 of 46 against the imitation Yoshi. E52's Fox had started at 2 of 48 against its target; this one had nothing to learn from.

**`own-falco-x2`, 800 steps:** a ladder of Yoshis, all at 2 frames, and Falco itself. Farm games of the starting Falco, 24 each: 2 against `ctl-own-6e5` step 150 (-2.12), 0 against step 300 (-2.79).

| Opponent | Lanes |
|---|---|
| Itself | 12 |
| `own-yoshi2-ft`, imitation only | 10 |
| `ctl-own-6e5` steps 50, 150, 300 | 10, 10, 8 |
| E45 step 150 | 6 |
| E51 step 800 | 4 |
| E54 step 200 | 4 |

## Judged by

- `farm.rl_eval` every 50 steps, 48 games against E54 step 200 and `ctl-own-6e5` step 300.
- **Works:** 24 of 48 against E54 step 200; then it joins Yoshi's pool. Once it beats the lower rungs, they are replaced by harder ones.
- **Look again** at step 200 if it still loses most games to `ctl-own-6e5` step 300.

## Result

## Verdict
