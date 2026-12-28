---
id: E59
title: Our own Marth to practise against, by RL from the imitation stage
date: 2026-12-26
status: done
result: step 800 wins 37 of 48 against E57 step 400 and 21 of 48 against the live Yoshi (E58 step 400)
verdict: Works; past level with E57 step 400 between steps 700 and 750, about as long as Falco took
runs: own-marth-x1
prs:
follows: E55, E56
---

## Question

`nescio-marth1` beat our live Yoshi in both their games since 12-26 and is above us on stomped.dev. Our Yoshi has only practised against Phillip's Marth, which it beats 48 of 48. **Does E56's recipe, with opponents dealt automatically from the start, give a Marth that wins half its games against our Yoshi, and faster than Falco's 650 steps?**

## Setup

`farm.rl --character MARTH --balance`, start and reference `own-marth-ft` step 15,258 (E55), `--name 37 --items 4 --delay 2 --lr 6e-5 --critic 4x256 --critic-opponent`, 800 steps. First lanes, all Yoshis at 2 frames: itself 10, `own-yoshi2-ft` 12, `ctl-own-6e5` steps 50, 150, 300, 600, 1,500 on 10, 8, 7, 5, 4, E45 step 150 on 4, E51 step 800 on 2, E57 step 400 on 2. `--balance` moves them at each checkpoint.

## Judged by

- `farm.rl_eval` every 50 steps, 48 games against `ctl-own-6e5` step 300 and E57 step 400 (the live Yoshi).
- **Works:** 24 of 48 against E57 step 400; then it joins Yoshi's pool.
- Falco, for comparison: 27 against `ctl-own-6e5` step 300 at step 200; 25 against E54 step 200 at step 650, 24 against E57 step 400 at step 700.
- **Look again** at step 200 if it wins fewer than 12 against `ctl-own-6e5` step 300.

## Result

| Step | `ctl-own-6e5` step 300 | E57 step 400 |
|---|---|---|
| 0 | 0 | 0 |
| 50 | 0 | 0 |
| 100 | 7 | 0 |
| 150 | 28 | 0 |
| 200 | 28 | 0 |
| 250 | 37 | 0 |
| 300 | 46 | 1 |
| 350 | 45 | 1 |
| 400 | 44 | 0 |
| 450 | 45 | 0 |
| 500 | 43 | 2 |
| 550 | 44 | 5 |
| 600 | 48 | 10 |
| 650 | 44 | 10 |
| 700 | 46 | 17 |
| 750 | 48 | 25 |
| 800 | 47 | 37 |

**Second pool, from step 350:** in the last 50 steps it won every game against `own-yoshi2-ft` and `ctl-own-6e5` steps 50 and 150 (104 games). Their slots went to E58's Yoshi (step 400), our Fox (`own-fox-x4` step 100) and our Falco (`own-falco-x2` step 700), its first opponents that are not Yoshi.

Step 800 against E58 step 400, the live Yoshi: 21 of 48 (-0.21 stocks a game).

## Verdict

Works, and was still climbing at the end. No faster than Falco (E56): level with E57 step 400 between steps 700 and 750. The climb came from step 500, long after the pool change, so it does not show what that change did. It was not tried on stomped.dev.
