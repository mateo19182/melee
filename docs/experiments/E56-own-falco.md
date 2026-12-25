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

`own-falco-x2`, wins of 48:

| Step | against `ctl-own-6e5` step 300 | against E54 step 200 |
|---|---|---|
| 0 | 1 (-2.50) | 0 (-3.75) |
| 50 | 1 (-2.08) | 0 (-3.38) |
| 100 | 11 (-0.90) | 0 (-3.31) |
| 150 | 19 (-0.48) | 0 (-3.25) |
| 200 | 27 (+0.29) | 0 (-2.98) |

Past the step 200 check. Practice games over steps 172 to 211: 96% against the imitation Yoshi, 94% and 80% against `ctl-own-6e5` steps 50 and 150, 55% against step 300, 27% against E45, 1 of 118 against E51 and E54.

**New pool from the next checkpoint after step 211:** itself 12, `ctl-own-6e5` steps 150, 300, 450 and 600 on 6, 10, 10 and 10, E45 step 150 on 8, E51 and E54 on 4 each. The critic has one slot per opponent, so steps 450 and 600 take the slots of the imitation Yoshi and step 50.

## Verdict
