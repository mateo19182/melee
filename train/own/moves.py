"""How the first player of farm games wins: its damage and KOs by move, and its record by stage.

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


def main():
    for folder in map(Path, sys.argv[1:]):
        rows = {r["seed"]: r for r in map(json.loads, open(folder / "results.jsonl"))}
        damage, kos, record = collections.Counter(), collections.Counter(), collections.defaultdict(lambda: [0, 0])
        for path in folder.glob("game*.slp"):
            r = rows[int(path.stem[4:])]
            f, _ = slp.side(path, r["a_port"] - 1)
            record[r["stage"]][int(r["score"] < 1)] += 1
            percent, action, last = f["p1"]["percent"].astype(int), f["p1"]["action"], "none"
            for i in range(1, len(f)):
                if percent[i] > percent[i - 1]:
                    last = move(f["p0"]["action"][i], r["a_char"] == "FOX")
                    damage[last] += percent[i] - percent[i - 1]
                if action[i] <= 10 < action[i - 1]:
                    kos[last] += 1
        total = sum(damage.values())
        print(f"{folder.name}: damage", ", ".join(f"{k} {v / total:.0%}" for k, v in damage.most_common(6)),
              "| KOs", ", ".join(f"{k} {v}" for k, v in kos.most_common(5)),
              "|", ", ".join(f"{k} {a}-{b}" for k, (a, b) in record.items()))


if __name__ == "__main__":
    main()
