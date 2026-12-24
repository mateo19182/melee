#!/bin/bash
# E53: the copies of ligma fox (name code 50) and nescio-fox1 (51), at the checkpoint of RUN with the lowest held-out
# loss, against our live Yoshi (E51 step 800) at 2 frames: 96 farm games each, then how its down smash does.
#   train/own/eval-copy.sh [RUN]
R=/home/mateo/projects/ai/melee-llm; N=${1:-own-fox-copy}; K=$R/data/train/runs/$N; O=/mnt/data/melee/runs/$N-games
PY=$R/vendor/Faynt-Tournament/.venv/bin/python
cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
S=$(jq -r 'select(.val) | [.val["2"][0], .step] | @tsv' "$K/train.jsonl" | sort -n | head -1 | cut -f2)
C=$K/ckpt/step-$(printf %07d "$S")
echo "step $S"
for c in 50 51; do
  $PY -m farm.run "faynt:$C,name=$c,items=4,delay=2,own=1/FOX" \
    "faynt:own-rl-3-d2-s800,name=37,items=4,delay=2,own=1/YOSHI" --games 96 --lanes 48 --out "$O/$c" --slp 2>&1 | tail -1 &
done
wait
$PY -m own.smash "$O/50" "$O/51"
