"""farm.rl's opponents: lanes balanced towards even ones, past selves, pool parsing."""
import numpy as np

from farm.rl import balanced, draw_past, parse_pool, restore

POOL = [("self", 8), ("faynt:easy/YOSHI", 20), ("faynt:even/YOSHI", 10), ("faynt:hard/YOSHI", 10), ("faynt:new/FOX", 1)]
NAMES = ["self", "easy", "even", "hard", "new"]


def test_balanced():
    row = dict(played=dict(self=9, easy=40, even=20, hard=20), won=dict(self=4, easy=39, even=10, hard=1))
    lanes = dict(zip(NAMES, (n for _, n in balanced(POOL, NAMES, [row] * 5))))
    assert sum(lanes.values()) == 49 and lanes["self"] == 8
    assert lanes["even"] == lanes["new"] > 3 * lanes["hard"] and lanes["hard"] >= lanes["easy"] >= 1


def test_balanced_reads_recent_rows():
    old, new = (dict(played=dict(easy=10, even=10, hard=10, new=10), won=dict(easy=w, even=5, hard=5, new=5)) for w in (5, 10))
    assert dict(balanced(POOL, NAMES, [old] * 50 + [new] * 50))["faynt:easy/YOSHI"] == 1


def test_draw_past_prefers_recent(tmp_path):
    rng = np.random.default_rng(0)
    assert draw_past(tmp_path, "init", rng) == "init"
    for i in range(1, 11):
        (tmp_path / "ckpt" / f"step-{i:05d}").mkdir(parents=True)
    drawn = [int(draw_past(tmp_path, "init", rng)[-2:]) for _ in range(2000)]
    assert set(drawn) == set(range(1, 11)) and 6 < np.mean(drawn) < 8


def test_pool_keeps_player_options():
    pool = "self:48,faynt:@past1,name=37,items=4,delay=2,own=1:8,faynt:base,name=17+27,own=1:2"
    assert parse_pool(pool) == [("self", 48), ("faynt:@past1,name=37,items=4,delay=2,own=1", 8),
                                ("faynt:base,name=17+27,own=1", 2)]


def test_restore_keeps_the_new_rate():
    import torch

    def adam(lr):
        p = torch.nn.Parameter(torch.ones(2))
        p.grad = torch.ones(2)
        o = torch.optim.Adam([p], lr=lr)
        o.step()
        return o, p

    (old, _), (new, p) = adam(0.1), adam(0.01)
    old.step()
    restore([new], [old.state_dict()])
    assert new.param_groups[0]["lr"] == 0.01 and new.state[p]["step"] == 2
    restore([new], [old.state_dict()] * 2)
    assert new.state[p]["step"] == 2
