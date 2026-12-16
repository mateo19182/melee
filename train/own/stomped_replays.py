"""Download stomped.dev replays of the named bots (public: stomped's rules allow studying and imitating any bot).

    python -m own.stomped_replays "ligma fox" dragon [--out /mnt/data/melee/stomped-replays] [--max 2000]

Writes OUT/<match id>.slp and appends each match record to OUT/matches.jsonl. Finished downloads are skipped, so it
can be rerun to pick up new games. stomped allows 30 replay downloads a minute and lists its newest 10,000 matches.
"""
import argparse, json, time, urllib.error, urllib.request
from pathlib import Path

API = "https://api.stomped.dev"


def get(path, raw=False):
    while True:
        try:
            with urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "replay-fetch"}), timeout=60) as r:
                return r.read() if raw else json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(int(e.headers.get("Retry-After", 5)) + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bots", nargs="+", help="bot names as on the leaderboard")
    ap.add_argument("--out", default="/mnt/data/melee/stomped-replays")
    ap.add_argument("--max", type=int, default=2000, help="replays per bot")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ids = {r["name"]: r["botId"] for r in get("/leaderboard")["rows"]}
    log = out / "matches.jsonl"
    known = {json.loads(l)["id"] for l in log.open()} if log.exists() else set()
    for name in a.bots:
        got, before = 0, ""
        while got < a.max:
            page = get(f"/matches?botId={ids[name]}&limit=200" + (f"&before={before}" if before else ""))["matches"]
            if not page:
                break
            before = page[-1]["id"]
            for m in page:
                if m["status"] != "completed" or not m.get("replayBytes") or got >= a.max:
                    continue
                f = out / f"{m['id']}.slp"
                if not f.exists():
                    f.with_suffix(".part").write_bytes(get(f"/matches/{m['id']}.slp", raw=True))
                    f.with_suffix(".part").rename(f)
                    time.sleep(2.1)
                if m["id"] not in known:
                    known.add(m["id"])
                    with log.open("a") as h:
                        h.write(json.dumps(m) + "\n")
                got += 1
            time.sleep(0.6)
        print(f"{name}: {got} replays", flush=True)


if __name__ == "__main__":
    main()
