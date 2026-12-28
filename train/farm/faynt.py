"""Faynt in the farm: one batched model step a frame for all the seats of one checkpoint, recorded as a CUDA graph.

Each seat reads what the live Faynt bot (melee_llm/bots/bot_faynt.py) reads on Dolphin: slippi-ai's Parser turns the
seat's GameState into a Game with itself as p0, and the chosen controller is pressed as the bot presses it.
Runs in the farm's own process (Faynt's venv).
"""
import dataclasses

import numpy as np
import torch

from melee_llm.bots.bot_faynt import controller_of, oldest_items  # noqa: E402  (after .common puts the repo on sys.path)

from .columns import BUTTONS, LAYOUT, ROWS, raw_rows, read
from .common import LIVE, Brain

WEIGHTS = LIVE / "vendor/Faynt-Tournament/weights"


def batched_cache(model):
    """Replace Faynt's cached attention, which loops over the batch in Python (two .item() syncs and a gather per
    row per layer), with one indexed write and a mask. Keys carry their RoPE positions and softmax attention does not
    depend on key order, so attending to the ring in slot order instead of chronological order is the same function
    up to float summation order. After a reset slots fill from 0, so the live slots are those below the length."""

    cls = type(model.policy.backbone.layers[0].attention)
    if getattr(cls, "_batched", False):
        return

    def forward_cached(self, normalized_inputs, positions, cache, valid_mask):
        queries, keys, values = self._project(normalized_inputs, positions)
        valid = valid_mask.to(device=cache.keys.device, dtype=torch.bool)
        rows = torch.arange(cache.batch_size, device=cache.keys.device)
        write = cache.write_position.long()
        layer_k, layer_v = cache.keys[self.layer_index], cache.values[self.layer_index]
        layer_k[rows, write] = torch.where(valid[:, None, None], keys[:, :, 0].to(layer_k.dtype), layer_k[rows, write])
        layer_v[rows, write] = torch.where(valid[:, None, None], values[:, :, 0].to(layer_v.dtype), layer_v[rows, write])
        lengths = torch.clamp(cache.valid_length + valid.long(), max=cache.capacity)
        key_valid = torch.arange(cache.capacity, device=cache.keys.device)[None] < lengths[:, None]
        mask = key_valid[:, None, None, :] & valid[:, None, None, None]
        head_output = self._sdpa(queries, layer_k.permute(0, 2, 1, 3).to(queries.dtype),
                                 layer_v.permute(0, 2, 1, 3).to(queries.dtype), attention_mask=mask, is_causal=False)
        head_output = torch.where(valid[:, None, None, None], head_output, 0.0)
        return self._apply_output_gate(head_output, normalized_inputs)

    cls.forward_cached, cls._batched = forward_cached, True


def _leaves(tree, path=()):
    """(path, tensor) for every tensor in a tensor_batch dataclass tree."""
    if dataclasses.is_dataclass(tree):
        for f in dataclasses.fields(tree):
            yield from _leaves(getattr(tree, f.name), (*path, f.name))
    else:
        yield path, tree


def _column(games, path):
    """One input field for every seat, from slippi-ai Games (self as p0), as a numpy array."""
    if path[0] == "items":
        return np.array([[getattr(getattr(g.items, f"item_{i}"), path[1]) for i in range(15)] for g in games])
    values = []
    for g in games:
        v = g
        for name in path:
            v = getattr(v, name)
        values.append(v)
    return np.array(values)


def matrix(games):
    """The inputs of slippi-ai Games (one per seat) as columns.read gives them."""
    out = np.zeros((ROWS, len(games)), np.float32)
    for path, rows in LAYOUT.items():
        out[rows] = np.atleast_2d(_column(games, path).T)
    return out


def pack(state):
    """A model's input tensors as one matrix [ROWS, batch] on the GPU."""
    leaves = dict(_leaves(state))
    return torch.cat([leaves[path].float().reshape(len(leaves[path]), -1).T for path in LAYOUT])


