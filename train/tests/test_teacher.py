"""farm.learner: a model scored without its cache reads the frames it is given and nothing else."""
import torch
from farm import common  # noqa: F401  (paths)
from farm import learner as L


class _Model:
    def init_cache(self, seats, device):
        shape = (2, seats, 256, 1, 4)
        return type("Cache", (), dict(keys=torch.ones(shape), values=torch.ones(shape)))()


def test_empty_snapshot_holds_nothing():
    snap = L.Snapshot.empty(_Model(), 3, device="cpu")
    assert snap.keys.shape == (2, 3, 1, 1, 4) and not snap.length.any() and not snap.position.any()
