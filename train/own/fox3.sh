#!/usr/bin/env bash
# E71: E68's Fox goes on at one frame of delay, as nescio's bots play, against opponents at one frame or none.
# `fox3.sh train` and `fox3.sh checks`, each as its own systemd unit.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; C=$R/data/train/runs
RUN=own-fox-d1; LOG=/mnt/data/melee/runs; ME=name=36,items=4,delay=1,own=1; START=own-fox-s2-s400
X5=faynt:own-fox-x5-s150/FOX; X3=faynt:own-fox-x3-s150/FOX; YOSHI=faynt:own-rl-8-d2-s400,$ME/YOSHI
FALCO=faynt:own-falco-s2-s400,$ME/FALCO; ALL=faynt:own-shared-3-s1075,$ME
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
case $1 in
train)
    exec "$PY" -m farm.rl $RUN --init "$W/weights/Faynt-$START" --ref "$W/weights/Faynt-$START" --character FOX \
        --delay 1 --name 36 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent \
        --frames 512 --seat-groups 16 --value-seats 112 --compile --steps 800 \
        --pool "self:64,$X5:40,$X3:32,$YOSHI:32,$FALCO:32,faynt:$START,$ME/FOX:16,$ALL/JIGGLYPUFF:12,$ALL/MARTH:12,$ALL/SHEIK:8,$ALL/PEACH:8" \
        >> $LOG/$RUN.log 2>&1 ;;
checks)
    for s in 200 400 600 800; do
        until [ -e "$C/$RUN/ckpt/step-$(printf %05d $s)" ]; do sleep 30; done
        "$PY" -m farm.rl_eval $RUN --once --upto $s --every 200 --games 48 --delay 1 \
            --opponents "faynt:$START,$ME/FOX,$YOSHI,$X5,$X3,$FALCO,$ALL/JIGGLYPUFF" >> $LOG/$RUN-checks.log 2>&1 || exit 1
    done ;;
*) echo "usage: $0 train | checks"; exit 2 ;;
esac
