---
id: E57
title: Yoshi's second round against our Foxes
date: 2026-12-25
status: running
result:
verdict:
runs: own-rl-5-d2
prs:
follows: E54
---

## Question

E54's step 200 resists a new Fox better than E51's step 800 did, but the Fox still gets there: 42 of 48 at no delay after 150 steps. **Does a second round close the rest without reopening the first?**

## Setup

`farm.rl own-rl-5-d2`: start and reference E54 step 200, settings as E54 (`--critic 4x256 --critic-opponent`), 400 steps. Pool of 64 lanes: itself 13; the new Foxes `own-fox-x4` step 100 (2 frames) 16 and `own-fox-x3` step 150 (no delay) 10; the first round's `own-fox-x2` and `own-fox-x1` step 100, 3 each; Faynt's Arena Fox 2 and Falco 5; E51 step 800 2; Phillip's Falco 3, Marth 3, Sheik 2, Peach 1, Yoshi 1. Our own Falco ([E56](E56-own-falco.md)) is not strong enough yet.

## Judged by

- `farm.rl_eval` every 50 steps, 48 games against both new Foxes, `own-fox-x2`, E54 step 200, Faynt's Falco and Phillip's Marth.
- **Works:** 36 or more against `own-fox-x4`, 24 or more against `own-fox-x3`, 42 or more against `own-fox-x2`, Falco and Marth, and 30 or more in 48 against E54 step 200 twice in a row.
- A third new Fox: slower again than `own-fox-x4`.
- Live record against `nescio-fox1`, to compare with E51 step 800's 0-11 and E54 step 200's.

## Result

## Verdict
