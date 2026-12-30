#!/usr/bin/env bash
# E64: the ladder Yoshi (E58) goes on against the eight characters of E63's shared model.
# `yoshi7.sh train` and `yoshi7.sh checks`, each as its own systemd unit.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; C=$R/data/train/runs
RUN=own-rl-7-d2; LOG=/mnt/data/melee/runs; ME=name=37,items=4,delay=2,own=1
START=own-rl-6-d2-s400; NEW=faynt:own-shared-2-s3800,$ME
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
case $1 in
train) exec "$PY" -m farm.rl $RUN --init "$W/weights/Faynt-$START" --ref "$W/weights/Faynt-$START" --character YOSHI \
    --delay 2 --name 37 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent --balance \
    --frames 512 --seat-groups 16 --value-seats 112 --compile --steps 400 \
    --pool "self:64,$NEW/JIGGLYPUFF:40,$NEW/FOX:32,$NEW/FALCO:32,$NEW/PEACH:28,$NEW/SHEIK:16,$NEW/CPTFALCON:16,$NEW/MARTH:12,faynt:$START,$ME/YOSHI:16" \
    >> $LOG/$RUN.log 2>&1 ;;
checks)
    exec >> $LOG/$RUN-checks.log 2>&1
    THEM=faynt:$START,$ME/YOSHI
    for c in FOX FALCO MARTH SHEIK CPTFALCON JIGGLYPUFF PEACH YOSHI; do THEM=$THEM,$NEW/$c; done
    THEM=$THEM,faynt:own-fox-x4-s100,delay=2,own=1/FOX,phillip:marth_d18_vs_yoshi_v3/MARTH
    for s in 100 200 300 400; do
        until [ -e "$C/$RUN/ckpt/step-$(printf %05d $s)" ]; do sleep 30; done
        "$PY" -m farm.rl_eval $RUN --once --upto $s --every 100 --games 48 --delay 2 --opponents "$THEM" || exit 1
    done ;;
*) echo "usage: $0 train | checks"; exit 2 ;;
esac
