"""farm.columns against the live path it stands in for, on simulator games of every stage and mixed characters.

    cd train && PYTHONPATH=. ../vendor/Faynt-Tournament/.venv/bin/python -m pytest tests/test_columns.py
"""
import math

import numpy as np
import pytest

pytest.importorskip("torch")
pytest.importorskip("slippi_ai")
from farm import columns  # noqa: E402
from farm.common import Brain, Frame  # noqa: E402
from farm.faynt import controller_of, matrix, oldest_items, press  # noqa: E402

msl = pytest.importorskip("melee_sim")

PAIRS = [("POPO", "FALCO"), ("PEACH", "FOX"), ("YOSHI", "SHEIK"), ("MARTH", "POPO"), ("LINK", "JIGGLYPUFF"),
         ("CPTFALCON", "SAMUS")]


def shaped_seat(a, b, qa, edge):
    """The reward of one player, a -> b, q its opponent before, in plain Python."""
    import melee

    hang = melee.Action.EDGE_CATCHING.value
    lost = max(0, int(a["stocks"]) - int(b["stocks"]))
    damage = 0.0 if lost else max(0.0, float(b["percent"]) - float(a["percent"]))
    x, y, ox = float(b["pos_x"]), float(b["pos_y"]), float(qa["pos_x"])
    grab = (int(b["action_id"]) == hang and int(a["action_id"]) != hang and not bool(qa["invulnerable"])
            and (ox > -edge if x < 0 else ox < edge))
    off = math.hypot(max(0.0, abs(x) - edge), max(0.0, y - 60.0, -y)) > 50
    to = np.array([ox - float(a["pos_x"]), float(qa["pos_y"]) - float(a["pos_y"])])
    norm = np.linalg.norm(to)
    toward = float(np.array([x - float(a["pos_x"]), y - float(a["pos_y"])]) @ to / norm) if norm > 1e-6 and not lost else 0.0
    return -lost - 0.01 * damage - 0.02 * grab - 0.1 / 60 * off + 0.001 * toward


def random_pads(rng, n):
    pads = np.zeros((n, 13), np.float32)
    pads[:, :4] = rng.integers(0, 161, (n, 4)) / np.float32(160)
    pads[rng.random(n) < 0.3, :4] = 0.5
    pads[:, 4] = rng.choice([0, 0, 0.2, 0.35, 0.71, 1], n)
    pads[:, 5:] = rng.random((n, 8)) < 0.15
    return pads


def test_columns_match_the_live_path():
    import melee

    from farm.run import DATA, RING, STAGES
    from melee_llm.sim.state import SIM_STAGE
    from slippi_db.parse_libmelee import Parser

    rng = np.random.default_rng(0)
    n = 2 * len(PAIRS)
    seats = [(lane, port) for lane in range(n) for port in (1, 2)]
    lanes, ports = (np.array(x) for x in zip(*seats))
    env = msl.EnvBatch(batch_size=n, length=RING, action_format="raw", data_dir=str(DATA))
    stages = [melee.Stage[STAGES[i % len(STAGES)]] for i in range(n)]
    for lane in range(n):
        env.configure_matches([msl.MatchConfig(
            stage=SIM_STAGE[stages[lane]], seed=lane, max_frame=28800, players=tuple(
                msl.PlayerConfig(melee.Character[c].value, controller_port=i)
                for i, c in enumerate(PAIRS[lane % len(PAIRS)])))], env_ids=[lane])
    env.reset_all()
    live, parsers = Brain(seats), [Parser(ports=(p, 3 - p)).get_game for _, p in seats]
    edge = np.array([melee.stages.EDGE_POSITION[s] for s in stages])
    inputs, known = np.zeros(n, env.raw_action_view.dtype), np.zeros(n, bool)
    fresh, active, rows = np.ones(n, bool), np.ones(n, bool), np.zeros(len(seats), live.rows.dtype)
    own, seen = random_pads(rng, len(seats)), np.zeros(columns.ROWS, bool)
    for t in range(1500):
        if env.t >= env.length:
            env.reset_cursor()
        frame = Frame(env.current_frame, inputs, known, fresh, active)
        states = live.states(frame)
        games = [read(states[lane]) for read, (lane, _) in zip(parsers, seats)]
        kept = [oldest_items(g, states[lane], 4) for g, (lane, _) in zip(games, seats)]
        ours = columns.read(frame.obs, inputs, known, lanes, ports, 4)
        np.testing.assert_array_equal(ours, matrix(kept), err_msg=f"frame {t}")
        seen |= (ours != ours[:, :1]).any(1)
        if t % 10 == 0:
            mine = [g._replace(p0=g.p0._replace(controller=controller_of(c))) for g, c in zip(kept, own)]
            np.testing.assert_array_equal(columns.read(frame.obs, inputs, known, lanes, ports, 4, own), matrix(mine))
            whole, theirs = columns.read(frame.obs, inputs, known, lanes, ports), matrix(games)
            at = columns.LAYOUT[("items", "x")]  # without a limit the slots may differ, the items not
            np.testing.assert_array_equal(np.sort(whole[at], 0), np.sort(theirs[at], 0))
        if t % 6 == 0:
            own = random_pads(rng, len(seats))
        for i, c in enumerate(own):
            press(live.controllers[i], c)
            live.controllers[i].raw_input(live.rows[i])
        np.testing.assert_array_equal(columns.raw_rows(own, rows), live.rows)
        before = frame.obs.copy()
        env.raw_action_view[env.t]["players"][lanes, ports - 1] = rows
        np.copyto(inputs, env.raw_action_view[env.t])
        env.step(active.astype(np.uint8))
        known[:], fresh[:] = True, False
        after = env.current_frame
        u = columns.shaped(before, after, edge)
        for lane in range(n):
            slot = lambda r, p: next(s for s in r[lane]["slots"] if s["source_player"] == p)
            for p in (0, 1):
                want = shaped_seat(slot(before, p), slot(after, p), slot(before, 1 - p), edge[lane])
                assert u[lane, p] == pytest.approx(want, abs=1e-12)
    env.close()
    for field in (("p0", "nana", "x"), ("randall", "x"), ("fod_platforms", "left"), ("items", "x")):
        assert seen[columns.LAYOUT[field]].any(), f"{field} never varied: the games do not cover it"


def test_threads_play_the_same_games():
    import melee

    from farm.envs import Envs

    rng, n = np.random.default_rng(1), 7
    one, many = Envs(n, 1), Envs(n, 3)
    for e in (one, many):
        for lane in range(n):
            e.configure(lane, msl.MatchConfig(stage=8, seed=lane, max_frame=400 + lane, players=tuple(
                msl.PlayerConfig(melee.Character[c].value, controller_port=i) for i, c in enumerate(PAIRS[lane % 6]))))
        e.reset(range(n))
    raw, ended = np.zeros(n, one.input_dtype), 0
    for t in range(1200):
        if t % 6 == 0:
            for port in (0, 1):
                raw["players"][:, port] = columns.raw_rows(random_pads(rng, n), raw["players"][:, port].copy())
        done = one.step(raw)
        np.testing.assert_array_equal(done, many.step(raw))
        if done.any():
            for e in (one, many):
                e.reset(np.flatnonzero(done))
            ended += done.sum()
        assert one.obs.tobytes() == many.obs.tobytes() and one.last.tobytes() == many.last.tobytes()
    assert ended > n
    one.close(), many.close()
