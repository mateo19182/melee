---
id: E71
title: Fox at one frame of delay, as nescio's bots play
date: 2027-01-01
status: running
result:
verdict:
runs: own-fox-d1
prs:
follows: E68
---

## Question

What do nescio's bots have that ours lack? From stomped.dev's public matches and replays (`own.reaction`):

- **They react one frame sooner.** After being hit, a bot's stick first changes at a fixed frame. Our Yoshi, at lead 3 (2 frames of delay), goes from 22% of hits with a new stick position to 34% at +3. Every nescio bot jumps at +2: the Fox from 19% to 55%, the Falco from 21% to 60%. So they most likely play at 1 frame of delay.
- **They got much better on 12-25.** Before that day `nescio-fox1` was 0-9 against ligma fox; since then it is 10-0. `nescio-falco1` went from 31-16 to 11-1.
- **The Fox wins the way our Foxes without delay do** ([E52](E52-own-fox-exploiter.md)): against our Yoshi, up smash is 37% of its damage and shine 20%. So we practise against the right style.

Without any training for it, E68's Fox at 1 frame beats itself at 2 frames 56 of 96 (+0.33 stocks). **How much better is a Fox trained at 1 frame, against opponents at 1 frame or none?**

To serve it, the bot must answer in one frame: 11 ms for the round trip (2.5 ms) and the decision (8.3 ms at the median, 10 at p95), too tight. `melee_llm/bots/faynt_fast.py` computes the whole decision in NumPy instead: 2.0 ms at the median instead of 7 on this server (2.6 at p99), with the released model's probabilities to within 1e-5 over 7,500 real frames. On the ladder host: 3.0 ms, 3.4 at p99, so about 6 of the 11 ms with the round trip.

## Setup

`train/own/fox3.sh`: start and reference E68's Fox step 400, 800 steps at 1 frame (name code 36), settings as E68. The 256 lanes: itself 64, `own-fox-x5` 40, `own-fox-x3` 32, E69's Yoshi 32, E70's Falco 32, its start 16, the shared Puff 12, Marth 12, Sheik 8 and Peach 8. All but the two Foxes without delay play at 1 frame.

## Judged by

48 farm games each at every 200 steps, at 1 frame. **Works** with 32 or more against its start, also at 1 frame, 10 or more wins above step 0 against the two Foxes without delay together (of 96), and no fall of more than 4 against E69's Yoshi and E70's Falco. Then a short Dolphin check, the decision time on the ladder host at lead 2 (p99 of round trip and decision under 11 ms), and the ladder.

## Result

Wins of 48 (stocks a game), all at 1 frame:

| Step | Its start | E69's Yoshi | `own-fox-x5`, no delay | `own-fox-x3`, no delay | E70's Falco | Shared Puff |
|---|---|---|---|---|---|---|
| 0 | 22 (+0.00) | 31 (+0.52) | 22 (-0.21) | 28 (+0.58) | 35 (+1.02) | 44 (+2.04) |
| 200 | 29 (+0.54) | 32 (+0.56) | 33 (+0.92) | 28 (+0.79) | 40 (+1.42) | 44 (+2.15) |
| 400 | 41 (+1.42) | 39 (+1.19) | 39 (+1.56) | 36 (+1.17) | 43 (+2.00) | 46 (+2.19) |
| 600 | 44 (+1.94) | 42 (+1.58) | 42 (+2.08) | 42 (+1.85) | 43 (+2.27) | 43 (+2.33) |
| 800 | 47 (+2.21) | 45 (+1.98) | 46 (+2.48) | 43 (+2.27) | 48 (+2.69) | 46 (+2.54) |

89 of 96 against the two Foxes without delay, 50 at the start; 47 of 48 against its start; better against every opponent except the shared Puff, which it already beat 44 of 48. Still rising at the end.

Today's other bots at 1 frame, untrained for it, against themselves at 2 (96 games each): Falco 63, Fox 56, Yoshi 53.

Short Dolphin check at 1 frame, with the NumPy decision: 12 of 12.

## Verdict
