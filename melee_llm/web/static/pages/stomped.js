// stomped.dev, the public bot ladder: leaderboard, running matches drawn from position snapshots, every finished
// match with its replay in Slippi Lab, and a channel that plays each new match as it finishes.
//
// /stomped               overview (?bot=<id> filters the match list)
// /stomped/<match id>    one match: replay, or the live view while it runs
// /stomped/tv            the channel (?bot=<id> to follow one bot)
//
// Everything goes through /api/stomped/*, which caches upstream answers and downloads a replay the first time
// someone opens it (web/stomped.py).
import { navigate } from "../app.js";
import { api, emptyState, fmt, h, link, mount, stocks, table } from "../lib.js";

const MINE = "XBhi80wA"; // m19182-yoshi
const CHARS = ["Falcon", "DK", "Fox", "G&W", "Kirby", "Bowser", "Link", "Luigi", "Mario", "Marth", "Mewtwo", "Ness",
  "Peach", "Pikachu", "ICs", "Puff", "Samus", "Yoshi", "Zelda", "Sheik", "Falco", "Y. Link", "Doc", "Roy", "Pichu", "Ganon"];
// Slippi's external character ids → libmelee's internal ids, which the renderer's animations are keyed by
const INTERNAL = [2, 3, 1, 24, 4, 5, 6, 17, 0, 18, 16, 8, 9, 12, 10, 15, 13, 14, 19, 7, 22, 20, 21, 26, 23, 25];
const STAGES = { 2: ["FOUNTAIN_OF_DREAMS", "Fountain"], 3: ["POKEMON_STADIUM", "Stadium"], 8: ["YOSHIS_STORY", "Yoshi's"],
  28: ["DREAMLAND", "Dreamland"], 31: ["BATTLEFIELD", "Battlefield"], 32: ["FINAL_DESTINATION", "FD"] };
const COLORS = ["var(--p1)", "var(--p2)"];
const LAG_FRAMES = 80; // draw this far behind the newest snapshot: covers the 1 s poll and its jitter
const FIRST_FRAME = -123;

const charName = (c) => (c === null || c === undefined ? "" : CHARS[c] ?? `#${c}`);
const stageName = (s) => STAGES[s]?.[1] ?? (s ? `stage ${s}` : "");
const when = (iso) => (iso ? Date.parse(iso) / 1000 : null);

let rendererMod = null;
const renderer = () => (rendererMod ??= import("/slippilab-live.js").catch((e) => { console.error(e); return null; }));

// Plays /live snapshots (about one a second) back smoothly: positions are interpolated between snapshots, and
// with no animation data each fighter is the renderer's capsule, facing the way it last moved.
class LiveStage {
  constructor(stage) {
    this.canvas = h("canvas.mc-canvas");
    this.buf = [];
    this.head = null;
    this.facing = [1, -1];
    this.view = null;
    renderer().then((m) => { if (m) this.view = new m.LiveView(this.canvas, { stage: STAGES[stage]?.[0] ?? "" }); });
  }
  push(m) {
    if (m.frame < 0) return;
    if (this.buf.length && m.frame < this.buf.at(-1).frame - 60) { this.buf = []; this.head = null; }
    if (!this.buf.length || m.frame > this.buf.at(-1).frame) this.buf.push({ frame: m.frame, players: m.players });
    if (this.buf.length > 20) this.buf.shift();
  }
  tick(dt) {
    if (!this.view || !this.buf.length) return;
    const target = this.buf.at(-1).frame - LAG_FRAMES;
    if (this.head === null || Math.abs(this.head - target) > 240) this.head = target;
    this.head += dt * 60 + (target - this.head) * 0.02;
    let i = this.buf.length - 1;
    while (i > 0 && this.buf[i].frame > this.head) i--;
    const a = this.buf[i], b = this.buf[i + 1] ?? a;
    const t = b.frame > a.frame ? Math.min(1, Math.max(0, (this.head - a.frame) / (b.frame - a.frame))) : 0;
    const row = [Math.round(this.head)];
    a.players.forEach((p, k) => {
      const q = b.players[k] ?? p;
      const x = p.x + (q.x - p.x) * t, y = p.y + (q.y - p.y) * t;
      if (Math.abs(q.x - p.x) > 1) this.facing[k] = q.x > p.x ? 1 : -1;
      row.push([x, y, this.facing[k], -1, 0, Math.round(p.percent), p.stocks, 60, 0, INTERNAL[p.character] ?? -1]);
    });
    this.view.draw(row);
  }
}

