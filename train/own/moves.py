"""How farm games are won: each player's moves (uses a minute, share that hit), damage and KOs by move, the percent it
loses stocks at, and the first player's record by stage.

    PYTHONPATH=. <Faynt venv>/python -m own.moves FOLDER...      folders of `farm.run --out FOLDER --slp`

Farm replays do not record which move landed, so a hit is credited to the action the hitter is in. That is wrong for
projectiles and for moves that end before their damage.
"""
import collections
import json
import sys
from pathlib import Path

from . import slp

MOVES = {(44, 49): "jab", (50, 50): "dash attack", (51, 55): "forward tilt", (56, 56): "up tilt", (57, 57): "down tilt",
         (58, 62): "forward smash", (63, 63): "up smash", (64, 64): "down smash", (65, 65): "neutral air",
         (66, 66): "forward air", (67, 67): "back air", (68, 68): "up air", (69, 69): "down air", (212, 218): "grab",
         (219, 222): "throw"}
FOX = {(341, 346): "laser", (347, 352): "side special", (353, 359): "up special", (360, 369): "shine"}


def move(action, fox):
    table = {**MOVES, **FOX} if fox else MOVES
    return next((n for (lo, hi), n in table.items() if lo <= action <= hi), "other")


def tally(f, fox):
    """What p0 does to p1 in one game's frames."""
    (used, hit, damage, kos), at = (collections.Counter() for _ in range(4)), []
    act, percent, victim = f["p0"]["action"], f["p1"]["percent"].astype(int), f["p1"]["action"]
    last, when, landed = "none", -10**9, False
    for i in range(1, len(f)):
        now = move(act[i], fox)
        if act[i] != act[i - 1]:
            used[now] += 1
            landed = False
        if percent[i] > percent[i - 1]:
            last, when = now, i
            damage[now] += percent[i] - percent[i - 1]
            hit[now] += not landed
            landed = True
        if victim[i] <= 10 < victim[i - 1]:
            kos[last if i - when < 600 else "no hit in 10 s"] += 1
            at.append(percent[max(0, i - 2)])
    return used, hit, damage, kos, at


def main():
    for folder in map(Path, sys.argv[1:]):
        rows = [json.loads(x) for x in open(folder / "results.jsonl")]
        rows = {r["seed"] - min(x["seed"] for x in rows): r for r in rows}  # games are numbered from farm.run's --seed
        sides = [[collections.Counter() for _ in range(4)] + [[]] for _ in range(2)]
        record, minutes, names = collections.defaultdict(lambda: [0, 0]), 0, None
        for path in folder.glob("game*.slp"):
            r = rows[int(path.stem[4:])]
            names = r["a_char"], r["b_char"]
            record[r["stage"]][int(r["score"] < 1)] += 1
            minutes += r["frames"] / 3600
            for k, port in enumerate((r["a_port"] - 1, 2 - r["a_port"])):
                for total, one in zip(sides[k], tally(slp.side(path, port)[0], names[k] == "FOX")):
                    total += one
        for k, (used, hit, damage, kos, at) in enumerate(sides):
            total = sum(damage.values())
            print(f"{folder.name}, player {k + 1} ({names[k]}): {total / minutes:.0f}% a minute; {len(at)} KOs, median at "
                  f"{sorted(at)[len(at) // 2] if at else 0}%; KOs by", ", ".join(f"{m} {v}" for m, v in kos.most_common(7)))
            for m, v in damage.most_common(9):
                print(f"    {m}: {v / total:.0%} of the damage, {used[m] / minutes:.1f} a minute, {hit[m] / used[m]:.0%} hit")
        print("  player 1 by stage:", ", ".join(f"{s} {a}-{b}" for s, (a, b) in record.items()))


if __name__ == "__main__":
    main()
