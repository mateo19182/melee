"""A model of ours that also reads Fountain of Dreams' platform heights, which our imitation data does not have.

    cd train && PYTHONPATH=. ../vendor/Faynt-Tournament/.venv/bin/python -m own.widen SOURCE TARGET

SOURCE and TARGET are weight folders (or a released name for SOURCE). The new input's weights start at zero, so TARGET
plays exactly like SOURCE until RL finds a use for it; the script checks that on Fountain with the platforms moved.
"""
import argparse
import shutil
from pathlib import Path

import torch
from farm import common  # noqa: F401  (paths: melee_llm)
from farm.faynt import weights


def widen(source):
    """(the source model, its copy with the platform input)."""
    from transformers import AutoConfig, AutoModel

    old = AutoModel.from_pretrained(source, trust_remote_code=True).eval()
    config = AutoConfig.from_pretrained(source, trust_remote_code=True)
    assert not config.model_config["use_fod_platforms"], "it reads the platforms already"
    config.model_config.update(use_fod_platforms=True)
    new = AutoModel.from_config(config, trust_remote_code=True).eval()
    a, b = moved(new, 0.0, 0.0), moved(new, 20.0, 28.0)
    read = [new.policy.encoder(g, g.p0.controller) for g in (a, b)]
    platforms = (read[0] != read[1]).any(0)
    assert platforms.sum() == 2
    state = old.state_dict()
    for name, mine in new.state_dict().items():
        if mine.shape != state[name].shape:  # the backbone's input projection
            mine.zero_()
            mine[:, ~platforms] = state[name]
            state[name] = mine.clone()
    new.load_state_dict(state)
    return old, new


def moved(model, left, right):
    """The example frame, on Fountain with its platforms at these heights."""
    game = model.example_inputs(1, None)["game_state_t"]
    game.stage.fill_(8)  # libmelee's Fountain of Dreams
    game.fod_platforms.left.fill_(left)
    game.fod_platforms.right.fill_(right)
    return game


@torch.no_grad()
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("target")
    a = ap.parse_args()
    source, target = Path(weights(a.source)), Path(a.target)
    old, new = widen(str(source))
    for heights in ((0.0, 0.0), (20.0, 28.0)):
        logits = [m.step(game_state_t=g, controller_t=g.p0.controller, sample=False).logits
                  for m, g in ((m, moved(m, *heights)) for m in (old, new))]
        gap = max((logits[0][k] - logits[1][k]).abs().max().item() for k in logits[0])
        assert gap < 1e-4, gap
    target.mkdir(parents=True)
    new.save_pretrained(target)
    for f in source.glob("*.py"):
        shutil.copy2(f, target / f.name)
    print(f"{target}: plays as {source.name}, largest logit difference {gap:.1e}")


if __name__ == "__main__":
    main()
