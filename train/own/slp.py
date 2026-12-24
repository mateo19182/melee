"""Games of one bot from its stomped.dev replays, as the training records of `own.hal.game`.

A side of a .slp becomes the FRAME array our models train on: the state as libmelee reads it (what the bot plays from),
the sticks as the game processed them, and the physical buttons and triggers, as in HAL's dataset.
"""
import json
import struct
import zlib
from pathlib import Path

import numpy as np

from . import hal

ROOT = Path("/mnt/data/melee/stomped-replays")  # own.stomped_replays writes it
STAGE = {3: 18, 8: 6, 2: 8, 31: 24, 32: 25, 28: 26}  # Slippi stage id -> libmelee's
BUTTONS = (0x100, 0x200, 0x400, 0x800, 0x10, 0x40, 0x20, 0x8)  # A B X Y Z L R D_UP
FIRST, LAST = hal.FIRST_FRAME, 0x3C


def events(path):
    """{event code: its events, one row of bytes each} of a .slp. peppi rejects stomped's metadata."""
    raw = Path(path).read_bytes()
    b = raw[15:15 + struct.unpack(">I", raw[11:15])[0]]
    size = {b[i]: struct.unpack(">H", b[i + 1:i + 3])[0] + 1 for i in range(2, 1 + b[1], 3)}
    at, starts = 1 + b[1], {}
    while at < len(b):
        starts.setdefault(b[at], []).append(at)
        at += size[b[at]]
    a = np.frombuffer(b, np.uint8)
    return {c: a[np.array(s)[:, None] + np.arange(size[c])] for c, s in starts.items() if c in (0x36, 0x37, 0x38, 0x3B)}


def _get(rows, offset, dtype):
    width = np.dtype(dtype).itemsize
    return np.ascontiguousarray(rows[:, offset:offset + width]).view(dtype)[:, 0]


def side(path, port):
    """(frames as FRAME, labels) of the player on `port` (0 or 1)."""
    e = events(path)
    post, pre = e[0x38], e[0x37]
    n = int(_get(post, 1, ">i4").max()) - FIRST + 1
    f = np.zeros(n, hal.FRAME)
    character, last = {}, {}
    for p in (0, 1):
        for follower in (0, 1):
            r = post[(post[:, 5] == p) & (post[:, 6] == follower)]
            out = f[("p" if not follower else "n") + ("0" if p == port else "1")]
            at = _get(r, 1, ">i4") - FIRST
            for k, v in dict(percent=_get(r, 0x16, ">f4").astype(np.uint16), x=_get(r, 0xA, ">f4"),
                             y=_get(r, 0xE, ">f4"), action=_get(r, 8, ">u2"), shield=_get(r, 0x1A, ">f4"),
                             jumps=r[:, 0x32], facing=_get(r, 0x12, ">f4") > 0, invulnerable=r[:, 0x34] != 0,
                             on_ground=r[:, 0x2F] == 0, exists=True).items():
                out[k][at] = v
            if not follower:
                character[p] = int(r[-1, 7])
                last[p] = (int(r[-1, 0x21]), -float(_get(r, 0x16, ">f4")[-1]))
    r = pre[(pre[:, 5] == port) & (pre[:, 6] == 0)]
    at = _get(r, 1, ">i4") - FIRST
    for i, offset in enumerate((0x19, 0x1D, 0x21, 0x25)):
        f["pad"]["stick"][at, i] = np.round(_get(r, offset, ">f4") * 80)
    f["pad"]["shoulder"][at] = np.round(np.clip(np.maximum(_get(r, 0x33, ">f4"), _get(r, 0x37, ">f4")), 0, 1) * 140)
    held = _get(r, 0x31, ">u2")
    f["pad"]["buttons"][at] = sum(((held & bit) != 0).astype(np.uint8) << i for i, bit in enumerate(BUTTONS))
    if 0x3B in e:
        r = e[0x3B]
        frame, spawn = _get(r, 1, ">i4") - FIRST, _get(r, 0x22, ">u4")
        order = np.lexsort((spawn, frame))
        r, frame = r[order], frame[order]
        slot = np.arange(len(r)) - np.searchsorted(frame, frame)  # oldest first
        keep = slot < hal.ITEMS
        r, frame, slot = r[keep], frame[keep], slot[keep]
        for k, v in dict(exists=True, type=_get(r, 5, ">u2"), state=r[:, 7], x=_get(r, 0x14, ">f4"),
                         y=_get(r, 0x18, ">f4")).items():
            f[f"item_{k}"][frame, slot] = v
    return f, dict(character=character[port], opponent=character[1 - port],
                   stage=STAGE[int(_get(e[0x36], 0x13, ">u2")[0])], rank=0, won=last[port] > last[1 - port])


def games(spec, root=ROOT):
    """[(path, port, name code)] of `BOT:CODE[:SINCE[:UNTIL]]` items, comma separated (dates as 2026-12-15)."""
    wanted = []
    for item in spec.split(","):
        bot, code, *when = item.split(":")
        wanted.append((bot, int(code), *(when + ["", ""][len(when):])))
    out = []
    for m in map(json.loads, open(root / "matches.jsonl")):
        path = root / f"{m['id']}.slp"
        for p in m["players"]:
            for bot, code, since, until in wanted:
                if p["botName"] == bot and m["startedAt"] >= since and (not until or m["startedAt"] < until):
                    if path.exists():
                        out.append((str(path), p["port"], code))
    return sorted(out)


def split(rows, every=12):
    """(training games, held-out games): a fixed twelfth of the replays is never trained on."""
    held = [r for r in rows if zlib.crc32(Path(r[0]).stem.encode()) % every == 0]
    return [r for r in rows if r not in set(held)], held
