#!/usr/bin/env bash
# E65, E67: the ladder's next bots in Dolphin at 2 frames, 12 games against each opponent, on one thread as there. A finished bot leaves a mark.
cd "$(dirname "$(realpath "$0")")/.." || exit 1
LOG=/mnt/data/melee/runs; O=own=1,name=37,delay=2,items=4,threads=1
play() { # NAME PLAYER OPPONENTS [GAMES]
    [ -e "$LOG/real-$1-dolphin.done" ] || { DISPLAY=:99 uv run python -m meleebot.league play "$2" --opponents "$3" --games ${4:-12} --parallel 4 \
        > "$LOG/real-$1-dolphin.log" 2>&1 && touch "$LOG/real-$1-dolphin.done"; } || exit 1
}
play yoshi "faynt:own-rl-7-d2-s400,$O/YOSHI" phillip-fox-vs-yoshi,phillip-master-fox,phillip-marth-vs-yoshi,hal-amsa-yoshi,faynt-10m-fox
OUT=phillip-fox-v6.2,phillip-falco-v6.2,phillip-marth-v6.2,hal-master-fox
for c in FOX FALCO; do
    play ${c,,} "faynt:own-shared-2-s3800,$O/$c" $OUT
done
for c in FOX FALCO; do # E67, each once it is trained
    CKPT=$(realpath ../data/train/runs)/own-${c,,}-s1/ckpt/step-00400
    until [ -e "$CKPT" ]; do sleep 60; done
    ln -sfn "$CKPT" "../vendor/Faynt-Tournament/weights/Faynt-own-${c,,}-s1-s400"
    play ${c,,}-s1 "faynt:own-${c,,}-s1-s400,$O/$c" $OUT
done
# Later rounds win nearly every game here, so 3 games against each opponent only show that nothing is broken.
play fox-s2 "faynt:own-fox-s2-s400,$O/FOX" $OUT 3
play yoshi-8 "faynt:own-rl-8-d2-s400,$O/YOSHI" $OUT 3
CKPT=$(realpath ../data/train/runs)/own-falco-s2/ckpt/step-00400
until [ -e "$CKPT" ]; do sleep 60; done
ln -sfn "$CKPT" ../vendor/Faynt-Tournament/weights/Faynt-own-falco-s2-s400
play falco-s2 "faynt:own-falco-s2-s400,$O/FALCO" $OUT 3
O1=own=1,name=36,delay=1,items=4,threads=1 # E71 on: one frame of delay
play fox-d1 "faynt:own-fox-d1-s800,$O1/FOX" $OUT 3
play falco-d1 "faynt:own-falco-d1-s800,$O1/FALCO" $OUT 3
play yoshi-9 "faynt:own-rl-9-d1-s800,$O1/YOSHI" $OUT 3
play fox-2-d1 "faynt:own-fox-2-d1-s800,$O1/FOX" $OUT 3
