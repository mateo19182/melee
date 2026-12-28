#!/usr/bin/env bash
# E62: the pilot's first 200 steps (E61) again on the faster trainer, then with one change to the policy's updates.
# `recipes.sh all`, or `train RUN [farm.rl arguments]`, `exam RUN`, `match RUN RUN`.
R=/home/mateo/projects/ai/melee-llm; W=$R/vendor/Faynt-Tournament; PY=$W/.venv/bin/python; C=$R/data/train/runs
LOG=/mnt/data/melee/runs
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
cd "$(dirname "$(realpath "$0")")/.." || exit 1
CAST=FOX,FALCO,MARTH,YOSHI
O=items=4,delay=2,own=1
PHILLIP=phillip:fox_d21_v6.2/FOX,phillip:falco_d21_v6.2/FALCO,phillip:marth_d21_v6.2/MARTH,phillip:super-gm/SHEIK
cmd=$1; shift
case $cmd in
train) run=$1; shift
    "$PY" -m farm.rl "$run" --init "$W/weights/Faynt-own-pre2-10m" --ref "$W/weights/Faynt-own-pre2-10m" \
        --characters $CAST --delays 0,1,2,3,4 --name 35 --items 4 --lr 6e-5 --critic 4x256 --critic-opponent \
        --frames 512 --seat-groups 16 --value-seats 112 --compile --steps 200 \
        --pool "self:192,faynt:@past1,name=37,$O:24,faynt:@past2,name=37,$O:24,faynt:own-pre2-10m,name=17+27+37+47,$O:16" \
        "$@" >> $LOG/"$run".log 2>&1 ;;
exam) # step 0 is the pilot's: the same base, games and seeds
    [ -e "$C/$1/evals.jsonl" ] || grep '"step": 0,' "$C/own-shared-1/evals.jsonl" > "$C/$1/evals.jsonl"
    "$PY" -m farm.rl_eval "$1" --once --every 200 --games 24 --delay 2 --characters $CAST --opponents "$PHILLIP" \
        >> $LOG/"$1"-exam.log 2>&1 ;;
match) # each character's mirror, 48 games, at 2 frames
    for c in ${CAST//,/ }; do
        "$PY" -m farm.run "faynt:$C/$1/ckpt/step-00200,name=37,$O/$c" "faynt:$C/$2/ckpt/step-00200,name=37,$O/$c" \
            --games 48 --lanes 48 --seed 10000 --out $LOG/recipes-matches >> $LOG/recipes-matches.log 2>&1
    done ;;
all) # restarts where it stopped: finished parts leave a mark
    S=own/recipes.sh; D=$LOG/recipes-done; mkdir -p $D
    once() { [ -e "$D/$1" ] || { "${@:2}" && touch "$D/$1"; } || exit 1; }
    once a $S train rcp-adam
    once b $S train rcp-adam-mb4 --minibatches 4
    once c $S train rcp-muon --muon 0.0017
    once m0 $S match rcp-adam own-shared-1
    once m1 $S match rcp-adam-mb4 rcp-adam
    once m2 $S match rcp-muon rcp-adam
    for r in rcp-adam rcp-adam-mb4 rcp-muon; do once x-$r $S exam $r; done ;;
*) echo "usage: $0 all | train RUN [ARGS] | exam RUN | match RUN RUN"; exit 2 ;;
esac
