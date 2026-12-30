#!/usr/bin/env bash
# E66: the shared model learns on, with the new Yoshi (E64) as its Yoshi's teacher and as an opponent.
# `joint.sh pilot`: 100 steps with each teacher weight, then matches. `joint.sh train ARM` takes an arm on to the end and
# `joint.sh checks ARM` follows it, each as its own systemd unit.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; C=$R/data/train/runs
LOG=/mnt/data/melee/runs; START=own-shared-2-s3800; TEACHER=own-rl-7-d2-s400
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
CAST=FOX,FALCO,MARTH,SHEIK,CPTFALCON,JIGGLYPUFF,PEACH,YOSHI
O=items=4,delay=2,own=1; ME=name=37,$O
declare -A WEIGHT=([none]=0 [light]=0.03 [strong]=0.1)
learn() { # ARM STEPS. Yoshi is drawn twice as often as each other character, and 3 seats of 7 play at the ladder's delay
    "$PY" -m farm.rl own-shared-3-$1 --init "$W/weights/Faynt-$START" --ref "$W/weights/Faynt-$START" \
        --characters $CAST,YOSHI --delays 2,0,2,1,2,3,4 --name 35 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent \
        --teach "$TEACHER/YOSHI" --teach-weight ${WEIGHT[$1]} --teach-fade 1200 \
        --frames 512 --seat-groups 16 --value-seats 112 --compile --steps $2 \
        --pool "self:176,faynt:@past1,$ME:24,faynt:@past2,$ME:24,faynt:$TEACHER,$ME/YOSHI:24,faynt:own-pre2-10m-fod,name=17+27+37+47,$O:8" \
        >> $LOG/own-shared-3-$1.log 2>&1
}
match() { # DONE-MARK A B: 48 games, once
    [ -e "$D/$1" ] || { "$PY" -m farm.run "$2" "$3" --games 48 --lanes 48 --seed 10000 --out $D/games && touch "$D/$1"; } || exit 1
}
against() { # MARK WEIGHTS OTHER-WEIGHTS: mirrors as all eight
    for c in ${CAST//,/ }; do match $1-$c "faynt:$2,$ME/$c" "faynt:$3,$ME/$c"; done
}
case $1 in
pilot)
    D=$LOG/own-shared-3-pilot; mkdir -p $D; exec >> $D.log 2>&1
    for arm in none light strong; do
        now=$C/own-shared-3-$arm/ckpt/step-00100
        [ -e "$now" ] || learn $arm 100 || exit 1
        match $arm-teacher "faynt:$now,$ME/YOSHI" "faynt:$TEACHER,$ME/YOSHI"
        against $arm-start "$now" $START
    done ;;
train) learn $2 2400 ;;
checks)
    D=$LOG/own-shared-3-$2-checks; mkdir -p $D; exec >> $D.log 2>&1
    before=$START
    for s in 400 800 1200 1600 2000 2400; do
        now=$C/own-shared-3-$2/ckpt/step-$(printf %05d $s)
        until [ -e "$now" ]; do sleep 60; done
        for c in ${CAST//,/ }; do match $s-teacher-$c "faynt:$now,$ME/$c" "faynt:$TEACHER,$ME/YOSHI"; done
        against $s-before "$now" $before
        before=$now
    done
    against 2400-start "$now" $START ;;
*) echo "usage: $0 pilot | train ARM | checks ARM"; exit 2 ;;
esac
