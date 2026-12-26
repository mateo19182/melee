"""farm.rl.balanced: lanes go to the opponents the learner beats about half the time."""
from farm.rl import balanced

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
