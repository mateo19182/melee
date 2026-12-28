"""Simulator rows in, Faynt's inputs out, for all seats at once; and chosen pads back to raw input rows.

The same values as the live path (StateBuilder, slippi-ai's Parser, SimController), which builds Python objects seat by
seat: tests/test_columns.py plays both side by side. A frame's inputs are one float32 matrix [ROWS, seats], every field
a row (all fields are floats, flags or small integers, so float32 holds them exactly).
"""
import functools

import melee
import numpy as np

from .common import LIVE  # noqa: F401  (paths: melee_llm, melee_sim)

BUTTONS = ("A", "B", "X", "Y", "Z", "L", "R", "D_UP")
SLOTS = 15  # item slots the model reads
_BASE = {"percent": "percent", "facing": "facing", "x": "pos_x", "y": "pos_y", "action": "action_id",
         "invulnerable": "invulnerable", "character": "char_id", "jumps_left": "jumps_left",
         "shield_strength": "shield_hp", "on_ground": "on_ground"}
_WHOLE = ("percent",)  # floats the parser truncates
_FLAGS = ("facing", "invulnerable", "on_ground")
_PAD = [("main_stick", "x"), ("main_stick", "y"), ("c_stick", "x"), ("c_stick", "y"), ("shoulder",),
        *(("buttons", b) for b in BUTTONS)]
_PLAYER = [(f,) for f in _BASE] + [("controller", *p) for p in _PAD] + [("nana", "exists")] + [("nana", f) for f in _BASE]
_ITEM = {"exists": "exists", "type": "type", "state": "state", "x": "pos_x", "y": "pos_y"}
PATHS = ([(p, *f) for p in ("p0", "p1") for f in _PLAYER]
         + [("stage",), ("randall", "x"), ("randall", "y"), ("fod_platforms", "left"), ("fod_platforms", "right")]
         + [("items", f) for f in _ITEM])


def _layout():
    out, at = {}, 0
    for path in PATHS:
        n = SLOTS if path[0] == "items" else 1
        out[path] = slice(at, at + n)
        at += n
    return out, at


LAYOUT, ROWS = _layout()
_P = {p: LAYOUT[(p, "percent")].start for p in ("p0", "p1")}
_CTRL = {p: LAYOUT[(p, "controller", "main_stick", "x")].start for p in ("p0", "p1")}
_NANA = {p: LAYOUT[(p, "nana", "exists")].start for p in ("p0", "p1")}


@functools.cache
def _tables():
    """Lookups made by the live path's own functions: processed sticks by raw (x, y), analog triggers by raw value,
    libmelee's stage ids by the simulator's, and Randall by frame."""
    from melee.stages import RANDALL_INTERVAL

    from melee_llm.sim.slippi import processed_stick
    from melee_llm.sim.state import SIM_STAGE

    raw = range(-128, 128)
    stick = np.array([[processed_stick(x, y) for y in raw] for x in raw], np.float32) / np.float32(2) + np.float32(0.5)
    trigger = np.array([0.0 if v / 140 <= 0.3 else v / 140 for v in range(256)], np.float32)
    stage = np.zeros(64, np.float32)
    for ours, sim in SIM_STAGE.items():
        stage[sim] = ours.value
    randall = [melee.randall_position(f) for f in range(RANDALL_INTERVAL)]
    return stick, trigger, stage, np.array([[(a + b) / 2, y] for y, a, b in randall], np.float32)


def _player(out, at, rows):
    for i, (name, field) in enumerate(_BASE.items()):
        v = rows[field]
        out[at + i] = np.trunc(v) if name in _WHOLE else v != 0 if name in _FLAGS else v


def _pads(out, at, raw, known):
    """The controller the game read: processed sticks, trigger and buttons of the raw rows; neutral where unknown."""
    stick, trigger = _tables()[:2]
    out[at:at + 2] = stick[raw["main_x"].astype(int) + 128, raw["main_y"].astype(int) + 128].T
    out[at + 2:at + 4] = stick[raw["c_x"].astype(int) + 128, raw["c_y"].astype(int) + 128].T
    held = raw["buttons"]
    out[at + 4] = np.where(held & _BITS["L"] | held & _BITS["R"], 1.0,
                           np.where(held & _BITS["Z"], np.float32(0.35), trigger[np.maximum(raw["l"], raw["r"])]))
    for i, b in enumerate(BUTTONS):
        out[at + 5 + i] = held & (_BITS["A"] | _BITS["Z"] if b == "A" else _BITS[b]) != 0
    out[at:at + 4, ~known], out[at + 4:at + 13, ~known] = 0.5, 0.0


_BITS = {"A": 0x0100, "B": 0x0200, "X": 0x0400, "Y": 0x0800, "Z": 0x0010, "R": 0x0020, "L": 0x0040, "D_UP": 0x0008}


