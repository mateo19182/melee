#!/usr/bin/env bash
# E69: the ladder Yoshi (E64) goes on against the Foxes without delay and the new Fox and Falco. Waits for E68's Fox.
# `yoshi8.sh train` and `yoshi8.sh checks`, each as its own systemd unit.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; C=$R/data/train/runs
RUN=own-rl-8-d2; LOG=/mnt/data/melee/runs; ME=name=37,items=4,delay=2,own=1; START=own-rl-7-d2-s400
X5=faynt:own-fox-x5-s150/FOX; X3=faynt:own-fox-x3-s150/FOX; FOX=faynt:own-fox-s2-s400,$ME/FOX
FALCO=faynt:own-falco-s1-s400,$ME/FALCO; ALL=faynt:own-shared-3-s1075,$ME; OLD=faynt:own-rl-6-d2-s400,$ME/YOSHI
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
case $1 in
train)
    until [ -e "$C/own-fox-s2/ckpt/step-00400" ]; do sleep 30; done
    ln -sfn "$C/own-fox-s2/ckpt/step-00400" "$W/weights/Faynt-own-fox-s2-s400"
    exec "$PY" -m farm.rl $RUN --init "$W/weights/Faynt-$START" --ref "$W/weights/Faynt-$START" --character YOSHI \
        --delay 2 --name 37 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent \
        --frames 512 --seat-groups 16 --value-seats 112 --compile --steps 400 \
        --pool "self:48,$X5:40,$X3:24,$FOX:36,$FALCO:36,$ALL/PEACH:16,$ALL/JIGGLYPUFF:16,$ALL/MARTH:12,$ALL/SHEIK:8,$ALL/CPTFALCON:8,faynt:own-fox-x4-s100,delay=2,own=1/FOX:8,$OLD:4" \
        >> $LOG/$RUN.log 2>&1 ;;
checks)
    for s in 100 200 300 400; do
        until [ -e "$C/$RUN/ckpt/step-$(printf %05d $s)" ]; do sleep 30; done
        "$PY" -m farm.rl_eval $RUN --once --upto $s --every 100 --games 48 --delay 2 \
            --opponents "faynt:$START,$ME/YOSHI,$X5,$X3,$FOX,$FALCO,$ALL/JIGGLYPUFF,$ALL/PEACH" >> $LOG/$RUN-checks.log 2>&1 || exit 1
    done ;;
*) echo "usage: $0 train | checks"; exit 2 ;;
esac
