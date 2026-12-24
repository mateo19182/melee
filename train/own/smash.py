"""How opponents deal with our Yoshi's down smash, from replays: how often it is used, hits, and starts on a shield.

    PYTHONPATH=. <Faynt venv>/python -m own.smash live "nescio-fox1" ["ligma fox" ...]   our stomped.dev games
    PYTHONPATH=. <Faynt venv>/python -m own.smash FOLDER...                              farm.run --out folders

A down smash hits if the opponent's percent rises while Yoshi is in it; its share of damage counts the same way.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from . import slp

YOSHI, DSMASH = 14, 64  # the post-frame event's character and action ids
SHIELD = [*range(178, 183), *range(341, 346)]  # 341-345: Yoshi's own


def count(path):
    """[games, minutes, down smashes, hits, started on a shield, damage by it, damage] for the Yoshi facing a
    non-Yoshi, or port 1's Yoshi in a ditto."""
    post = slp.events(path)[0x38]
    ports = [post[(post[:, 5] == p) & (post[:, 6] == 0)] for p in (0, 1)]
    n = min(map(len, ports))
    yoshi = [int(r[0, 7]) == YOSHI for r in ports]
    if not any(yoshi):
        return np.zeros(7)
    me = yoshi.index(True)
    action = [slp._get(r[:n], 8, ">u2").astype(int) for r in ports]
    percent = slp._get(ports[1 - me][:n], 0x16, ">f4").astype(float)
    gain = np.maximum(np.diff(percent, prepend=percent[0]), 0)
    smash = action[me] == DSMASH
    starts = np.flatnonzero(smash & ~np.roll(smash, 1))
    ends = [s + int(np.argmin(np.append(smash[s:], False))) for s in starts]
    hits = sum(gain[s:e + 1].max() >= 1 for s, e in zip(starts, ends))
    return np.array([1, n / 3600, len(starts), hits, np.isin(action[1 - me][starts], SHIELD).sum(),
                     sum(gain[s:e + 1].sum() for s, e in zip(starts, ends)), gain.sum()])


def main():
    args = sys.argv[1:]
    if args[0] == "live":
        rows = [json.loads(x) for x in open(slp.ROOT / "ours.jsonl")]
        sets = {b: [p for r in rows if r["opponent"]["name"] == b
                    and (p := slp.ROOT / "ours" / f"{r['matchId']}.slp").exists()] for b in args[1:]}
    else:
        sets = {Path(a).name: sorted(Path(a).glob("*.slp")) for a in args}
    for name, paths in sets.items():
        with ProcessPoolExecutor(6) as ex:
            games, minutes, used, hit, shield, by, damage = sum(ex.map(count, paths))
        print(f"{name}: {games:.0f} games, {used / minutes:.1f} down smashes a minute, {hit / used:.0%} hit, "
              f"{shield / used:.0%} started on a shield, {by / damage:.0%} of the damage")


if __name__ == "__main__":
    main()
