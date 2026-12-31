#!/usr/bin/env bash
# E67: Fox, then Falco, each trained on alone from the shared model (E66 step 1,075) for the ladder.
# `spacies.sh train` and `spacies.sh checks`, each as its own systemd unit.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; C=$R/data/train/runs
LOG=/mnt/data/melee/runs; ME=name=37,items=4,delay=2,own=1; STEPS=400
START=own-shared-3-s1075; ALL=faynt:$START,$ME; YOSHI=faynt:own-rl-7-d2-s400,$ME/YOSHI
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
done_step() { [ -e "$C/$1/ckpt/step-$(printf %05d $STEPS)" ]; }
learn() { # RUN CHARACTER POOL. The Foxes that never saw a delay (x3, x5) stand in for ligma fox's faster game
    done_step $1 || "$PY" -m farm.rl $1 --init "$W/weights/Faynt-$START" --ref "$W/weights/Faynt-$START" --character $2 \
        --delay 2 --name 37 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent --balance \
        --frames 512 --seat-groups 16 --value-seats 112 --compile --steps $STEPS --pool "$3" >> $LOG/$1.log 2>&1 || exit 1
}
case $1 in
train)
    REST="faynt:own-fox-x3-s150/FOX:20,faynt:own-fox-x4-s100,delay=2,own=1/FOX:16,$ALL/JIGGLYPUFF:16,$ALL/PEACH:12,$ALL/MARTH:12,$ALL/SHEIK:8,$ALL/CPTFALCON:8"
    learn own-fox-s1 FOX "self:64,faynt:own-fox-x5-s150/FOX:28,$YOSHI:40,$ALL/FALCO:32,$REST"
    ln -sfn "$C/own-fox-s1/ckpt/step-$(printf %05d $STEPS)" "$W/weights/Faynt-own-fox-s1-s$STEPS"  # pools take weight names
    learn own-falco-s1 FALCO "self:64,faynt:own-fox-x5-s150/FOX:20,$YOSHI:32,faynt:own-fox-s1-s$STEPS,$ME/FOX:48,$REST" ;;
checks)
    for run in own-fox-s1 own-falco-s1; do
        c=FOX; [ $run = own-falco-s1 ] && c=FALCO
        THEM=$ALL/$c,$YOSHI,faynt:own-fox-x5-s150/FOX,faynt:own-fox-x3-s150/FOX,$ALL/JIGGLYPUFF,phillip:fox_d21_v6.2/FOX
        for s in 100 200 300 400; do
            until [ -e "$C/$run/ckpt/step-$(printf %05d $s)" ]; do sleep 30; done
            "$PY" -m farm.rl_eval $run --once --upto $s --every 100 --games 48 --delay 2 --opponents "$THEM" >> $LOG/$run-checks.log 2>&1 || exit 1
        done
    done ;;
*) echo "usage: $0 train | checks"; exit 2 ;;
esac
