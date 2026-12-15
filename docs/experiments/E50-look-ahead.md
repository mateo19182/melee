---
id: E50
title: Delay: the no-delay model reading a simulated future
date: 2026-12-15
status: done
result: at 2 frames look-ahead beats being told the delay (54 against 51 of 64 against the anti-Yoshi Fox; no delay 62); at 10 frames it wins 2 of 64
verdict: explicit prediction only pays at 1 to 2 frames and only as far as the opponent guess is right; long delays need training under the delay
runs: own-ahead
prs:
follows: E48, E47
---

## Question

`own-rl-2` step 1,100 rates 1,916 at no delay and 1,167 at 2 frames (E48), where it is only told the delay by its name code. **How much of that loss comes back if the no-delay model reads a prediction of the frame its pad will land on?** This is the ceiling of any world model, measured before building one: the simulator is the model, and the only guess is the opponent's inputs.

## Setup

`farm.run` with the new player option `ahead=N`: the player has N frames of input delay; each frame a second simulator batch copies the lane, lands the player's N pending pads while the opponent holds its last input, and the model (name code 35, no delay) reads that frame. With a right guess this is exactly no-delay play. `train/own/eval-ahead.sh`, 64 games a match, the model three ways:

- **Look-ahead:** `ahead=2`, name code 35.
- **Told the delay:** `delay=2,own=1`, name code 37 (today's way).
- **No delay:** the ceiling.

Opponents: Phillip's anti-Yoshi Fox, Phillip's Yoshi, Phillip's Master Fox, Faynt's line at 2 frames. Then look-ahead at 1, 4, 6 and 10 frames against the first two.

## Judged by

- Wins of 64 per way and opponent, and the share of frames where both players were as guessed N frames earlier (position, action, percent, stocks).
- Look-ahead near the no-delay number means a predictor is worth building for live play, where the simulator cannot be used and a learned one would stand in. Near the told-the-delay number means the opponent's unpredictability is the cost and a predictor will not recover it.
- The 4, 6 and 10 frame matches show how far it carries; from this server stomped is 10.

## Result

Wins of 64 at 2 frames, `own-rl-2` step 1,100 (stocks a game in brackets):

| Opponent | Look-ahead | Told the delay | No delay | Frames guessed right |
|---|---|---|---|---|
| Phillip's anti-Yoshi Fox | 54 (+1.62) | 51 (+0.91) | 62 (+2.34) | 82.9% |
| Phillip's Yoshi | 64 (+2.53) | 60 (+1.98) | 64 (+3.36) | 86.7% |
| Phillip's Master Fox | 64 (+3.02) | 64 (+2.50) | 64 (+3.19) | 87.9% |
| Faynt's line at 2 frames | 62 (+2.03) | 60 (+1.53) | 64 (+2.52) | 88.4% |

Look-ahead by delay (told-the-delay was not run at these delays):

| Frames | Anti-Yoshi Fox | Guessed right | Phillip's Yoshi | Guessed right |
|---|---|---|---|---|
| 1 | 56 (+2.00) | 90.6% | 64 (+3.19) | 92.7% |
| 2 | 54 (+1.62) | 82.9% | 64 (+2.53) | 86.7% |
| 4 | 42 (+0.72) | 71.0% | 58 (+1.56) | 75.9% |
| 6 | 35 (+0.17) | 60.9% | 42 (+0.58) | 66.2% |
| 10 | 2 (-2.09) | 42.0% | 4 (-1.66) | 49.8% |

- At 2 frames look-ahead is ahead of being told the delay on wins or margin against every opponent, and recovers part of the gap to no delay.
- The guess "the opponent holds its input" loses about 5 points of accuracy a frame, and play falls with it. At 10 frames the model acts on a wrong frame more often than a right one and loses nearly every game.

## Verdict

**A predictor of the present is worth at most a few wins at 1 to 2 frames, and it is not a route to 10 or 12 frames.** With the exact simulator as the model, the whole cost is the opponent's next inputs, and a model trained at no delay has no way to hedge when the guess is wrong.

- For 1 to 2 frames the open test is a better opponent guess (our imitation model in the opponent's seat) against RL under the delay with unshifted credit (E49).
- For long delays the policy must be trained under the delay. Prediction can only help there as a training aid, not as an input the policy trusts.
- Not measured: being told the delay at 4, 6 and 10 frames, and anything in Dolphin.
