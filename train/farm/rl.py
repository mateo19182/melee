"""RL in the simulator farm, after Faynt's Arena stage (Faynt paper, section 4.4 and appendix E.6).

    cd train && MELEE_WEB_DATA=~/projects/ai/melee-llm/data PYTHONPATH=. \\
        ../vendor/Faynt-Tournament/.venv/bin/python -m farm.rl RUN [--init 10M-Arena] [--pool ...] [--steps N]

The learner plays one character (--character, Yoshi by default) in every lane, starting from Faynt 10M Arena, which
is also the reference policy of the KL leash. Lanes are split over a pool (`--pool NAME:LANES,...`): `self` lanes are
dittos with the learner on both sides; any other name is a farm player (`phillip:MODEL/CHARACTER`,
`faynt:VARIANT/CHARACTER`) on the other port, with its options if any
(`faynt:own-rl-0-s1900,name=35,items=4,own=1/YOSHI:8`: one of our own checkpoints).
Each RL step plays --frames frames in every lane, then updates the value network once per 128-frame rollout and the
policy with two PPO epochs. Settings default to the paper's 10M "leash" run (Table 2).

Writes data/train/runs/RUN/: run.json, rl.jsonl (one line per step; the web Training page reads both), ckpt/step-N
(a Faynt checkpoint directory, playable as `faynt:/abs/path`), last.pt (to resume), replays/ (sample games as .slp).
Lanes chosen with --publish appear on the web's All matches page while they play.

--delay plays the learner with input delay, as on stomped.dev: the pad chosen after reading frame F lands on frame
F + 1 + N. `N` is fixed; `STEP:N,STEP:N,...` is a curriculum (from each STEP on, delay N); with --advance W,
`N1,N2,...` is a ladder: it moves to the next delay once the learner has won at least W of its games against the
pool's farm players (--judge: only those of these kinds) over the last --window steps at the current one (the level
is kept in last.pt). With delay the model reads its own last chosen pad as its controller (as at delay 0) rather than
the applied one, which is N frames older; --no-own turns that off. With its own pads read, the policy and the value
net know what is pending, so an action keeps the advantage of the frame it was chosen on. --shift (the default
without own pads) credits it with the advantage of the frame it lands on (`learner.shift`); with own pads that
pairs each choice with noise and the policy only grows more random (E49).

Our own models (train/own) need --name CODE (`python -m own.data 0,12`: 18 at no delay, 19 at 12 frames for a pro
winner) and --items 4, for the learner and the reference alike.

--balance treats the pool's lanes as a first split: at each checkpoint they are dealt again by recent win rates
(`balanced`), and training restarts itself from that checkpoint if the split changed enough. Self keeps its lanes.

--characters A,B,... trains one model on all of them: every game draws the learner's character and its opponent's
(an opponent given as NAME/CHARACTER keeps its own).
--delays 0,1,... deals an input delay to each learner seat, told to it by its name code (--name is the code at no
delay). A pool player `faynt:@past1,OPTIONS` is one of the run's own earlier checkpoints, drawn again at every save
(`@past2`: a second one).

--check (with a few --steps) only measures: how well the learner reproduces the actor's action probabilities.
"""
import argparse
import collections
import json
import math
import os
import re
import shutil
import sys
import time
import types
from pathlib import Path

import numpy as np

from . import columns, common  # noqa: F401  (common: paths of melee_llm and melee_sim)
from .common import LIVE, Brain, Frame
from .envs import Envs
from .run import STAGES, TIMER, stage_of

POOL = ("self:32,phillip:fox_d18_vs_yoshi_v3/FOX:8,phillip:marth_d18_vs_yoshi_v3/MARTH:8,"
        "phillip:falco_d18_vs_yoshi/FALCO:4,phillip:sheik_d18_vs_yoshi/SHEIK:4,phillip:peach_d18_vs_yoshi_v3/PEACH:4,"
        "phillip:yoshi_d18_ditto/YOSHI:4")
HIST = 128  # frames before each rollout the value network reads
ROLL = 128  # frames per rollout
ALL = slice(None)


def parse_delay(text):
    """`10` or `0:1,50:2,...` -> [(from_step, delay)], sorted."""
    if ":" not in text:
        return [(0, int(text))]
    out = sorted((int(a), int(b)) for a, b in (x.split(":") for x in text.split(",")))
    assert out[0][0] == 0, "a delay curriculum starts at step 0"
    return out


def delay_at(schedule, it):
    return [d for s, d in schedule if s <= it][-1]


def final_delay(text):
    """The last delay of any --delay form."""
    return int(text.replace(":", ",").split(",")[-1])


class Ladder:
    def __init__(self, levels, target, window, level=0):
        self.levels, self.target, self.window, self.level = levels, target, window, level
        self.recent = collections.deque(maxlen=window)

    @property
    def delay(self):
        return self.levels[self.level]

    def record(self, won, played):
        """One step's results against the farm players; True when this moves to the next delay."""
        self.recent.append((won, played))
        games = sum(p for _, p in self.recent)
        if (len(self.recent) < self.window or self.level == len(self.levels) - 1 or not games
                or sum(w for w, _ in self.recent) < self.target * games):
            return False
        self.level += 1
        self.recent.clear()
        return True


