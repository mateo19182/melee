#!/bin/bash
# Dolphin league for the 2-frame run (docs/experiments/E51-own-rl-3-d2.md): step 800 and step 350, both served on
# stomped, 16 games against each opponent. One log per checkpoint, /mnt/data/melee/runs/own-rl-3-d2-sNNN-dolphin.log.
#   train/own/rl3-dolphin.sh
cd /home/mateo/projects/ai/melee-llm/train || exit 1
for s in 800 350; do
  DISPLAY=:99 uv run python -m meleebot.league play "faynt:own-rl-3-d2-s$s,own=1,name=37,delay=2,items=4/YOSHI" \
    --opponents cpu9-fox,hal-amsa-yoshi,phillip-master-fox,phillip-fox-vs-yoshi,phillip-yoshi-ditto,faynt-10m-fox \
    --games 16 --parallel 4 > "/mnt/data/melee/runs/own-rl-3-d2-s$s-dolphin.log" 2>&1
done