function sides(players, summary, live, big = false) {
  const side = (p, k) => {
    const s = live ? p : summary?.players?.[k];
    const won = summary && summary.winner === k;
    return h(`div.mc-player.p${k + 1}`, {},
      h("div.mc-name", {}, link(`/stomped?bot=${p.botId}`, p.botName), h("span.dim", {}, ` ${charName(p.character)}`), won ? " ★" : ""),
      h("div.mc-score", {}, h("span.mc-pct", { style: { color: COLORS[k] } }, s && s.percent !== null && s.percent !== undefined && (live || s.stocks > 0) ? `${Math.round(s.percent)}%` : "–"),
        s ? stocks(s.stocks, COLORS[k]) : null));
  };
  return h(`div.mc-players${big ? ".big" : ""}`, {}, players.map(side));
}

class LiveCard {
  constructor(m, big = false) {
    this.stage = new LiveStage(m.stage);
    this.overlay = h("div.mc-overlay");
    this.head = h("div.mc-head");
    this.foot = h("div.mc-foot");
    this.el = h(`div.card.mc${big ? ".big" : ""}`, {}, this.head, h("div.mc-stage", {}, this.stage.canvas, this.overlay), this.foot);
    this.big = big;
    this.update(m);
  }
  update(m) {
    this.stage.push(m);
    mount(this.head, h("div.mc-title", {}, h("span.badge.live", {}, "live"), h("span.spacer"),
      this.big ? null : link(`/stomped/${m.id}`, "Focus")),
      h("div.mc-meta", {}, [stageName(m.stage), m.frame > 0 ? fmt.frames(m.frame) : "starting"].filter(Boolean).join(" · ")));
    mount(this.foot, sides(m.players, null, true, this.big));
    this.overlay.textContent = m.frame < 0 ? "starting…" : "";
    this.overlay.classList.toggle("on", m.frame < 0);
  }
}

