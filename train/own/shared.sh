#!/usr/bin/env bash
# E61: one model on four characters, by self-play from the all-character base; and its exam against bots it never meets
# in training. `shared.sh train`, `exam` or `tests`, each as its own systemd-run unit.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; RUN=own-shared-1
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
CAST=FOX,FALCO,MARTH,YOSHI
O=items=4,delay=2,own=1
PHILLIP=phillip:fox_d21_v6.2/FOX,phillip:falco_d21_v6.2/FALCO,phillip:marth_d21_v6.2/MARTH,phillip:super-gm/SHEIK
case $1 in
train) exec "$PY" -m farm.rl $RUN --init "$W/weights/Faynt-own-pre2-10m" --ref "$W/weights/Faynt-own-pre2-10m" \
    --characters $CAST --delays 0,1,2,3,4 --name 35 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent \
    --seat-groups 4 --steps 800 --pool "self:48,faynt:@past1,name=37,$O:6,faynt:@past2,name=37,$O:6,faynt:own-pre2-10m,name=17+27+37+47,$O:4" \
    >> /mnt/data/melee/runs/$RUN.log 2>&1 ;;
exam) shift  # extra arguments win: --opponents to play only some, --once to stop when done
    exec "$PY" -m farm.rl_eval $RUN --every 200 --games 24 --delay 2 --characters $CAST --opponents \
    "$PHILLIP,hal:MASTER/FOX,faynt:10M-Arena,delay=2/FOX" "$@" >> /mnt/data/melee/runs/$RUN-exam.log 2>&1 ;;
tests) # while E59 also trains: one test at a time, and only opponents that play on the CPU, or the GPU runs out of memory
    while sleep 60; do
        "$PY" -m farm.rl_eval own-marth-x1 --once --every 50 --games 48 --opponents \
            "faynt:ctl-own-s300,name=37,$O/YOSHI,faynt:own-rl-5-d2-s400,name=37,$O/YOSHI" >> /mnt/data/melee/runs/own-marth-x1-eval.log 2>&1
        own/shared.sh exam --once --opponents "$PHILLIP"
    done ;;
*) echo "usage: $0 train|exam|tests"; exit 2 ;;
esac
