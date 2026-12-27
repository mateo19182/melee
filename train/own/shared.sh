#!/usr/bin/env bash
# E61: one model on four characters, by self-play from the all-character base; and its exam against bots it never meets
# in training. `shared.sh train` or `shared.sh exam`, each as its own systemd-run unit.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; RUN=own-shared-1
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$0")/.." || exit 1
CAST=FOX,FALCO,MARTH,YOSHI
O=items=4,delay=2,own=1
case $1 in
train) exec "$PY" -m farm.rl $RUN --init "$W/weights/Faynt-own-pre2-10m" --ref "$W/weights/Faynt-own-pre2-10m" \
    --characters $CAST --delays 0,1,2,3,4 --name 35 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent \
    --seat-groups 4 --steps 800 --pool "self:48,faynt:@past1,name=37,$O:6,faynt:@past2,name=37,$O:6,faynt:own-pre2-10m,name=17+27+37+47,$O:4" \
    >> /mnt/data/melee/runs/$RUN.log 2>&1 ;;
exam) until [ -f "$R/data/train/runs/$RUN/run.json" ]; do sleep 10; done
    exec "$PY" -m farm.rl_eval $RUN --every 200 --games 24 --delay 2 --characters $CAST --opponents \
    "phillip:fox_d21_v6.2/FOX,phillip:falco_d21_v6.2/FALCO,phillip:marth_d21_v6.2/MARTH,phillip:super-gm/SHEIK,hal:MASTER/FOX,faynt:10M-Arena,delay=2/FOX" \
    >> /mnt/data/melee/runs/$RUN-exam.log 2>&1 ;;
*) echo "usage: $0 train|exam"; exit 2 ;;
esac
