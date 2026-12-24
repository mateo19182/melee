"""own.slp reads a replay as libmelee and slippi-ai's live parser do, which is what the bots play from.

    cd train && PYTHONPATH=. ../vendor/Faynt-Tournament/.venv/bin/python -m pytest tests/test_own_slp.py
"""
import numpy as np
import pytest

pytest.importorskip("farm.common")
slp = pytest.importorskip("own.slp")
if not (slp.ROOT / "matches.jsonl").exists():
    pytest.skip("no stomped replays here", allow_module_level=True)


@pytest.mark.parametrize("index", [0, -1])
def test_matches_live_parser(index):
    import melee
    from farm.common import LIVE  # noqa: F401
    from melee_llm.bots import bot_faynt  # noqa: F401  (paths)
    from slippi_db.parse_libmelee import Parser

    path, port, _ = slp.games("ligma fox:50")[index]
    f, labels = slp.side(path, port)
    console = melee.Console(is_dolphin=False, allow_old_version=True, path=path)
    console.connect()
    parser, seen = Parser(ports=(port + 1, 2 - port)), 0
    while (state := console.step()) is not None and seen < 3000:
        i = state.frame - slp.FIRST
        if i >= len(f):
            break
        g, row = parser.get_game(state), f[i]
        for name in ("p0", "p1"):
            p, r = getattr(g, name), row[name]
            for a, b in dict(percent="percent", x="x", y="y", action="action", shield="shield_strength", facing="facing",
                             jumps="jumps_left", invulnerable="invulnerable", on_ground="on_ground").items():
                assert np.isclose(float(r[a]), float(getattr(p, b))), (i, name, a, r[a], getattr(p, b))
            assert int(p.character) == labels["character" if name == "p0" else "opponent"]
        c = g.p0.controller
        stick = np.array([c.main_stick.x, c.main_stick.y, c.c_stick.x, c.c_stick.y]) * 2 - 1
        assert np.allclose(row["pad"]["stick"] / 80, stick, atol=0.007), (i, row["pad"]["stick"], stick * 80)
        items = sorted(state.projectiles, key=lambda q: q.spawn_id)[:4]
        assert row["item_exists"].sum() == len(items)
        for k, q in enumerate(items):
            assert (row["item_type"][k], row["item_state"][k]) == (q.type.value, q.subtype)
            assert np.isclose(row["item_x"][k], q.position.x)
        assert g.stage == labels["stage"]
        seen += 1
    assert seen > 1000
