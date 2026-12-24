#!/bin/bash
# E55: fine-tune our all-character base (E39) on one character's human games, one character after another, with the
# settings of our Yoshi's fine-tune (E40). A finished character is skipped and an interrupted one resumes.
#   train/own/finetune-chars.sh FALCO MARTH FOX      -> data/train/runs/own-<character>-ft
R=/home/mateo/projects/ai/melee-llm; PY=$R/vendor/Faynt-Tournament/.venv/bin/python
cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
for c in "$@"; do
  n=own-${c,,}-ft
  $PY -m own.train "$n" --init "$R/data/train/runs/own-pre2-10m/ckpt/step-0099182" --character "$c" --boost 2 \
    --scale 0.1 --frames 1e9 --val-every 500 --val-sixth 6 --ckpt-every 2500 --compile --workers 3 \
    >> "/mnt/data/melee/runs/$n.log" 2>&1 || exit 1  # systemd starts the queue again
done