def unpack(feed, state):
    """Copy a matrix of inputs [ROWS, batch] on the GPU into a model's input tensors."""
    for path, tensor in _leaves(state):
        rows = feed[LAYOUT[path]]
        tensor.copy_(rows.T if tensor.dim() == 2 else rows[0])


def codes(name, batch):
    """The name code of each row: one for all, or one per row."""
    return None if name is None else torch.as_tensor(name, device="cuda").long().expand(batch).clone()


class GraphStep:
    """Faynt's batched step recorded once as a CUDA graph and replayed every frame.

    The model checks its inputs with Python-side reads of GPU tensors (`bool(x.any())`), which a graph cannot
    contain. A warm-up step runs those checks for real on valid inputs and records their answers; while recording
    the graph, tensor truth values replay those answers in order. Every such check guards a `raise` (and the cache
    reset is replaced by a masked one), so control flow does not depend on the data and the recorded graph is the
    model's arithmetic alone. The constant tables the codec builds with `torch.tensor` each step are likewise
    the warm-up's, kept alive for the graph. Sampling draws from the default CUDA generator, which graphs support.

    One upload and one download a frame: `send` queues a frame, `receive` waits for its pads, labels and logp."""

    def __init__(self, model, batch, temperature, seed=0, name=None):

        batched_cache(model)
        # on self: the graph reads this memory on every replay, and a local would be freed with `run`
        self.code = code = codes(name, batch)
        kv = type(model.init_cache(1, device="cuda"))
        if not getattr(kv, "_masked_reset", False):
            def reset_slots(self, reset_mask):
                reset = reset_mask.to(device=self.keys.device, dtype=torch.bool)
                # the old keys and values stay: at length 0 the mask hides them
                for t in (self.valid_length, self.write_position, self.next_position):
                    t.masked_fill_(reset, 0)
            kv.reset_slots, kv._masked_reset = reset_slots, True
        self.model, self.temperature = model, temperature
        example = model.example_inputs(batch, None, device="cuda")
        self.state = example["game_state_t"]
        assert {p for p, _ in _leaves(self.state)} == set(LAYOUT)
        self.staged = torch.zeros(ROWS + 1, batch).pin_memory()  # the inputs' rows, then the reset flags
        self.feed = torch.cat([pack(self.state), torch.zeros(1, batch, device="cuda")])
        self.cache = model.init_cache(batch, device="cuda")
        torch.cuda.manual_seed(seed)

        def run():
            with torch.inference_mode():
                unpack(self.feed, self.state)
                out = model.step(game_state_t=self.state, controller_t=self.state.p0.controller, cache=self.cache,
                                 reset_mask=self.feed[ROWS] != 0, temperature=temperature, player_name=code)
            self.button_logits = out.logits["buttons"]
            # what RL needs from the actor: the sampled categories and their log-probability
            buttons, stick = out.labels.buttons.long(), out.labels.main_stick.long()
            logp = (torch.log_softmax(out.logits["buttons"].float(), -1).gather(-1, buttons[:, None])[:, 0]
                    + torch.log_softmax(out.logits["main_stick"].float(), -1).gather(-1, stick[:, None])[:, 0])
            pads = out.controller.as_packed_tensor().reshape(batch, -1).float()
            return torch.cat([pads, buttons[:, None].float(), stick[:, None].float(), logp[:, None]], -1)

        truth, build, answers, constants = torch.Tensor.__bool__, torch.tensor, [], []

        def recording_truth(t):
            answers.append(truth(t))
            return answers[-1]

        def recording_build(*args, **kwargs):
            constants.append(build(*args, **kwargs))
            return constants[-1]

        self.stream = side = torch.cuda.Stream()  # its own, so that several models' steps overlap on the GPU
        side.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(side):
            run()
            torch.Tensor.__bool__, torch.tensor = recording_truth, recording_build
            try:
                run()
            finally:
                torch.Tensor.__bool__, torch.tensor = truth, build
        torch.cuda.current_stream().wait_stream(side)
        replay_truth, replay_build = iter(answers), iter(constants)
        self.constants = constants  # the graph reads them: keep them alive
        self.graph = torch.cuda.CUDAGraph()
        torch.Tensor.__bool__ = lambda t: next(replay_truth)
        torch.tensor = lambda *args, **kwargs: next(replay_build)
        try:
            with torch.cuda.graph(self.graph, stream=side):
                self.out = run()
        finally:
            torch.Tensor.__bool__, torch.tensor = truth, build
        if next(replay_truth, None) is not None or next(replay_build, None) is not None:
            raise RuntimeError("the recorded step took a different path from the warm-up step")
        self.back, self.ready = torch.zeros_like(self.out, device="cpu").pin_memory(), torch.cuda.Event()
        self.fresh = True  # the warm-up wrote history: the first real frame restarts every row

    def send(self, inputs, reset):
        """Queue one frame: `inputs` [ROWS, batch] of columns.read; rows with `reset` start a new game."""
        staged = self.staged.numpy()
        staged[:ROWS], staged[ROWS] = inputs, np.asarray(reset, dtype=bool) | self.fresh
        self.fresh = False
        self.stream.wait_stream(torch.cuda.current_stream())  # weights may have just changed there
        with torch.cuda.stream(self.stream):
            self.feed.copy_(self.staged, non_blocking=True)
            self.graph.replay()
            self.back.copy_(self.out, non_blocking=True)
            self.ready.record()

    def receive(self):
        """(pads [batch, 13]: main x/y, c x/y, shoulder, A B X Y Z L R D_UP; labels [batch, 2]; logp [batch])."""
        self.ready.synchronize()
        out = self.back.numpy()
        return out[:, :-3].copy(), out[:, -3:-1].astype(np.int64), out[:, -1].copy()

    def __call__(self, inputs, reset):
        self.send(inputs, reset)
        return self.receive()[0]


