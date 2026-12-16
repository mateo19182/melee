"""stomped.dev spectator proxy for the Stomped page: leaderboard, match lists, running matches and replays.

stomped's API is public but sends no CORS headers, so the browser reads it through here. Each upstream answer
is cached for a few seconds and shared by every viewer, so upstream traffic depends on how often pages poll,
not on how many viewers there are. Our bot's replays are fetched in the background as its matches end; any
other replay is downloaded only when someone opens it, once, then kept.
"""
from __future__ import annotations

import asyncio
import logging
import os
import re
import time
from pathlib import Path

import httpx

from melee_llm.paths import STOMPED_REPLAYS

API = "https://api.stomped.dev"
ID = re.compile(r"^[A-Za-z0-9_-]{4,24}$")
MINE = os.environ.get("STOMPED_BOT", "XBhi80wA")  # m19182-yoshi
MINE_EVERY_S = 300
DOWNLOAD_GAP_S = 2.1  # stomped allows 30 replay downloads a minute; stay under it

_client = httpx.AsyncClient(base_url=API, timeout=httpx.Timeout(20.0, connect=5.0),
                            headers={"User-Agent": "melee-llm-viewer"})
_cache: dict[str, tuple[float, object]] = {}
_inflight: dict[str, asyncio.Future] = {}
_download_lock = asyncio.Lock()
_last_download = 0.0


class Upstream(Exception):
    def __init__(self, status: int, retry_after: float | None = None):
        super().__init__(f"stomped answered {status}")
        self.status, self.retry_after = status, retry_after


async def _get_json(path: str, params: dict, ttl: float):
    """GET with a shared cache; concurrent requests for the same key wait for one upstream call."""
    key = path + "?" + "&".join(f"{k}={v}" for k, v in sorted(params.items()))
    hit = _cache.get(key)
    if hit and time.monotonic() - hit[0] < ttl:
        return hit[1]
    if key in _inflight:
        return await asyncio.shield(_inflight[key])
    fut = asyncio.get_running_loop().create_future()
    _inflight[key] = fut
    try:
        r = await _client.get(path, params=params)
        if r.status_code != 200:
            raise Upstream(r.status_code)
        data = r.json()
        _cache[key] = (time.monotonic(), data)
        if len(_cache) > 500:
            for k in sorted(_cache, key=lambda k: _cache[k][0])[:250]:
                del _cache[k]
        fut.set_result(data)
        return data
    except BaseException as e:
        if hit:  # serve the stale answer rather than an error
            fut.set_result(hit[1])
            return hit[1]
        fut.set_exception(e)
        fut.exception()  # mark retrieved when nobody else waits
        raise
    finally:
        del _inflight[key]


async def leaderboard():
    return await _get_json("/leaderboard", {}, 60)


async def live():
    return await _get_json("/live", {}, 1.0)


async def matches(bot: str = "", before: str = "", limit: int = 50):
    params = {"limit": max(1, min(limit, 100))}
    if bot:
        params["botId"] = bot
    if before:
        params["before"] = before
    # A page further back never changes; the newest page is what the channel polls.
    return await _get_json("/matches", params, 600 if before else 10)


async def match(mid: str):
    return await _get_json(f"/matches/{mid}", {}, 10)


def cached_replay(mid: str) -> Path | None:
    p = STOMPED_REPLAYS / f"{mid}.slp"
    return p if p.exists() else None


async def replay(mid: str) -> Path:
    """The replay's local file, downloading it first if this is the first time anyone opened it."""
    if p := cached_replay(mid):
        return p
    global _last_download
    async with _download_lock:
        if p := cached_replay(mid):
            return p
        wait = DOWNLOAD_GAP_S - (time.monotonic() - _last_download)
        if wait > 0:
            await asyncio.sleep(wait)
        _last_download = time.monotonic()
        r = await _client.get(f"/matches/{mid}.slp")
        if r.status_code == 429:
            raise Upstream(429, float(r.headers.get("Retry-After") or r.headers.get("RateLimit-Reset") or 10))
        if r.status_code != 200 or not r.content:
            raise Upstream(r.status_code)
        STOMPED_REPLAYS.mkdir(parents=True, exist_ok=True)
        p = STOMPED_REPLAYS / f"{mid}.slp"
        tmp = p.with_suffix(".part")
        tmp.write_bytes(r.content)
        tmp.replace(p)
        return p


async def keep_mine() -> None:
    """Every few minutes, fetch the replays of our bot's newest finished matches that are not kept yet."""
    while True:
        try:
            page = await matches(MINE, limit=50)
            for m in page.get("matches", []):
                if m.get("status") == "completed" and m.get("replayBytes") and not cached_replay(m["id"]):
                    await replay(m["id"])
        except Upstream as e:
            await asyncio.sleep(e.retry_after or 0)
        except Exception as e:  # keep the loop alive through network trouble
            logging.warning("stomped: fetching our replays failed: %s", e)
        await asyncio.sleep(MINE_EVERY_S)
