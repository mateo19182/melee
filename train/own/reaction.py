"""How many frames after being hit each stomped.dev bot first changes its stick: its reaction delay, from replays.

    PYTHONPATH=. <Faynt venv>/python -m own.reaction nescio-fox1 m19182-yoshi [--since 2026-12-25] [--games 60]

Reads the games `own.stomped_replays` has saved. Prints the share of hits with a new main stick position at each frame
from the hit; the first jump above the level before the hit is the reaction. A bot that answers with the pad for frame
F + lead jumps at +lead: our Yoshi, at lead 3 (2 frames of delay), at +3.
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import slp

FRAMES = np.arange(-4, 9)


def changes(job):
    f = slp.side(*job)[0]
    stick, percent = f["pad"]["stick"][:, :2].astype(int), f["p0"]["percent"].astype(int)
    moved = np.r_[False, np.abs(np.diff(stick, axis=0)).max(1) > 20]
    hits, rows, last = np.flatnonzero(np.diff(percent) >= 3) + 1, [], -99
    for t in hits:
        if t - last > 40 and 10 < t < len(f) - 10:  # not inside a combo
            rows.append(moved[t + FRAMES])
        last = t
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bots", nargs="+")
    ap.add_argument("--since", default="")
    ap.add_argument("--games", type=int, default=60, help="newest games per bot")
    a = ap.parse_args()
    games = sorted((json.loads(x) for x in open(slp.ROOT / "matches.jsonl")), key=lambda m: m["startedAt"], reverse=True)
    print(f"{'frames after the hit':28}", *(f"{k:+4d}" for k in FRAMES))
    with ProcessPoolExecutor(8) as ex:
        for bot in a.bots:
            jobs = [(p, s["port"]) for m in games if m["startedAt"] >= a.since for s in m["players"]
                    if s["botName"] == bot and (p := slp.ROOT / f"{m['id']}.slp").exists()][:a.games]
            rows = [r for rs in ex.map(changes, jobs) for r in rs]
            if rows:
                print(f"{bot:16} {len(rows):5} hits ", *(f"{x:4.0%}" for x in np.mean(rows, 0)))


if __name__ == "__main__":
    main()
