"""FastPolicy gives the released model's probabilities, past a full history and after a reset.

Runs where the Faynt venv and a checkpoint are: vendor/Faynt-Tournament/.venv/bin/python -m pytest tests/test_faynt_fast.py
"""
import os
import sys
from pathlib import Path
from types import SimpleNamespace as N

import pytest

ROOT = Path(__file__).resolve().parents[1]
VENDOR = Path(os.environ.get("FAYNT_DIR", ROOT / "vendor/Faynt-Tournament"))
sys.path[:0] = [str(ROOT / "melee_llm/bots"), str(VENDOR.parent / "slippi-ai")]
pytest.importorskip("transformers")
pytest.importorskip("slippi_db")
np, torch = pytest.importorskip("numpy"), pytest.importorskip("torch")
WEIGHTS = [p for n in ("own-fox-s2-s400", "own-rl-8-d2-s400", "10M-Arena") if (p := VENDOR / f"weights/Faynt-{n}").exists()]


def random_game(rng):
    def body(exists):
        return dict(percent=np.uint16(rng.integers(0, 300)), facing=bool(rng.integers(2)), x=float(rng.normal(0, 80)),
                    y=float(rng.normal(0, 60)), action=np.uint16(rng.integers(0, 420)), character=np.uint8(rng.integers(33)),
                    invulnerable=bool(rng.integers(2)), jumps_left=np.uint8(rng.integers(7)),
                    shield_strength=np.float32(rng.uniform(0, 60)), on_ground=bool(rng.integers(2)), exists=exists)

    def player():
        return N(**body(True), nana=N(**body(bool(rng.integers(2)))))

    items = [N(exists=bool(rng.integers(3) == 0), type=np.uint16(rng.integers(0, 260)), state=np.uint8(rng.integers(0, 16)),
               x=float(rng.normal(0, 80)), y=float(rng.normal(0, 60))) for _ in range(15)]
    pad = N(main_stick=N(x=.5, y=.5), c_stick=N(x=.5, y=.5), shoulder=0., buttons=N(**dict.fromkeys("A B X Y Z L R D_UP".split(), False)))
    p0, p1 = player(), player()
    p0.controller = p1.controller = pad
    return N(p0=p0, p1=p1, stage=np.uint8(rng.integers(64)), randall=N(x=float(rng.normal(0, 60)), y=-20.), items=N15(items),
             fod_platforms=N(left=20., right=float(rng.uniform(0, 30))))


class N15(tuple):
    """Items as slippi-ai's tuple: iterable, and item_0 to item_14 by name."""

    def __getattr__(self, name):
        return self[int(name.removeprefix("item_"))]


def largest_gap(bot, games, resets=()):
    """The largest difference in any label's probability over `games`, both models fed the pads the fast one chooses."""
    import faynt_fast as F

    policy, fast = bot.model.policy, bot.fast
    fast.reset()
    cache, held, worst = bot.model.init_cache(1), (0, 0), 0.0
    labels = type(policy.codec.encode(bot._controller(next(iter(games)).p0.controller)))
    with torch.inference_mode():
        for i, game in enumerate(games):
            if i in resets:
                fast.reset()
            hidden = fast.backbone(fast.encode(game, held, bot.code))
            chosen = fast.sample(hidden, held, 1.0)
            residual = fast.residual @ hidden + fast.residual_bias
            mine = [fast.logits(0, residual, held[0]), fast.logits(1, residual + fast.components[0][-1][chosen[0]], held[1])]
            previous, teacher = (labels(torch.tensor([b]), torch.tensor([s])) for b, s in (held, chosen))
            encoded = policy.encoder(bot._tensors(game)[0], previous, player_name=None if bot.code is None else torch.tensor([bot.code]))
            out, cache = policy.backbone.step(encoded, cache, reset_mask=torch.tensor([i in resets]))
            theirs = policy.controller_head(out, previous, teacher).logits.values()
            worst = max([worst] + [np.abs(F._softmax(a) - F._softmax(b[0].numpy())).max() for a, b in zip(mine, theirs)])
            held = fast.back(chosen)
    return worst


def bot_of(path):
    import bot_faynt

    return bot_faynt.Bot(dict(config=dict(model=str(path), device="cpu", threads=1, own=True, items=4,
                                          name=None if "Arena" in path.name else 36), port=1, opponent_port=2))


@pytest.mark.skipif(not WEIGHTS, reason="no weights here")
@pytest.mark.parametrize("path", WEIGHTS, ids=lambda p: p.name)
def test_same_probabilities(path):
    rng = np.random.default_rng(0)
    assert largest_gap(bot_of(path), [random_game(rng) for _ in range(600)], resets=(0, 300)) < 1e-3


@pytest.mark.skipif(not WEIGHTS, reason="no weights here")
def test_samples_follow_the_probabilities_and_pads_read_back():
    import faynt_fast as F

    bot = bot_of(WEIGHTS[0])
    fast, rng = bot.fast, np.random.default_rng(1)
    hidden = fast.backbone(fast.encode(random_game(rng), (0, 0), 36))
    want = F._softmax(fast.logits(0, fast.residual @ hidden + fast.residual_bias, 0))
    got = np.bincount([fast.sample(hidden, (0, 0), 1.0)[0] for _ in range(20000)], minlength=len(want)) / 20000
    assert np.abs(got - want).max() < 0.02
    for chosen in zip(rng.integers(0, 728, 200), rng.integers(0, 85, 200)):
        pad = fast.pad(chosen)
        c = bot._controller(sys.modules["bot_faynt"].controller_of(pad))
        assert fast.label(c) == fast.back(chosen)
