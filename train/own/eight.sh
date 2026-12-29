#!/usr/bin/env bash
# E63: one model on eight characters, by self-play. `eight.sh train` and `eight.sh checks`, each as its own systemd unit.
# The run began as own-shared-2 (`start`, Muon) to step 1,200. `branches`: 200 steps from there with a lower Muon rate and
# 200 with Adam alone, then matches. Adam won, and `train` takes its branch on.
# Yoshi is listed twice for training, so it is drawn twice as often as each other character.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; C=$R/data/train/runs
RUN=own-shared-2-adam; LOG=/mnt/data/melee/runs; BASE=own-pre2-10m-fod
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
CAST=FOX,FALCO,MARTH,SHEIK,CPTFALCON,JIGGLYPUFF,PEACH,YOSHI
O=items=4,delay=2,own=1; ME=name=37,$O
PHILLIP=phillip:fox_d21_v6.2/FOX,phillip:falco_d21_v6.2/FALCO,phillip:marth_d21_v6.2/MARTH,phillip:super-gm/SHEIK
# Training is paused during these matches: both are fast enough to fill the GPU.
train() { systemctl --user kill -s "$1" $RUN 2>/dev/null || true; }
match() { # DONE-MARK A B: 48 games, once
    [ -e "$D/$1" ] || { train STOP; "$PY" -m farm.run "$2" "$3" --games 48 --lanes 48 --seed 10000 --out $LOG/$RUN-mirrors && touch "$D/$1"; } || exit 1
    train CONT
}
learn() { # RUN STEPS [farm.rl arguments]
    "$PY" -m farm.rl $1 --init "$W/weights/Faynt-$BASE" --ref "$W/weights/Faynt-$BASE" \
    --characters $CAST,YOSHI --delays 0,1,2,3,4 --name 35 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent \
    --frames 512 --seat-groups 16 --value-seats 112 --compile --steps $2 \
    --pool "self:192,faynt:@past1,name=37,$O:24,faynt:@past2,name=37,$O:24,faynt:$BASE,name=17+27+37+47,$O:16" \
        "${@:3}" >> $LOG/$1.log 2>&1
}
case $1 in
start) learn own-shared-2 3800 --muon 0.0017 ;;
train) learn $RUN 3800 ;;
branches)
    RUN=own-shared-2
    D=$LOG/$RUN-branches; mkdir -p "$D"; exec >> $D.log 2>&1
    for b in "muon --muon 0.0007" "adam"; do
        set -- $b; new=$C/$RUN-$1
        [ -e "$new" ] || { rm -rf "$new.part"; cp -r $C/$RUN "$new.part"; rm "$new.part/run.json" "$new.part/evals.jsonl"
            rm -rf "$new.part/replays"; mv "$new.part" "$new"; }
        [ -e "$new/ckpt/step-01400" ] || learn $RUN-$1 1400 "${@:2}" || exit 1
    done
    M=$C/$RUN-muon/ckpt/step-01400; A=$C/$RUN-adam/ckpt/step-01400; Z=$C/$RUN/ckpt/step-01200
    for c in ${CAST//,/ }; do
        match muon-adam-$c "faynt:$M,$ME/$c" "faynt:$A,$ME/$c"
        match muon-start-$c "faynt:$M,$ME/$c" "faynt:$Z,$ME/$c"
        match adam-start-$c "faynt:$A,$ME/$c" "faynt:$Z,$ME/$c"
    done ;;
checks) # every 400 steps and at the end: the finished specialists, the checkpoint before, then Phillip
    D=$LOG/$RUN-checks; mkdir -p "$D"; exec >> $LOG/$RUN-checks.log 2>&1
    trap "train CONT" EXIT; trap "exit 1" TERM INT; train CONT
    before=$C/$RUN/ckpt/step-01200
    for s in 1400 1600 2000 2400 2800 3200 3600 3800; do
        now=$C/$RUN/ckpt/step-$(printf %05d $s)
        until [ -e "$now" ]; do sleep 60; done
        match $s-fox "faynt:$now,$ME/FOX" "faynt:own-fox-x4-s100,delay=2,own=1/FOX"
        match $s-falco "faynt:$now,$ME/FALCO" "faynt:own-falco-x2-s700,$ME/FALCO"
        match $s-marth "faynt:$now,$ME/MARTH" "faynt:$C/own-marth-x1/ckpt/step-00650,$ME/MARTH"
        match $s-yoshi "faynt:$now,$ME/YOSHI" "faynt:own-rl-6-d2-s400,$ME/YOSHI"
        for c in ${CAST//,/ }; do match $s-before-$c "faynt:$now,$ME/$c" "faynt:$before,$ME/$c"; done
        "$PY" -m farm.rl_eval $RUN --once --no-start --upto $s --every $s --games 24 --delay 2 --characters $CAST --opponents "$PHILLIP" || exit 1
        before=$now
    done ;;
*) echo "usage: $0 start | train | checks | branches"; exit 2 ;;
esac
