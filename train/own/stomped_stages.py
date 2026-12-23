"""Why our stomped bot loses to one opponent on some stages: record, damage and stocks per stage, from its replays.

    uv run python -m own.stomped_stages "ligma fox" [--since 2026-12-16T08:50:41]

Reads our match log (ours.jsonl) and the match replays (ours/<id>.slp) under /mnt/data/melee/stomped-replays; missing
replays are downloaded, at most 30 a minute as stomped asks. An opening is a hit at least 45 frames after the last one.
"""
import argparse
import collections
import json
import struct
import time
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/mnt/data/melee/stomped-replays")
STAGES = {31: "Battlefield", 8: "Yoshi's Story", 2: "Fountain", 28: "Dream Land", 3: "Stadium", 32: "Final D"}
MOVES = {2: "jab", 6: "dash attack", 7: "ftilt", 8: "utilt", 9: "dtilt", 10: "fsmash", 11: "usmash", 12: "dsmash",
         13: "nair", 14: "fair", 15: "bair", 16: "uair", 17: "dair", 18: "laser", 21: "shine", 55: "uthrow"}


def frames(path):
    """Per frame, {port: (action, y, percent, last move landed, stocks, airborne)}. peppi rejects stomped's metadata."""
    b = path.read_bytes()
    b = b[15:15 + struct.unpack(">I", b[11:15])[0]]
    size = {b[i]: struct.unpack(">H", b[i + 1:i + 3])[0] for i in range(2, 1 + b[1], 3)}
    out, at = {}, 1 + b[1]
    while at < len(b):
        code = b[at]
        if code == 0x38 and not b[at + 6]:
            e = b[at:at + size[code] + 1]
            frame, = struct.unpack(">i", e[1:5])
            out.setdefault(frame, {})[e[5]] = (struct.unpack(">H", e[8:10])[0], *struct.unpack(">f", e[14:18]),
                                               *struct.unpack(">f", e[22:26]), e[30], e[33], e[47])
        at += size[code] + 1
    return [out[k] for k in sorted(out) if len(out[k]) == 2]


def read(row):
    f, me = frames(ROOT / "ours" / f"{row['matchId']}.slp"), row["port"]
    out = {"stage": row["stage"], "won": row["winner"] == me, "minutes": len(f) / 3600}
    for who, hitter, name in ((me, 1 - me, "us"), (1 - me, me, "them")):  # what happened to us, then to them
        damage, deaths, openings, last = collections.Counter(), [], 0, -999
        for i, (p, q) in enumerate(zip(f, f[1:], strict=False)):
            (_, _, before, _, stocks, _), (action, _, now, _, left, _) = p[who], q[who]
            if left < stocks:
                deaths.append((before, MOVES.get(p[hitter][3], "other"),
                               "bottom" if action == 0 else "side" if action < 3 else "top"))
            elif now - before >= 1:
                damage[MOVES.get(q[hitter][3], "other")] += now - before
                openings += i - last > 45
                last = i
        out[name] = {"damage": damage, "deaths": deaths, "openings": openings}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("opponent")
    ap.add_argument("--since", default="2026-12-16T08:50:41", help="UTC")
    a = ap.parse_args()
    since = datetime.fromisoformat(a.since).replace(tzinfo=timezone.utc).timestamp()
    rows = [r for r in map(json.loads, open(ROOT / "ours.jsonl")) if r["time"] >= since]
    print("everyone else:", ", ".join(
        f"{name} {sum(w)}-{len(w) - sum(w)}" for s, name in STAGES.items()
        for w in [[r["winner"] == r["port"] for r in rows if r["stage"] == s and r["opponent"]["name"] != a.opponent]]))
    rows = [r for r in rows if r["opponent"]["name"] == a.opponent]
    (ROOT / "ours").mkdir(exist_ok=True)
    for r in rows:
        path = ROOT / "ours" / f"{r['matchId']}.slp"
        if not path.exists():
            url = f"https://api.stomped.dev/matches/{r['matchId']}.slp"
            path.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"})).read())
            time.sleep(2.1)
    with ProcessPoolExecutor(6) as ex:
        games = list(ex.map(read, rows))
    print(f"\n{a.opponent}: | stage | record | damage/min dealt, taken | openings/game us, them | "
          "taken/min by move | how we die |")
    for s, name in STAGES.items():
        g = [x for x in games if x["stage"] == s]
        if not g:
            continue
        m, n, won = sum(x["minutes"] for x in g), len(g), sum(x["won"] for x in g)
        dealt, taken = (sum(sum(x[k]["damage"].values()) for x in g) / m for k in ("them", "us"))
        moves = sum((x["us"]["damage"] for x in g), collections.Counter()).most_common(4)
        deaths = [d for x in g for d in x["us"]["deaths"]]
        how = collections.Counter(d[1:] for d in deaths).most_common(3)
        print(f"| {name} | {won}-{n - won} | {dealt:.0f}, {taken:.0f} "
              f"| {sum(x['them']['openings'] for x in g) / n:.0f}, {sum(x['us']['openings'] for x in g) / n:.0f} "
              f"| {', '.join(f'{k} {v / m:.0f}' for k, v in moves)} "
              f"| {', '.join(f'{k[0]} off the {k[1]} {v / len(deaths):.0%}' for k, v in how)} |")


if __name__ == "__main__":
    main()
