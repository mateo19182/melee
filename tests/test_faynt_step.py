"""FastBackbone gives the released backbone's numbers, past a full history and after a reset."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "melee_llm/bots"))
torch = pytest.importorskip("torch")
pytest.importorskip("transformers")
WEIGHTS = sorted(p for p in (ROOT / "vendor/Faynt-Tournament/weights").glob("Faynt-own-*") if (p / "config.json").exists())


@pytest.mark.skipif(not WEIGHTS, reason="no weights of ours here")
def test_same_numbers():
    from faynt_step import FastBackbone
    from transformers import AutoModel

    backbone = AutoModel.from_pretrained(str(WEIGHTS[-1]), trust_remote_code=True).eval().policy.backbone
    torch.manual_seed(0)
    fast, cache = FastBackbone(backbone), backbone.init_cache(1)
    with torch.inference_mode():
        for i in range(600):
            x, reset = torch.randn(1, backbone.input_dim), i in (0, 300)
            if reset:
                fast.reset()
            want, cache = backbone.step(x, cache, reset_mask=torch.tensor([reset]))
            assert torch.allclose(fast.step(x), want, atol=2e-4, rtol=1e-3), i