def parse_pool(text):
    out = []
    for item in re.split(r",(?=\w+:)", text):  # a player may carry options: faynt:NAME,name=35,items=4/YOSHI:4
        name, _, lanes = item.rpartition(":")
        out.append((name, int(lanes)))
    return out


def balanced(pool, names, rows, window=50):
    """The pool with its lanes dealt again: self keeps its own, every opponent gets one, and the rest go by p(1 - p),
    p the win rate over the last `window` log rows. An opponent without games counts as even."""
    won, played = collections.Counter(), collections.Counter()
    for r in rows[-window:]:
        won.update(r["won"])
        played.update(r["played"])
    rivals = [g for g, (name, _) in enumerate(pool) if name != "self"]
    p = {g: (won[names[g]] + 1) / (played[names[g]] + 2) for g in rivals}
    spare = sum(pool[g][1] for g in rivals) - len(rivals)
    total = sum(x * (1 - x) for x in p.values())
    share = {g: spare * p[g] * (1 - p[g]) / total for g in rivals}
    lanes = {g: 1 + int(share[g]) for g in rivals}
    for g in sorted(rivals, key=lambda g: int(share[g]) - share[g])[:spare + len(rivals) - sum(lanes.values())]:
        lanes[g] += 1
    return [(name, lanes.get(g, n)) for g, (name, n) in enumerate(pool)]


def _slots(obs):
    return {int(s["source_player"]): s for s in obs["slots"] if s["source_player"] < 2}


def draw_past(run, init, rng):
    """A random checkpoint of the run, the newest ones likelier; its starting policy before there is any."""
    steps = sorted((run / "ckpt").glob("step-*"))
    if not steps:
        return init
    return str(steps[int(len(steps) * math.sqrt(rng.random()))])


# ---------------------------------------------------------------- the learner's seats

class Seats(Brain):
    """The learning policy on all its seats: one CUDA-graph step a frame, recording what RL needs.

    `pads` keeps each seat's last max_delay + 1 chosen pads (newest last); the one pressed is `delay` frames old.
    With `own`, the model reads the newest as its controller instead of the pad the game applied. `delay` and `name`
    are one for all seats or an array of one per seat."""

    def __init__(self, model, seats, seed, max_delay=0, own=False, name=None, items=0):
        from .faynt import NEUTRAL, GraphStep

        super().__init__(seats)
        self.step = GraphStep(model, len(self.seats), 1.0, seed, name)
        self.items = items
        self.lanes, self.ports = (np.array(x) for x in zip(*self.seats))
        self.pads = np.tile(NEUTRAL, (len(self.seats), max_delay + 1, 1))
        self.delay, self.own = 0, own

    def read(self, frame):
        """This frame's inputs for every seat, and which seats start a game."""
        from .faynt import NEUTRAL

        reset = frame.fresh[self.lanes]
        self.pads[reset] = NEUTRAL
        return columns.read(frame.obs, frame.inputs, frame.has_input, self.lanes, self.ports, self.items,
                            self.pads[:, -1] if self.own else None), reset

    def collect(self):
        """The raw rows to press, and the labels and log-probabilities of the pads chosen on the frame sent."""
        pads, labels, logp = self.step.receive()
        self.pads = np.concatenate([self.pads[:, 1:], pads[:, None]], axis=1)
        now = self.pads[np.arange(len(self.seats)), -1 - np.asarray(self.delay)]
        return columns.raw_rows(now, self.rows), labels, logp


class Buffers:
    """One RL step of every learner seat, HIST frames of history first and one bootstrap frame last."""

    def __init__(self, frames, seats):
        self.n, self.S = HIST + frames + 1, seats
        self.x = None  # [frames, columns.ROWS, seats]
        self.reset = np.zeros((self.n, seats), bool)
        self.valid = np.zeros((self.n, seats), bool)
        self.labels = np.zeros((self.n, seats, 2), np.int64)
        self.logp = np.zeros((self.n, seats), np.float32)
        self.reward = np.zeros((self.n, seats), np.float32)
        self.done = np.zeros((self.n, seats), bool)

    def put(self, i, inputs, reset):
        if self.x is None:
            # frames never played (history before the first step) hold the first frame: masked, but encodable
            self.x = np.repeat(inputs[None], self.n, axis=0)
        self.x[i] = inputs
        self.reset[i], self.valid[i] = reset, True

    def roll(self):
        """Keep the last HIST decision frames as the next step's history; the bootstrap frame becomes its first."""
        frames = self.n - HIST - 1
        for a in [self.x, self.reset, self.valid, self.labels, self.logp, self.reward, self.done]:
            a[:HIST + 1] = a[frames:frames + HIST + 1].copy()


# ---------------------------------------------------------------- update