// Polls /live once a second while the page is visible and draws every running match (or just `only`).
function liveGrid(grid, signal, { only = null, big = false, onGone = null, empty = null } = {}) {
  const cards = new Map();
  let seen = false;
  async function poll() {
    if (document.hidden) return;
    let r;
    try { r = await api("/api/stomped/live"); } catch { return; }
    if (signal.aborted) return;
    const ms = (r.matches || []).filter((m) => !only || m.id === only);
    for (const [id, c] of cards) if (!ms.some((m) => m.id === id)) { c.el.remove(); cards.delete(id); }
    for (const m of ms) {
      let c = cards.get(m.id);
      if (!c) { c = new LiveCard(m, big); cards.set(m.id, c); grid.append(c.el); } else c.update(m);
    }
    if (empty) { if (ms.length) empty.remove(); else grid.append(empty); }
    if (ms.length) seen = true;
    else if (seen && onGone) onGone();
  }
  const id = setInterval(poll, 1000);
  poll();
  let last = performance.now();
  const loop = (t) => {
    if (signal.aborted) return;
    const dt = Math.min(0.25, (t - last) / 1000);
    last = t;
    for (const c of cards.values()) c.stage.tick(dt);
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
  signal.addEventListener("abort", () => clearInterval(id));
  return cards;
}

function resultCell(m) {
  const s = m.summary;
  if (m.status !== "completed" || !s) return h("span.badge" + (m.status === "running" ? ".live" : ""), {}, m.status);
  const w = m.players[s.winner];
  return h("span", {}, h("b", {}, w?.botName ?? "?"), h("span.dim", {}, ` ${s.players.map((p) => p.stocks).join("–")}${s.endReason !== "stocks" ? ` · ${s.endReason}` : ""}`));
}

function matchTable(rows) {
  return table([
    { label: "When", cls: "when", render: (m) => fmt.ago(when(m.endedAt || m.startedAt)) },
    { label: "Players", render: (m) => h("span", {}, ...m.players.flatMap((p, k) => [k ? h("span.dim", {}, "  vs  ") : null,
      h(`span${p.botId === MINE ? ".mine" : ""}`, {}, p.botName), h("span.dim", {}, ` (${charName(p.character)})`)])) },
    { label: "Stage", render: (m) => stageName(m.stage) },
    { label: "Result", render: resultCell },
    { label: "Length", cls: "num", render: (m) => fmt.frames(m.summary?.frames) },
  ], rows, { onRow: (m) => navigate(`/stomped/${m.id}`), rowClass: () => "clickable", empty: "No matches." });
}

async function overview(root, query, signal) {
  const bot = query.get("bot") || "";
  const board = await api("/api/stomped/leaderboard");
  const bots = board.rows || [];
  const named = bots.find((b) => b.botId === bot);
  const grid = h("div.mc-grid");
  const empty = h("div.card", { style: { gridColumn: "1 / -1" } }, emptyState("Nothing running", "Matches appear here when they start."));
  const list = h("div");
  const tv = `/stomped/tv${bot ? `?bot=${bot}` : ""}`;
  const pick = h("select", { onchange: (e) => navigate(`/stomped${e.target.value ? `?bot=${e.target.value}` : ""}`, true) },
    h("option", { value: "" }, "all bots"),
    bots.map((b) => h("option", { value: b.botId, selected: b.botId === bot }, `${b.rank}. ${b.name}`)));

  mount(root, h("div.pagehead", {}, h("h1", {}, "Stomped"),
    h("span.dim", {}, h("a", { href: "https://stomped.dev", target: "_blank" }, "stomped.dev"), ", a public ladder where Melee bots play each other around the clock"),
    h("span.spacer"), link(tv, h("button.primary", {}, named ? `Watch ${named.name}'s matches` : "Watch the channel"))),
    h("div.section-title", {}, h("h2", {}, "Live now")), grid,
    h("div.grid2", { style: { marginTop: "28px", alignItems: "start" } },
      h("div.card", {}, h("h2", {}, "Leaderboard"), table([
        { label: "#", cls: "num", key: "rank" },
        { label: "Bot", render: (b) => h(`span${b.botId === MINE ? ".mine" : ""}`, {}, b.name, h("span.dim", {}, ` ${b.owner}`)) },
        { label: "Rating", cls: "num", render: (b) => fmt.num(b.rating, 1) },
        { label: "W–L", cls: "num", render: (b) => `${b.wins}–${b.losses}` },
      ], bots.slice(0, 25), { onRow: (b) => navigate(`/stomped?bot=${b.botId}`, true), rowClass: (b) => `clickable${b.botId === bot ? " selected" : ""}` })),
      h("div.card", {}, h("h2", {}, "Matches ", h("span.dim", {}, named ? named.name : "every bot")),
        h("div.filters", {}, h("label.field", {}, "Bot", pick),
          bot !== MINE ? h("button", { onclick: () => navigate(`/stomped?bot=${MINE}`, true) }, "Mine") : null),
        list)));

  liveGrid(grid, signal, { empty });
  let rows = [];
  async function more() {
    const qs = new URLSearchParams({ limit: 50, ...(bot ? { bot } : {}), ...(rows.length ? { before: rows.at(-1).id } : {}) });
    const r = await api(`/api/stomped/matches?${qs}`);
    rows = rows.concat((r.matches || []).filter((m) => m.status !== "running"));
    mount(list, matchTable(rows), (r.matches || []).length === 50
      ? h("div", { style: { textAlign: "center", marginTop: "16px" } }, h("button", { onclick: more }, "Show more")) : null);
  }
  await more();
}

// One match. In the channel, `next` is called once the replay has played to its end.
async function matchView(root, id, signal, { channel = null } = {}) {
  let m;
  try { m = await api(`/api/stomped/matches/${id}`); } catch { mount(root, h("div.card", {}, emptyState("Match not found", ""))); return; }
  const s = m.summary;
  const head = h("div.pagehead", { style: { flexDirection: "column", alignItems: "stretch", gap: "8px" } },
    h("div.matchup", {}, ...m.players.flatMap((p, k) => [k ? h("span.vs", {}, "vs") : null,
      h(`span.side.p${k + 1}`, {}, h(`span${s && s.winner === k ? ".won" : ""}`, {}, link(`/stomped?bot=${p.botId}`, p.botName)),
        h("span.char", {}, charName(p.character)))])),
    h("div.meta-row", {}, s ? h("span.badge.hi", {}, `${m.players[s.winner]?.botName} wins`) : h("span.badge.live", {}, m.status),
      s ? h("span", {}, `${s.players.map((p) => p.stocks).join("–")} stocks${s.endReason !== "stocks" ? ` · ${s.endReason}` : ""}`) : null,
      m.stage ? h("span.badge", {}, stageName(m.stage)) : null,
      h("span", {}, `${fmt.time(when(m.startedAt))}${s ? ` · ${fmt.frames(s.frames)}` : ""}`),
      h("span.spacer"),
      channel ? channel.controls : link("/stomped", "← Stomped"),
      m.status === "completed" ? h("a", { href: `/api/stomped/replay/${id}.slp`, download: `${id}.slp` }, "Download .slp") : null));

  if (m.status === "running") {
    const grid = h("div.mc-focus");
    mount(root, head, grid);
    // when it ends, its replay replaces the live view
    liveGrid(grid, signal, { only: id, big: true, onGone: () => { if (!signal.aborted) matchView(root, id, signal, { channel }); } });
    return;
  }
  if (m.status !== "completed") { mount(root, head, h("div.card", {}, emptyState(`Match ${m.status}`, "There is no replay to show."))); channel?.next(id); return; }

  const replayUrl = `/api/stomped/replay/${id}.slp`;
  const iframe = h("iframe.replay-frame", { src: `/slippilab/?replayUrl=${encodeURIComponent(replayUrl)}`, allow: "fullscreen" });
  mount(root, head, iframe);
  if (!channel) return;
  const lastFrame = FIRST_FRAME + (s?.frames ?? 0) - 1;
  let done = false;
  const finish = () => { if (!done && !signal.aborted) { done = true; channel.next(id); } };
  // fallback when no frames arrive (replay failed to load): move on after the game's length plus a margin
  const fallback = setTimeout(finish, ((s?.frames ?? 7200) / 60 + 30) * 1000);
  const onMsg = (e) => {
    if (e.source !== iframe.contentWindow || e.data?.type !== "slippilab:frame") return;
    if (e.data.frame >= lastFrame - 2) setTimeout(finish, 2500);
  };
  window.addEventListener("message", onMsg);
  signal.addEventListener("abort", () => { window.removeEventListener("message", onMsg); clearTimeout(fallback); });
}

// The channel: the newest finished match first, then each next one in order as it finishes.
async function channelView(root, query, signal) {
  const bot = query.get("bot") || "";
  const watched = new Set();
  let current = null;
  let inner = null;
  const label = h("span.dim");
  const controls = h("span", { style: { display: "inline-flex", gap: "12px", alignItems: "center" } },
    h("span.badge.live", {}, "channel"), label, h("a", { href: "#", onclick: (e) => { e.preventDefault(); next(current?.id); } }, "Skip →"),
    link(`/stomped${bot ? `?bot=${bot}` : ""}`, "Exit"));

  async function completed() {
    const r = await api(`/api/stomped/matches?${new URLSearchParams({ limit: 20, ...(bot ? { bot } : {}) })}`);
    return (r.matches || []).filter((m) => m.status === "completed").sort((a, b) => when(a.endedAt) - when(b.endedAt));
  }
  async function next(afterId) {
    if (signal.aborted) return;
    inner?.abort();
    inner = new AbortController();
    signal.addEventListener("abort", () => inner.abort());
    const mine = inner.signal;
    for (;;) {
      let list = [];
      try { list = await completed(); } catch { /* retry below */ }
      if (mine.aborted) return;
      const after = afterId ? list.findIndex((m) => m.id === afterId) : -1;
      const pick = afterId ? list.slice(after + 1).find((m) => !watched.has(m.id)) : list.at(-1);
      if (pick) {
        current = pick;
        watched.add(pick.id);
        label.textContent = bot ? `following ${pick.players.find((p) => p.botId === bot)?.botName ?? "one bot"}` : "every bot";
        history.replaceState(null, "", `/stomped/tv${bot ? `?bot=${bot}` : ""}`);
        await matchView(root, pick.id, mine, { channel: { controls, next } });
        return;
      }
      mount(root, h("div.card", {}, emptyState("Waiting for the next match", "It starts playing as soon as a match finishes."), controls));
      await new Promise((r) => setTimeout(r, 10000));
      if (mine.aborted) return;
    }
  }
  next(null);
}

export default async function stomped(root, { id, query }, signal) {
  if (id === "tv") return channelView(root, query, signal);
  if (id) return matchView(root, id, signal);
  return overview(root, query, signal);
}
