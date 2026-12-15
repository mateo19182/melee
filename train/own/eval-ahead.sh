#!/usr/bin/bash
# E50: own-rl-2 step 1,100 under delay three ways (told the delay, reading a simulated future, no delay at all).
# Appends one line per match to /mnt/data/melee/runs/own-ahead.log; finished matches are skipped.
cd "$(dirname "$0")/.." || exit 1
PY=/home/mateo/projects/ai/melee-llm/vendor/Faynt-Tournament/.venv/bin/python
LOG=/mnt/data/melee/runs/own-ahead.log
M=faynt:own-rl-2-s1100
FOX=phillip:fox_d18_vs_yoshi_v3/FOX YOSHI=phillip:yoshi_d18_ditto/YOSHI MASTER=phillip:master/FOX
FAYNT=faynt:yoshi-rl-2-d2,delay=2,own=1/YOSHI
match() {
    grep -qF "$1: " "$LOG" 2>/dev/null && grep -F "$1: " "$LOG" | grep -qF "against $2 " && return
    $PY -m farm.run "$1" "$2" --games 64 --lanes 32 2>&1 | grep -E " of 64 against|look-ahead of" | paste -sd' ' >> "$LOG"
}
for o in $FOX $YOSHI $MASTER $FAYNT; do
    match "$M,name=35,items=4,ahead=2/YOSHI" $o
    match "$M,name=37,items=4,delay=2,own=1/YOSHI" $o
    match "$M,name=35,items=4/YOSHI" $o
done
for n in 1 4 6 10; do
    for o in $FOX $YOSHI; do match "$M,name=35,items=4,ahead=$n/YOSHI" $o; done
done
echo done >> "$LOG"
