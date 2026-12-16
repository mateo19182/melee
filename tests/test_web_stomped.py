"""The stomped proxy serves kept replays without calling stomped and refuses ids that are not stomped ids."""
import os

os.environ.setdefault("STOMPED_KEEP_MINE", "0")

from starlette.testclient import TestClient

from melee_llm.web import server, stomped


def test_kept_replay_and_bad_ids(tmp_path, monkeypatch):
    monkeypatch.setattr(stomped, "STOMPED_REPLAYS", tmp_path)
    (tmp_path / "AbCd1234.slp").write_bytes(b"slp")

    async def no_network(*a, **kw):
        raise AssertionError("called stomped")
    monkeypatch.setattr(stomped._client, "get", no_network)

    c = TestClient(server.app)
    r = c.get("/api/stomped/replay/AbCd1234.slp")
    assert r.status_code == 200 and r.content == b"slp"
    assert c.get("/api/stomped/replay/a.b.slp").status_code == 404
    assert c.get("/api/stomped/matches/x").status_code == 404
    assert c.get("/api/stomped/matches?bot=../x").status_code == 404
