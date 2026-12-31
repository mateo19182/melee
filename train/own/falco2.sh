#!/usr/bin/env bash
# E70: E67's Falco goes on, mostly against the Foxes without delay that still beat it. Waits for E69's Yoshi.
# `falco2.sh train` and `falco2.sh checks`, each as its own systemd unit.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; C=$R/data/train/runs
RUN=own-falco-s2; LOG=/mnt/data/melee/runs; ME=name=37,items=4,delay=2,own=1; START=own-falco-s1-s400
X5=faynt:own-fox-x5-s150/FOX; X3=faynt:own-fox-x3-s150/FOX; YOSHI=faynt:own-rl-8-d2-s400,$ME/YOSHI
FOX=faynt:own-fox-s2-s400,$ME/FOX; ALL=faynt:own-shared-3-s1075,$ME
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
case $1 in
train) # no --balance: it moves lanes away from the opponents that beat us
    until [ -e "$C/own-rl-8-d2/ckpt/step-00400" ]; do sleep 30; done
    ln -sfn "$C/own-rl-8-d2/ckpt/step-00400" "$W/weights/Faynt-own-rl-8-d2-s400"
    exec "$PY" -m farm.rl $RUN --init "$W/weights/Faynt-$START" --ref "$W/weights/Faynt-$START" --character FALCO \
        --delay 2 --name 37 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent \
        --frames 512 --seat-groups 16 --value-seats 112 --compile --steps 400 \
        --pool "self:48,$X5:56,$X3:40,$FOX:32,$YOSHI:24,faynt:own-fox-x4-s100,delay=2,own=1/FOX:8,$ALL/JIGGLYPUFF:12,$ALL/MARTH:12,$ALL/SHEIK:8,$ALL/PEACH:8,$ALL/CPTFALCON:8" \
        >> $LOG/$RUN.log 2>&1 ;;
checks)
    for s in 100 200 300 400; do
        until [ -e "$C/$RUN/ckpt/step-$(printf %05d $s)" ]; do sleep 30; done
        "$PY" -m farm.rl_eval $RUN --once --upto $s --every 100 --games 48 --delay 2 \
            --opponents "faynt:$START,$ME/FALCO,$YOSHI,$X5,$X3,$FOX,$ALL/JIGGLYPUFF" >> $LOG/$RUN-checks.log 2>&1 || exit 1
    done ;;
*) echo "usage: $0 train | checks"; exit 2 ;;
esac