class EagerStep:
    """The same step without a graph: for checking GraphStep, and a fallback if capture fails."""

    def __init__(self, model, batch, temperature, seed=0, name=None):

        batched_cache(model)
        self.model, self.temperature = model, temperature
        self.code = codes(name, batch)
        self.state = model.example_inputs(batch, None, device="cuda")["game_state_t"]
        self.cache = model.init_cache(batch, device="cuda")
        self.generator = torch.Generator(device="cuda").manual_seed(seed)

    def __call__(self, inputs, reset):
        unpack(torch.from_numpy(inputs).cuda(), self.state)
        with torch.inference_mode():
            out = self.model.step(game_state_t=self.state, controller_t=self.state.p0.controller, cache=self.cache,
                                  reset_mask=torch.as_tensor(np.asarray(reset, dtype=bool)).cuda(),
                                  temperature=self.temperature, generator=self.generator, player_name=self.code)
        return out.controller.as_packed_tensor().reshape(len(reset), -1).float().cpu().numpy()


def press(controller, c):
    import melee

    B = melee.enums.Button
    controller.tilt_analog(B.BUTTON_MAIN, c[0], c[1])
    controller.tilt_analog(B.BUTTON_C, c[2], c[3])
    controller.press_shoulder(B.BUTTON_L, c[4])
    for name, v in zip(BUTTONS, c[5:]):
        (controller.press_button if v > 0.5 else controller.release_button)(B[f"BUTTON_{name}"])



def weights(variant):
    """A released variant (`10M-Arena`) or a checkpoint directory (an absolute path)."""
    return variant if variant.startswith("/") else str(WEIGHTS / f"Faynt-{variant or '10M-Arena'}")


NEUTRAL = np.array([0.5, 0.5, 0.5, 0.5, 0.0] + [0.0] * len(BUTTONS), np.float32)


