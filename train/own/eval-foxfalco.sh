#!/usr/bin/bash
# E51: the live 2-frame bot (own-rl-3-d2 step 350) against every Fox and Falco we have, to pick the ones it still
# loses to for the pool. Appends one line per match to /mnt/data/melee/runs/own-foxfalco.log; finished ones are skipped.
cd "$(dirname "$0")/.." || exit 1
PY=/home/mateo/projects/ai/melee-llm/vendor/Faynt-Tournament/.venv/bin/python
LOG=/mnt/data/melee/runs/own-foxfalco.log
M=faynt:own-rl-3-d2-s350,name=37,items=4,delay=2,own=1/YOSHI
for o in phillip:fox_d21_v6.2/FOX phillip:falco_d21_v6.2/FALCO phillip:fox_d18_ditto_v4/FOX phillip:falco_d18_vs_yoshi/FALCO \
         phillip:fox_d18_vs_yoshi_v3/FOX phillip:super-gm/FOX phillip:super-gm/FALCO phillip:gm/FOX phillip:gm/FALCO \
         faynt:75M-Arena/FOX faynt:75M-Arena/FALCO faynt:75M-Expert/FOX faynt:75M-Expert/FALCO \
         faynt:10M-Arena/FOX faynt:10M-Arena/FALCO faynt:10M-Expert/FOX faynt:10M-Expert/FALCO; do
    grep -qF "against $o " "$LOG" 2>/dev/null && continue
    $PY -m farm.run "$M" "$o" --games 48 --lanes 24 2>&1 | grep -E " of 48 against" >> "$LOG"
done
echo done >> "$LOG"