class Learner:
    def __init__(self, model, ref, value, args, opponent, name=None, teacher=None, taught=None):
        """`opponent`: each seat's pool group, for a value network that is told it; `name`: each seat's name code;
        `teacher`: a model to imitate on the `taught` seats (one bool each) while they play --teach's character."""
        import torch

        self.torch, self.model, self.ref, self.value, self.a = torch, model, ref, value, args
        self.opponent = torch.tensor(opponent).cuda()
        self.name = None if name is None else torch.as_tensor(name).cuda().expand(len(opponent))
        self.opt_pi = [torch.optim.Adam(model.parameters(), lr=args.lr)]
        if args.muon:
            matrices, rest = split(model)
            self.opt_pi = [torch.optim.Muon(matrices, lr=args.muon, weight_decay=0.0, momentum=0.95, nesterov=True),
                           torch.optim.Adam(rest, lr=args.lr)]
        self.opt_v = torch.optim.Adam(value.parameters(), lr=args.lr)
        from farm import learner as L

        self.score, self.v = L.score, value
        if args.compile:
            self.score = L.compiled(L.score, L.native(model.policy), L.native(ref.policy))
            self.v = L.compiled(value, L.native(value.backbone))
        self.gamma = 2 ** (-1 / (60 * args.half_life))
        self.teacher = teacher
        if teacher is not None:
            import melee

            self.taught, self.pupil = torch.as_tensor(taught).cuda(), melee.Character[args.teach.rpartition("/")[2]].value
            self.teach = L.compiled(L.score, L.native(teacher.policy)) if args.compile else L.score

    def game(self, buf, a, b, seats=ALL):
        from .faynt import _leaves

        x = self.x[a:b, :, seats]
        g = self.model.example_inputs(x.shape[-1], b - a, device="cuda")["game_state_t"]
        for path, t in _leaves(g):
            rows = x[:, columns.LAYOUT[path]]  # [frames, 1 or item slots, seats]
            t.copy_(rows.permute(2, 0, 1) if t.dim() == 3 else rows[:, 0].T)
        return g

    def gpu(self, x, a, b, seats=ALL):
        return self.torch.from_numpy(np.ascontiguousarray(np.swapaxes(x[a:b, seats], 0, 1))).cuda()

    def values(self, buf, end, grad=False, seats=ALL):
        """V for the ROLL frames ending at buffer index `end` (exclusive), reading HIST frames before them."""
        a = end - HIST - ROLL
        g = self.game(buf, a, end, seats)
        with self.torch.set_grad_enabled(grad):
            v = self.v(g, self.model.codec.encode(g.p0.controller), self.gpu(buf.reset, a, end, seats), self.gpu(buf.valid, a, end, seats),
                           self.opponent[seats])
        return v[:, HIST:]

    def logits(self, net, buf, snap, r, grad=False, seats=ALL):
        """Log-probabilities and labels of rollout r, for all seats or the `seats` slice of them."""
        from farm import learner as L

        ControllerLabels = L.native(net.policy).ControllerLabels
        a, b = HIST + r * ROLL, HIST + (r + 1) * ROLL
        g = self.game(buf, a, b, seats)
        lab = self.gpu(buf.labels, a, b, seats)
        with self.torch.set_grad_enabled(grad):
            out = self.score(net.policy, g, self.model.codec.encode(g.p0.controller), ControllerLabels(lab[..., 0], lab[..., 1]),
                          self.gpu(buf.reset, a, b, seats), snap.pick(seats),
                          name=None if self.name is None else self.name[seats])
        return L.log_probs(out), lab

    def lesson(self, buf, r, like, size):
        """(the teacher's log-probabilities for rollout r, shaped as `like`; which frames count). The actor's cache is
        the learner's, so the teacher reads the HIST frames before the rollout instead."""
        from farm import learner as L

        torch, a, b = self.torch, r * ROLL, HIST + (r + 1) * ROLL
        playing = self.x[a + HIST:b, columns.LAYOUT[("p0", "character")]][:, 0].T == self.pupil
        on = playing & self.taught[:, None] & self.gpu(buf.valid, a + HIST, b)
        out = {k: torch.zeros_like(v) for k, v in like.items()}
        rows = on.any(1).nonzero()[:, 0]
        for i in range(0, len(rows), size):
            mine = rows[i:i + size]
            seats = torch.cat([mine, mine[:1].expand(size - len(mine))])  # one shape, for the compiler
            at = seats.cpu().numpy()
            g, lab = self.game(buf, a, b, seats), self.gpu(buf.labels, a, b, at)
            with torch.no_grad():
                p = L.log_probs(self.teach(
                    self.teacher.policy, g, self.model.codec.encode(g.p0.controller),
                    L.native(self.teacher.policy).ControllerLabels(lab[..., 0], lab[..., 1]),
                    self.gpu(buf.reset, a, b, at), L.Snapshot.empty(self.teacher, size), self.gpu(buf.valid, a, b, at),
                    name=self.name[seats]))
            for k in out:
                out[k][mine] = p[k][:len(mine), HIST:].to(out[k].dtype)
        return out, on

    def update(self, buf, snaps, it, delay=0):
        from farm import learner as L

        torch, a = self.torch, self.a
        self.x = torch.from_numpy(buf.x).cuda()
        n = len(snaps)
        m = collections.defaultdict(float)
        size = -(-buf.S // a.seat_groups)
        groups = [slice(i, i + size) for i in range(0, buf.S, size)]  # what fits in GPU memory at once
        per = -(-(a.value_seats or buf.S) // size)
        batches = [groups[i:i + per] for i in range(0, len(groups), per)]
        # value and returns
        every = lambda end: torch.cat([self.values(buf, end, seats=s) for s in groups])
        V = [every(HIST + (r + 1) * ROLL) for r in range(n)]
        boot = every(buf.n)[:, -1]
        G, A = [], []
        for r in range(n):
            s = slice(HIST + r * ROLL, HIST + (r + 1) * ROLL)
            nxt = V[r + 1][:, 0] if r + 1 < n else boot
            g = L.returns(self.gpu(buf.reward, s.start, s.stop), self.gpu(buf.done, s.start, s.stop), V[r], nxt,
                          self.gamma)
            G.append(g)
            A.append(g - V[r])
        for r in range(n):
            for batch in batches:
                self.opt_v.zero_grad()
                seats = sum(len(G[r][s]) for s in batch)
                for s in batch:
                    v = self.values(buf, HIST + (r + 1) * ROLL, grad=True, seats=s)
                    loss = (v - G[r][s]).pow(2).mean() * len(v)
                    (loss / seats).backward()
                    m["value_loss"] += loss.item() / n / buf.S
                self.opt_v.step()
        if a.shift and delay:
            moved = L.shift(torch.cat(A, 1), self.gpu(buf.done, HIST, HIST + n * ROLL), delay)
            A = list(moved.split(ROLL, 1))
        m["advantage_abs"] = float(torch.cat(A).abs().mean())
        m["return_mean"] = float(torch.cat(G).mean())
        if it < a.value_warmup:
            m["phase"] = "value warm-up"
            return dict(m)
        # behaviour (old) and reference distributions, from the stored actor caches
        def whole(net, r):
            parts = [self.logits(net, buf, snaps[r], r, seats=s) for s in groups]
            return {k: torch.cat([p[k] for p, _ in parts]) for k in parts[0][0]}, torch.cat([lab for _, lab in parts])

        old, ref, labs = [], [], []
        for r in range(n):
            o, lab = whole(self.model, r)
            old.append(o)
            ref.append(whole(self.ref, r)[0])
            labs.append(lab)
            s = slice(HIST + r * ROLL, HIST + (r + 1) * ROLL)
            actor = self.gpu(buf.logp, s.start, s.stop)
            mine = L.chosen(o, lab[..., 0], lab[..., 1])
            m["actor_logp_gap"] += float((actor - mine).abs().mean()) / n
            m["kl_ref_now"] += float(L.kl(o, ref[-1]).mean()) / n
        if it < a.value_warmup + a.zero_steps:
            m["phase"] = "zero-lr"
            return dict(m)
        m["phase"] = "ppo"
        teach = a.teach_weight * max(0.0, 1 - it / a.teach_fade) if self.teacher is not None else 0.0
        if teach:
            lessons = [self.lesson(buf, r, old[r], size) for r in range(n)]
            m["teach_weight"], m["taught"] = teach, sum(float(on.float().mean()) for _, on in lessons) / n
            m["kl_teacher"] = (sum(float((L.kl(p, old[r]) * on).sum()) for r, (p, on) in enumerate(lessons))
                               / max(1, sum(int(on.sum()) for _, on in lessons)))
        start = ({k: v.clone() for k, v in self.model.state_dict().items()}, [_copy_opt(o) for o in self.opt_pi])
        # every minibatch holds some seats of every rollout, and is worked through in chunks that fit in GPU memory
        chunks = [[(r, s) for r in range(n) for g, s in enumerate(groups) if (r + g) % a.minibatches == j]
                  for j in range(a.minibatches)]
        for epoch in range(a.epochs):
            for batch in chunks:
                for o in self.opt_pi:
                    o.zero_grad()
                decisions = sum(len(range(buf.S)[s]) for _, s in batch)
                for r, s in batch:
                    new, lab = self.logits(self.model, buf, snaps[r], r, grad=True, seats=s)
                    cut = lambda d: {k: v[s] for k, v in d.items()}
                    loss, parts = L.policy_loss(new, cut(old[r]), cut(ref[r]), lab[..., 0], lab[..., 1], A[r][s],
                                                eps=a.eps, w_pg=a.w_pg, beta=a.beta, lam_fwd=a.lam_fwd,
                                                lam_rev=a.lam_rev)
                    if teach:
                        p, on = lessons[r]
                        loss = loss + teach * (L.kl(cut(p), new) * on[s]).mean()
                    (loss * (len(new["buttons"]) / decisions)).backward()
                    if epoch == a.epochs - 1:
                        for k, v in parts.items():
                            m[k] += float(v.detach()) * len(new["buttons"]) / buf.S / n
                for o in self.opt_pi:
                    o.step()
        with torch.no_grad():
            moved = sum(float(L.kl(old[r], whole(self.model, r)[0]).mean())
                        for r in range(0, n, 4)) / len(range(0, n, 4))
        m["kl_step"] = moved
        if moved > a.guard:
            self.model.load_state_dict(start[0])
            for o, was in zip(self.opt_pi, start[1]):
                o.load_state_dict(was)
            m["guard"] = 1
        return dict(m)


def split(model):
    """(the backbone's attention and feed-forward matrices, every other parameter), as our imitation training does."""
    from own.train import MUON

    named = dict(model.named_parameters())
    matrices = [k for k in named if ".layers." in k and k.split(".")[-2] in MUON]
    return [named[k] for k in matrices], [p for k, p in named.items() if k not in set(matrices)]


def restore(opts, saved):
    """Load the optimizers' state, keeping the learning rates given now; with other optimizers than before, start fresh."""
    if len(opts) != len(saved):
        print("other optimizers than in the checkpoint: starting them fresh", flush=True)
        return
    for o, was in zip(opts, saved):
        rates = [g["lr"] for g in o.param_groups]
        o.load_state_dict(was)
        for g, lr in zip(o.param_groups, rates):
            g["lr"] = lr


def _copy_opt(opt):
    import copy

    return copy.deepcopy(opt.state_dict())


# ---------------------------------------------------------------- main loop

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--init", default="10M-Arena", help="starting policy (released variant or checkpoint directory)")
    ap.add_argument("--ref", default="10M-Arena", help="reference policy for the KL leash")
    ap.add_argument("--pool", default=POOL)
    ap.add_argument("--character", default="YOSHI", help="the learner's character")
    ap.add_argument("--characters", help="comma-separated: draw both players' characters from these every game")
    ap.add_argument("--balance", action="store_true", help="at each checkpoint, deal the pool's lanes again towards the "
                    "opponents the learner beats about half the time (and restart from it)")
    ap.add_argument("--frames", type=int, default=2048, help="frames per lane per RL step (a multiple of 128)")
    ap.add_argument("--steps", type=int, default=1000)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--teach", metavar="WEIGHTS/CHARACTER", help="imitate this model while playing CHARACTER")
    ap.add_argument("--teach-delay", type=int, default=2, help="on the seats at this input delay, the teacher's own")
    ap.add_argument("--teach-weight", type=float, default=0.03, help="KL(teacher || pi) weight at step 0")
    ap.add_argument("--teach-fade", type=int, default=1000, help="step at which that weight reaches 0")
    ap.add_argument("--muon", type=float, default=0, help="learning rate of Muon on the backbone's attention and "
                    "feed-forward matrices (0: Adam on everything)")
    ap.add_argument("--minibatches", type=int, default=1, help="policy updates per epoch, each on a share of the seats")
    ap.add_argument("--w-pg", type=float, default=3.0)
    ap.add_argument("--beta", type=float, default=0.3, help="behaviour KL weight")
    ap.add_argument("--lam-fwd", type=float, default=0.003, help="KL(pi || ref) weight")
    ap.add_argument("--lam-rev", type=float, default=0.003, help="KL(ref || pi) weight")
    ap.add_argument("--eps", type=float, default=0.01, help="log-ratio clip")
    ap.add_argument("--half-life", type=float, default=8.0, help="reward half-life in seconds")
    ap.add_argument("--critic", default="2x128", help="layers x width of the value network (width a multiple of 64)")
    ap.add_argument("--critic-opponent", action="store_true", help="tell the value network which opponent it faces")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--guard", type=float, default=0.005, help="undo a step whose KL(old || new) exceeds this")
    ap.add_argument("--value-warmup", type=int, default=20, help="value-only steps first")
    ap.add_argument("--zero-steps", type=int, default=3, help="then steps that only measure")
    ap.add_argument("--save-every", type=int, default=25)
    ap.add_argument("--replay-minutes", type=float, default=20, help="record one game per pool group this often")
    ap.add_argument("--publish", type=int, default=1, help="lanes per pool group shown on the All matches page")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--delay", default="0", help="input delay in frames, or a curriculum STEP:N,STEP:N,...")
    ap.add_argument("--delays", help="comma-separated input delays dealt over the learner's seats")
    ap.add_argument("--advance", type=float, help="win rate that moves a --delay ladder N1,N2,... to its next delay")
    ap.add_argument("--window", type=int, default=20, help="steps at a delay the ladder judges --advance over")
    ap.add_argument("--judge", default="", help="pool kinds whose games the ladder counts (e.g. phillip; default: all "
                    "but self)")
    ap.add_argument("--own", action=argparse.BooleanOptionalAction, default=None,
                    help="read its own last chosen pad as its controller (default: on when there is delay)")
    ap.add_argument("--shift", action=argparse.BooleanOptionalAction, default=None,
                    help="credit an action with the advantage of the frame it lands on (default: off with --own)")
    ap.add_argument("--name", type=int, help="name code told to the learner and the reference (our own models)")
    ap.add_argument("--items", type=int, default=0, help="item limit of the model's data (our own models: 4)")
    ap.add_argument("--seat-groups", type=int, default=1,
                    help="groups the seats are split into for the update's passes (GPU memory)")
    ap.add_argument("--compile", action="store_true", help="torch.compile the update (a slow first step, then faster)")
    ap.add_argument("--sim-threads", type=int, default=8, help="threads the simulator's games are split over")
    ap.add_argument("--value-seats", type=int, default=0,
                    help="seats per update of the value network (default: all of them)")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    assert a.frames % ROLL == 0 and a.minibatches < a.seat_groups + a.frames // ROLL  # none is empty
    if a.advance is not None:
        ladder = Ladder([int(x) for x in a.delay.split(",")], a.advance, a.window)
        schedule = [(0, d) for d in ladder.levels]
    else:
        ladder, schedule = None, parse_delay(a.delay)
    delays = [int(x) for x in a.delays.split(",")] if a.delays else None
    if delays:
        assert a.name is not None and not ladder and not a.shift, "--delays needs --name, and one schedule for the run"
        a.own = True
    cast = a.characters.split(",") if a.characters else None
    kinds = set(filter(None, a.judge.split(",")))

    def judges(name):
        return name != "self" and (not kinds or name.partition(":")[0] in kinds)

    if a.own is None:
        a.own = any(d for _, d in schedule)
    if a.shift is None:
        a.shift = not a.own
    if a.check:
        a.value_warmup, a.zero_steps = 0, 10**9

    import melee
    import melee_sim as msl
    import torch
    from transformers import AutoModel

    from melee_llm.sim.slippi import Encoder
    from melee_llm.sim.state import SIM_STAGE

    from . import learner as L
    from .faynt import weights
    from .run import brain

    torch.manual_seed(a.seed)
    run = LIVE / "data/train/runs" / a.run
    (run / "ckpt").mkdir(parents=True, exist_ok=True)
    (run / "replays").mkdir(exist_ok=True)
    pool = parse_pool(a.pool)
    lanes = sum(n for _, n in pool)
    group = [g for g, (_, n) in enumerate(pool) for _ in range(n)]
    opp_char = [a.character if name == "self" else name.partition("/")[2] or "YOSHI" for name, _ in pool]
    names = [name.split("/")[0].split(":")[-1].split(",")[0] if name != "self" else "self" for name, _ in pool]
    # a model in the pool with several characters gets one log entry per character
    names = [n if names.count(n) == 1 else f"{n}-{c.lower()}" for n, c in zip(names, opp_char)]
    if a.balance and (run / "rl.jsonl").exists():
        pool = balanced(pool, names, [json.loads(x) for x in (run / "rl.jsonl").read_text().splitlines()])
        group = [g for g, (_, n) in enumerate(pool) for _ in range(n)]
    me_port = [1 + lane % 2 for lane in range(lanes)]
    seats, opp = [], collections.defaultdict(list)
    for lane in range(lanes):
        name = pool[group[lane]][0]
        if name == "self":
            seats += [(lane, 1), (lane, 2)]
        else:
            seats.append((lane, me_port[lane]))
            opp[name.partition("/")[0]].append((lane, 3 - me_port[lane]))

    model = AutoModel.from_pretrained(weights(a.init), trust_remote_code=True).eval().cuda()
    ref = AutoModel.from_pretrained(weights(a.ref), trust_remote_code=True).eval().cuda().requires_grad_(False)
    layers, width = map(int, a.critic.split("x"))
    value = L.Value(model, layers, width, len(pool) if a.critic_opponent else 0).cuda()
    seat_delay = np.resize(delays, len(seats)) if delays else None
    seat_name = a.name + seat_delay if delays else a.name
    teacher = taught = None
    if a.teach:
        assert delays and a.name is not None, "--teach needs --delays and --name"
        # in the learner's classes: each folder brings its own, and they refuse each other's controllers
        teacher = type(model).from_pretrained(weights(a.teach.rpartition("/")[0])).eval().cuda()
        teacher.requires_grad_(False)
        taught = seat_delay == a.teach_delay
    learner = Learner(model, ref, value, a, [group[lane] for lane, _ in seats], seat_name, teacher, taught)
    it, frames_total = 0, 0
    if (run / "last.pt").exists():
        state = torch.load(run / "last.pt", map_location="cuda", weights_only=False)
        model.load_state_dict(state["model"])
        value.load_state_dict(state["value"])
        restore(learner.opt_pi, state["opt_pi"] if isinstance(state["opt_pi"], list) else [state["opt_pi"]])
        restore([learner.opt_v], [state["opt_v"]])
        it, frames_total = state["it"], state["frames"]
        if ladder:
            ladder.level = state.get("level", 0)
        print(f"resumed at step {it}", flush=True)
        log_path = run / "rl.jsonl"
        if log_path.exists():  # steps after the checkpoint are replayed: drop their lines
            keep = [x for x in log_path.read_text().splitlines() if json.loads(x)["iter"] <= it]
            log_path.write_text("".join(x + "\n" for x in keep))
    me = Seats(model, seats, a.seed + it, max(delays or [d for _, d in schedule]), a.own, seat_name, a.items)
    luck = np.random.default_rng(a.seed + it + 1)
    past = [spec for spec in opp if spec.startswith("faynt:@past")]

    def resolve(spec):
        if spec not in past:
            return spec
        options = spec.partition(",")[2]
        return f"faynt:{draw_past(run, weights(a.init), luck)}" + (f",{options}" if options else "")

    others = {spec: brain(spec.partition(":")[0], resolve(spec), s, a.seed + it, False, True)
              for spec, s in opp.items()}
    S = len(seats)
    if not (run / "run.json").exists() or it == 0:
        (run / "run.json").write_text(json.dumps(dict(
            kind="rl", algo="faynt-ppo", args=vars(a), init=weights(a.init) + "/model.safetensors",
            pool=names, lanes={n: k for n, (_, k) in zip(names, pool)}, seats=S, envs=lanes, delay=a.delay,
            replays=str(run / "replays"), params=sum(p.numel() for p in model.parameters()),
            started_at=time.time()), indent=1))

    env = Envs(lanes, a.sim_threads)
    game_no = [it * lanes + lane for lane in range(lanes)]
    next_game = it * lanes + lanes
    rng = np.random.default_rng(a.seed + it)

    pair = [None] * lanes  # each lane's (learner's, opponent's) character

    def configure(lane):
        chars = [str(c) for c in rng.choice(cast, 2)] if cast else [a.character, opp_char[group[lane]]]
        if "/" in pool[group[lane]][0]:
            chars[1] = opp_char[group[lane]]
        pair[lane] = tuple(chars)
        if me_port[lane] == 2:
            chars.reverse()
        stage = melee.Stage[stage_of(game_no[lane] + int(rng.integers(6)) * 2, STAGES)]
        env.configure(lane, msl.MatchConfig(
            stage=SIM_STAGE[stage], seed=(a.seed + game_no[lane]) % 2**32, max_frame=TIMER,
            ucf_cardinals_1_0_enabled=True,
            players=tuple(msl.PlayerConfig(melee.Character[c].value, controller_port=i) for i, c in enumerate(chars))))
        return stage

    stage = [configure(lane) for lane in range(lanes)]
    env.reset(range(lanes))
    edge = melee.stages.EDGE_POSITION
    edges = np.array([edge[s] for s in stage])
    opp_at = {spec: (np.array([lane for lane, _ in s]), np.array([port - 1 for _, port in s])) for spec, s in opp.items()}
    inputs = np.zeros(lanes, dtype=env.input_dtype)
    has_input, fresh, active = np.zeros(lanes, bool), np.ones(lanes, bool), np.ones(lanes, bool)
    buf = Buffers(a.frames, S)

    # watching: live lanes on the All matches page, sample .slp games
    from melee_llm.matches import MatchPublisher

    def agent(name, char):
        return types.SimpleNamespace(name=name, character=melee.Character[char], cpu_level=0)

    pubs, who = {}, "all" if cast else a.character.title()
    for g, (name, _) in enumerate(pool):
        for lane in [x for x in range(lanes) if group[x] == g][:a.publish]:
            ag = {me_port[lane]: agent(f"learner step {it}", pair[lane][0]),
                  3 - me_port[lane]: agent("learner" if name == "self" else names[g], pair[lane][1])}
            pubs[lane] = MatchPublisher(ag, stage[lane], "sim", 10**6, 60000 + lane, None,
                                        meta=dict(source="training", label=f"RL {a.run}: {who} vs {names[g]}"))
    pub_game, watched = collections.Counter(), Brain([(lane, 1) for lane in pubs])
    record, last_arm = {}, 0.0  # lane -> (name, encoder, chunks)

    def finish_publish(lane, ob):
        sl = _slots(ob)
        ports = {1: 0, 2: 1}
        st = {p: int(sl[ports[p]]["stocks"]) for p in (1, 2)}
        pc = {p: float(sl[ports[p]]["percent"]) for p in (1, 2)}
        win = 1 if (st[1], -pc[1]) > (st[2], -pc[2]) else 2 if (st[2], -pc[2]) > (st[1], -pc[1]) else None
        pubs[lane].game_end(pub_game[lane], types.SimpleNamespace(
            winner=win, stocks=st, percent=pc, frames=int(ob["frame_id"]) + 123,
            seconds=(int(ob["frame_id"]) + 123) / 60, replay=None))

    stats = collections.defaultdict(lambda: collections.defaultdict(float))
    matchups = collections.defaultdict(lambda: [0.0, 0])  # opponent:mine-theirs -> won, played
    log = open(run / "rl.jsonl", "a")
    pending = None  # (inputs, reset) of the bootstrap frame, the next step's first frame
    first, again = True, False
    try:
        while it < a.steps:
            t0 = time.monotonic()
            me.delay = seat_delay if delays else ladder.delay if ladder else delay_at(schedule, it)
            snaps = []
            total = 0.0
            for k in range(a.frames + 1):
                frame = Frame(env.obs, inputs, has_input, fresh, active)
                if pending is not None and k == 0:
                    seen, reset = pending
                else:
                    seen, reset = me.read(frame)
                    if first:
                        reset[:] = True
                        first = False
                buf.put(HIST + k, seen, reset)
                if k == a.frames:
                    pending = (seen, reset)
                    break
                states = watched.states(frame)
                for lane, p in pubs.items():
                    if fresh[lane]:
                        pub_game[lane] += 1
                        pubs[lane].status["stage"] = stage[lane].name
                        pubs[lane].status["players"][str(me_port[lane])]["name"] = f"learner step {it}"
                        pubs[lane].game_start(pub_game[lane], states[lane], None)
                    else:
                        p.frame(states[lane])
                if k % ROLL == 0:
                    snaps.append(L.Snapshot.take(me.step.cache))
                me.step.send(seen, reset)
                for br in others.values():
                    br.submit(frame)
                raw = np.zeros_like(inputs)
                rows, labels, logp = me.collect()
                raw["players"][me.lanes, me.ports - 1] = rows
                for spec, br in others.items():
                    raw["players"][opp_at[spec]] = br.collect()
                buf.labels[HIST + k], buf.logp[HIST + k] = labels, logp
                done = env.step(raw)
                np.copyto(inputs, raw)
                has_input[:] = True
                fresh[:] = False
                after = env.obs
                for lane in record:
                    record[lane][2].append(record[lane][1].frame(after[lane], inputs[lane]))
                u = columns.shaped(env.last, after, edges)
                R = u[me.lanes, me.ports - 1] - u[me.lanes, 2 - me.ports]
                buf.reward[HIST + k], buf.done[HIST + k] = R, done[me.lanes]
                total += R.sum()
                frames_total += lanes
                if not done.any():
                    continue
                restart = []
                for lane in np.flatnonzero(done):
                    ob = after[lane]
                    sl = _slots(ob)
                    mine, theirs = me_port[lane] - 1, 2 - me_port[lane]
                    margin = int(sl[mine]["stocks"]) - int(sl[theirs]["stocks"])
                    lead = margin or (float(sl[theirs]["percent"]) - float(sl[mine]["percent"]))
                    st = stats[group[lane]]
                    st["played"] += 1
                    st["won"] += 0.5 if lead == 0 else float(lead > 0)
                    st["margin"] += margin
                    if cast:
                        cell = matchups[f"{names[group[lane]]}:{'-'.join(pair[lane])}"]
                        cell[0] += 0.5 if lead == 0 else float(lead > 0)
                        cell[1] += 1
                    if lane in pubs:
                        finish_publish(lane, ob)
                    if lane in record:
                        name, enc, chunks = record.pop(lane)
                        chunks.append(enc.game_end())
                        from meleebot.rl.replays import write_slp
                        write_slp(run / "replays" / f"{time.strftime('%Y%m%dT%H%M%S')}-{name}.slp", b"".join(chunks),
                                  int(ob["frame_id"]))
                    game_no[lane], next_game = next_game, next_game + 1
                    stage[lane] = configure(lane)
                    edges[lane] = edge[stage[lane]]
                    restart.append(lane)
                env.reset(restart)
                fresh[restart], has_input[restart] = True, False
                if time.monotonic() - last_arm > a.replay_minutes * 60:
                    last_arm = time.monotonic()
                    # record the next game of each group's first restarting lane
                    for g in range(len(pool)):
                        cand = [x for x in restart if group[x] == g and x not in record]
                        if cand:
                            x = cand[0]
                            enc = Encoder(stage[x], [1, 2])
                            nm = f"step{it:05d}-{pair[x][0].lower()}-vs-{names[g].strip('@')}"
                            nm += f"-{pair[x][1].lower()}" if cast else ""
                            record[x] = (nm, enc, [enc.frame(env.obs[x], None)])
            collect_s = time.monotonic() - t0
            t1 = time.monotonic()
            m = learner.update(buf, snaps, it, 0 if delays else me.delay)
            update_s = time.monotonic() - t1
            buf.roll()
            it += 1
            seat_frames = a.frames * S
            line = dict(iter=it, frames=frames_total, fps=round(a.frames * lanes / collect_s),
                        collect_s=round(collect_s, 1), update_s=round(update_s, 1), time=time.time(),
                        delay=max(delays) if delays else me.delay,
                        reward_per_min=float(total / (seat_frames / 3600)),
                        kl=m.get("kl_ref", m.get("kl_ref_now", 0.0)),
                        played={names[g]: int(s["played"]) for g, s in stats.items()},
                        won={names[g]: float(s["won"]) for g, s in stats.items()},
                        margin={names[g]: float(s["margin"]) for g, s in stats.items()},
                        **{k: (round(v, 6) if isinstance(v, float) else v) for k, v in m.items()})
            if cast:
                line["matchups"] = dict(matchups)
                matchups = collections.defaultdict(lambda: [0.0, 0])
            if a.balance:
                line["lanes"] = {n: k for n, (_, k) in zip(names, pool)}
            judged = [g for g in stats if judges(pool[g][0])]
            if ladder and ladder.record(sum(stats[g]["won"] for g in judged), sum(stats[g]["played"] for g in judged)):
                line["advance"] = ladder.delay
            stats.clear()
            print(json.dumps(line), flush=True)
            log.write(json.dumps(line) + "\n")
            log.flush()
            if a.check:
                print(f"actor vs learner: mean |log p difference| {m.get('actor_logp_gap', float('nan')):.2e}")
                continue
            if it % a.save_every == 0 or it == a.steps:
                save(run, it, frames_total, model, value, learner, a.init, level=ladder.level if ladder else 0)
                for spec in past:  # copied into the recorded step's own weights
                    old = AutoModel.from_pretrained(draw_past(run, weights(a.init), luck), trust_remote_code=True)
                    others[spec].model.load_state_dict(old.state_dict())
                if a.balance and it < a.steps:
                    log.flush()
                    now = balanced(pool, names, [json.loads(x) for x in (run / "rl.jsonl").read_text().splitlines()])
                    if sum(abs(x - y) for (_, x), (_, y) in zip(now, pool)) >= 8:  # four lanes change opponent
                        again = True
                        break
    finally:
        for br in others.values():
            if hasattr(br, "close"):
                br.close()
        for p in pubs.values():
            p.close()
        env.close()
        log.close()
    if again:  # each opponent model is built for its lanes, so start over from the checkpoint
        os.execv(sys.executable, [sys.executable, "-m", "farm.rl", *sys.argv[1:]])


def save(run, it, frames, model, value, learner, init, level=0):
    import torch

    from .faynt import weights

    d = run / "ckpt" / f"step-{it:05d}"
    part = d.with_name(f".{d.name}.part")  # renamed when complete: farm.rl_eval loads whatever step-* it sees
    model.save_pretrained(part)
    for f in Path(weights(init)).glob("*.py"):
        shutil.copy2(f, part / f.name)
    if d.exists():
        shutil.rmtree(d)
    part.rename(d)
    tmp = run / "last.pt.tmp"
    torch.save(dict(model=model.state_dict(), value=value.state_dict(), opt_pi=[o.state_dict() for o in learner.opt_pi],
                    opt_v=learner.opt_v.state_dict(), it=it, frames=frames, level=level), tmp)
    os.replace(tmp, run / "last.pt")


if __name__ == "__main__":
    main()