class FayntBrain(Brain):
    """One Faynt checkpoint playing all its seats (spec `faynt:VARIANT[,temperature=T][,delay=N]`, VARIANT a released
    name such as 10M-Arena or a checkpoint directory). With delay N, the pad chosen after reading frame F is applied
    on frame F + 1 + N, as on stomped.dev at lead N + 1; the model is unaware of it. With own=1 the model reads its
    own last pad as its controller instead of the one the game applied (N frames older). Our own models (train/own)
    also take name=CODE, the name code of the delay they are told (A+B+C: dealt over the seats), and items=4, the item
    limit of their data."""

    def __init__(self, spec, seats, seed=0, check=False, graph=True):
        from transformers import AutoModel

        super().__init__(seats, check)
        variant, *options = spec.partition(":")[2].split(",")
        o = dict(x.split("=", 1) for x in options)
        self.model = AutoModel.from_pretrained(weights(variant), trust_remote_code=True).eval().cuda()
        temperature = float(o.get("temperature", 1.0))
        name = np.resize([int(x) for x in o["name"].split("+")], len(self.seats)) if "name" in o else None
        self.step = (GraphStep if graph else EagerStep)(self.model, len(self.seats), temperature, seed, name)
        self.items = int(o.get("items", 0))
        self.held, self.moved, self.pressed = np.tile(NEUTRAL[:2], (len(self.seats), 1)), 0, 0  # main stick changes
        self.parsers = [None] * len(self.seats)  # with check, which reads as the live bot does
        self.lanes, self.ports = (np.array(x) for x in zip(*self.seats))
        self.delay = int(o.get("delay", 0))
        self.queued = np.tile(NEUTRAL, (len(self.seats), self.delay + 1, 1))  # [seat, delay + 1, pad], oldest first
        self.own = o.get("own") == "1"

    def reader(self, port):
        from slippi_db.parse_libmelee import Parser

        return Parser(ports=(port, 3 - port)).get_game

    def submit(self, frame):
        """Queue this frame on the GPU; `collect` returns its raw input rows."""
        self.frame = frame
        if self.checker is None and isinstance(self.step, GraphStep):
            reset = frame.fresh[self.lanes]
            self.queued[reset] = NEUTRAL
            self.step.send(read(frame.obs, frame.inputs, frame.has_input, self.lanes, self.ports, self.items,
                                self.queued[:, -1] if self.own else None), reset)

    def collect(self):
        if self.checker is not None or not isinstance(self.step, GraphStep):
            return self.act(self.frame)
        self.queued = np.concatenate([self.queued[:, 1:], self.step.receive()[0][:, None]], axis=1)
        now, live = self.queued[:, 0], self.frame.active[self.lanes]
        self.pressed += int(live.sum())
        self.moved += int((live & (now[:, :2] != self.held).any(1)).sum())
        self.held[live] = now[live, :2]
        return raw_rows(now, self.rows)

    def decide(self, states, frame):
        reset = np.zeros(len(self.seats), bool)
        for i, (lane, port) in enumerate(self.seats):
            if lane not in states:
                continue  # finished: the batch keeps its last frame
            if frame.fresh[lane] or self.parsers[i] is None:
                self.parsers[i], reset[i] = self.reader(port), True
            game = self.parsers[i](states[lane])
            if self.own:
                game = game._replace(p0=game.p0._replace(controller=controller_of(NEUTRAL if reset[i] else self.queued[i, -1])))
            if self.items:
                game = oldest_items(game, states[lane], self.items)
            self.last_read[i] = game
        actions = self.step(matrix(self.last_read), reset)
        self.queued[reset] = NEUTRAL
        self.queued = np.concatenate([self.queued[:, 1:], actions[:, None]], axis=1)
        for i, (lane, _) in enumerate(self.seats):
            if lane in states:
                press(self.controllers[i], self.queued[i, 0])
                self.pressed += 1
                self.moved += bool((self.queued[i, 0, :2] != self.held[i]).any())
                self.held[i] = self.queued[i, 0, :2]
