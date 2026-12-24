#!/bin/bash
# E54: which value network predicts our Yoshi's returns best? Three of them, 20 value-only steps each on the same games
# (same policy and seeds; nothing is learned by the policy). Prints each one's mean value loss over the last 5 steps.
R=/home/mateo/projects/ai/melee-llm; PY=$R/vendor/Faynt-Tournament/.venv/bin/python
I=$(readlink -f $R/data/train/runs/own-rl-3-d2/ckpt/step-00800)
POOL="self:16,faynt:own-fox-x1-s100/FOX:28,faynt:10M-Arena/FOX:4,faynt:10M-Arena/FALCO:4,phillip:marth_d18_vs_yoshi_v3/MARTH:4,phillip:falco_d18_vs_yoshi/FALCO:4,phillip:sheik_d18_vs_yoshi/SHEIK:4"
cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH=. MELEE_WEB_DATA=$R/data
t() {
  n=critic-$1; shift
  $PY -m farm.rl $n --init "$I" --ref "$I" --name 37 --items 4 --delay 2 --lr 6e-5 --publish 0 --steps 20 \
    --replay-minutes 9999 --pool "$POOL" "$@" > /mnt/data/melee/runs/$n.log 2>&1
  jq -s -c "[\"$n\", (.[-5:] | map(.value_loss) | add / 5), (.[-5:] | map(.advantage_abs) | add / 5), .[-1].update_s]" \
    "$R/data/train/runs/$n/rl.jsonl"
}
t 2x128 --critic 2x128 & t 4x256 --critic 4x256 & t 4x256-opponent --critic 4x256 --critic-opponent & wait