def read(obs, inputs, has_input, lanes, ports, items=0, own=None):
    """The inputs of seats (lanes[i], ports[i]), each as p0. `obs`, `inputs`, `has_input`: a Frame's, by lane. `items`:
    only that many items, the oldest (0: all). `own` [seats, 13]: pads to read as p0's controller."""
    _, _, stages, randall = _tables()
    n = len(lanes)
    out = np.zeros((ROWS, n), np.float32)
    slots, followers = obs["slots"], obs["followers"]
    for p, source in (("p0", ports - 1), ("p1", 2 - ports)):
        _player(out, _P[p], slots[lanes, (slots["source_player"][lanes] == source[:, None]).argmax(1)])
        mine = (followers["source_player"][lanes] == source[:, None]) & (followers["present"][lanes] != 0)
        some = np.flatnonzero(mine.any(1))
        if len(some):
            nana = np.zeros((1 + len(_BASE), len(some)), np.float32)
            nana[0] = 1
            _player(nana, 1, followers[lanes[some], mine[some].argmax(1)])
            out[_NANA[p]:_NANA[p] + len(nana), some] = nana
        if p == "p0" and own is not None:
            at = _CTRL[p]
            out[at:at + 5], out[at + 5:at + 13] = own[:, :5].T, own[:, 5:].T > 0.5
        else:
            _pads(out, _CTRL[p], inputs["players"][lanes, source], has_input[lanes])
    stage = obs["stage_id"][lanes]
    out[LAYOUT[("stage",)]] = stages[stage]
    story = np.flatnonzero(stage == 8)
    if len(story):
        out[LAYOUT[("randall", "x")].start:LAYOUT[("randall", "y")].stop, story] = (
            randall[obs["frame_id"][lanes[story]] % len(randall)].T)
    fountain = stage == 2
    if fountain.any():
        fod = obs["stage"]["fod_platforms"][lanes]
        for side in ("left", "right"):
            out[LAYOUT[("fod_platforms", side)]] = np.where(fountain, fod[side], 0)
    there = obs["items"]["exists"][lanes] != 0
    some = np.flatnonzero(there.any(1))
    if len(some):
        found, there = obs["items"][lanes[some]], there[some]
        age = np.where(there, found["spawn_id"].astype(np.int64), 2**40).argsort(1, kind="stable")[:, :items or SLOTS]
        there = np.take_along_axis(there, age, 1)
        for name, field in _ITEM.items():
            at = LAYOUT[("items", name)].start
            v = np.where(there, np.take_along_axis(found[field], age, 1), 0)
            out[at:at + v.shape[1], some] = (v != 0 if name == "exists" else v).T
    return out


def raw_rows(pads, out):
    """Write pads [seats, 13] (main x/y, c x/y, shoulder, buttons) as raw input rows, as SimController does."""
    sticks = np.clip(np.rint((pads[:, :4] - np.float32(0.5)) * np.float32(160)), -80, 80).astype(np.int8)
    for i, f in enumerate(("main_x", "main_y", "c_x", "c_y")):
        out[f] = sticks[:, i]
    out["l"], out["r"] = np.clip(np.rint(pads[:, 4] * np.float32(140)), 0, 255), 0
    out["buttons"] = (pads[:, 5:] > 0.5) @ np.array([_BITS[b] for b in BUTTONS], np.uint16)
    return out


def shaped(before, after, edge):
    """The shaped reward u [lanes, 2] of both source players over one transition. `edge` [lanes]: the stage's."""
    grabs, hangs = melee.Action.EDGE_CATCHING.value, np.arange(len(before))
    a, b = ([r["slots"][hangs, (r["slots"]["source_player"] == p).argmax(1)] for p in (0, 1)] for r in (before, after))
    u = np.zeros((len(before), 2))
    for p, q in ((0, 1), (1, 0)):
        pa, pb, qa = a[p], b[p], a[q]
        f = lambda r, k: r[k].astype(np.float64)
        lost = np.maximum(0, pa["stocks"].astype(int) - pb["stocks"].astype(int))
        damage = np.where(lost, 0.0, np.maximum(0.0, f(pb, "percent") - f(pa, "percent")))
        x, y, ox = f(pb, "pos_x"), f(pb, "pos_y"), f(qa, "pos_x")
        grab = ((pb["action_id"] == grabs) & (pa["action_id"] != grabs) & (qa["invulnerable"] == 0)
                & np.where(x < 0, ox > -edge, ox < edge))
        off = np.hypot(np.maximum(0.0, np.abs(x) - edge), np.maximum(np.maximum(0.0, y - 60.0), -y)) > 50
        tx, ty = ox - f(pa, "pos_x"), f(qa, "pos_y") - f(pa, "pos_y")
        norm = np.hypot(tx, ty)
        toward = ((x - f(pa, "pos_x")) * tx + (y - f(pa, "pos_y")) * ty) / np.where(norm > 1e-6, norm, 1.0)
        u[:, p] = (-lost - 0.01 * damage - 0.02 * grab - 0.1 / 60 * off
                   + 0.001 * np.where((norm > 1e-6) & (lost == 0), toward, 0.0))
    return u
