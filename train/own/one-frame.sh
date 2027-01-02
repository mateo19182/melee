#!/usr/bin/env bash
# E72 to E75: Falco, Yoshi, then Fox and Falco again go on at one frame of delay as E71's Fox did, each against the newest others.
# `one-frame.sh falco|yoshi|fox|falco2 train|checks`, each as its own systemd unit. Yoshi waits for Falco.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; C=$R/data/train/runs
LOG=/mnt/data/melee/runs; ME=name=36,items=4,delay=1,own=1
X5=faynt:own-fox-x5-s150/FOX; X3=faynt:own-fox-x3-s150/FOX; ALL=faynt:own-shared-3-s1075,$ME
RIVAL4=faynt:own-fox-d1-s400,$ME/FOX; RIVAL8=faynt:own-fox-d1-s800,$ME/FOX
case $1 in
falco) RUN=own-falco-d1; START=own-falco-s2-s400; CHAR=FALCO; OTHER=faynt:own-rl-8-d2-s400,$ME/YOSHI ;;
yoshi) RUN=own-rl-9-d1; START=own-rl-8-d2-s400; CHAR=YOSHI; OTHER=faynt:own-falco-d1-s800,$ME/FALCO ;;
fox) RUN=own-fox-2-d1; START=own-fox-d1-s800; CHAR=FOX; OTHER=faynt:own-falco-d1-s800,$ME/FALCO
    RIVAL4=faynt:own-rl-9-d1-s400,$ME/YOSHI; RIVAL8=faynt:own-rl-9-d1-s800,$ME/YOSHI ;;
falco2) RUN=own-falco-2-d1; START=own-falco-d1-s800; CHAR=FALCO; OTHER=faynt:own-rl-9-d1-s800,$ME/YOSHI
    RIVAL4=faynt:own-fox-2-d1-s400,$ME/FOX; RIVAL8=faynt:own-fox-2-d1-s800,$ME/FOX ;;
*) echo "usage: $0 falco|yoshi|fox|falco2 train|checks"; exit 2 ;;
esac
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
case $2 in
train)
    if [ "$1" = yoshi ]; then
        until [ -e "$C/own-falco-d1/ckpt/step-00800" ]; do sleep 30; done
        ln -sfn "$C/own-falco-d1/ckpt/step-00800" "$W/weights/Faynt-own-falco-d1-s800"
    fi
    exec "$PY" -m farm.rl $RUN --init "$W/weights/Faynt-$START" --ref "$W/weights/Faynt-$START" --character $CHAR \
        --delay 1 --name 36 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent \
        --frames 512 --seat-groups 16 --value-seats 112 --compile --steps 800 \
        --pool "self:64,$X5:32,$X3:32,$RIVAL4:24,$RIVAL8:24,$OTHER:32,faynt:$START,$ME/$CHAR:8,$ALL/JIGGLYPUFF:12,$ALL/MARTH:12,$ALL/SHEIK:8,$ALL/PEACH:8" \
        >> $LOG/$RUN.log 2>&1 ;;
checks)
    for s in 200 400 600 800; do
        until [ -e "$C/$RUN/ckpt/step-$(printf %05d $s)" ]; do sleep 30; done
        "$PY" -m farm.rl_eval $RUN --once --upto $s --every 200 --games 48 --delay 1 \
            --opponents "faynt:$START,$ME/$CHAR,$OTHER,$X5,$X3,$RIVAL4,$RIVAL8,$ALL/JIGGLYPUFF" >> $LOG/$RUN-checks.log 2>&1 || exit 1
    done ;;
*) echo "usage: $0 falco|yoshi|fox|falco2 train|checks"; exit 2 ;;
esac
