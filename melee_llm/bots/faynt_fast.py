"""One live game's decisions of a Faynt model in NumPy, for the CPU: the released model's numbers without its overhead.

Same arithmetic as the weights' faynt_native.py (SlippiEncoder, CausalTransformer.step, AutoregressiveControllerHead)
for one game. Differences that do not change the result: the history is read in place instead of copied into time order
(RoPE is already in the keys), one-hot inputs pick a column, and weights read by the same vector are one matrix.
NumPy must run on one BLAS thread (server.py sets it).
"""
import numpy as np
import torch

PLAYER = ("percent", "facing", "x", "y", "action", "invulnerable", "character", "jumps_left", "shield_strength",
          "on_ground")
NEEDS = dict(residual_mode="full_attnres", qk_norm=True, use_learned_action=True, use_learned_character=True,
             use_character_action_joint=True, hybrid_embed=False, use_self_nana=True, use_items=True, use_item_sum=True,
             use_randall=True, use_controller_rnn=False, item_mlp_layers=2, component_depth=2)


def _np(t):
    return np.ascontiguousarray(t.detach().float().numpy())


def _softmax(x):
    e = np.exp(x - x.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def _clip(v):
    return min(max(v, -10.0), 10.0)


class FastPolicy:
    def __init__(self, model, seed=0):
        policy = model.policy
        self.c = c = policy.config
        self.codec, self.rng = policy.codec, np.random.default_rng(seed)
        self._encoder(policy.encoder, policy.backbone.input_projection)
        self._backbone(policy.backbone)
        self._head(policy.controller_head)
        self.reset()

    @staticmethod
    def fits(model):
        return all(getattr(model.policy.config, k) == v for k, v in NEEDS.items())

    def reset(self):
        self.frame = 0

    # game state -> the transformer's input

    def _encoder(self, e, projection):
        c, h = self.c, self.c.encoder_hidden_size
        self.sizes = e.ACTION_SIZE, e.CHARACTER_SIZE, e.JUMPS_SIZE, e.STAGE_SIZE
        self.item_sizes = e.ITEM_TYPE_INPUT_SIZE, e.ITEM_STATE_INPUT_SIZE, e.ITEM_TYPE_SIZE
        self.action, self.character = _np(e.action_embedding.weight), _np(e.character_embedding.weight)
        self.joint = _np(e.character_action_embedding.weight)
        first, _, second = e.item_mlp
        self.item1, self.item1_bias = _np(first.weight.T), _np(first.bias)
        self.item2, self.item2_bias = _np(second.weight), _np(second.bias)
        self.hidden = h
        player = 14 + 2 * h
        stage = 4 * player + 2  # the two Nanas have one more feature, "exists"
        self.extra = stage + e.STAGE_SIZE
        items = self.extra + 2 + 2 * c.use_fod_platforms
        name = items + h
        buttons = name + c.player_name_vocab_size * c.condition_on_player_name
        p = projection.weight
        dense = [*range(stage), *range(self.extra, name)]
        self.dense, self.width = _np(p[:, dense]), len(dense)
        columns = _np(p.T)
        self.stage_in, self.name_in = columns[stage:self.extra], columns[name:buttons]
        self.button_in = columns[buttons:buttons + self.codec.vocabulary_sizes[0]]
        self.stick_in = columns[buttons + self.codec.vocabulary_sizes[0]:]
        assert len(self.stick_in) == self.codec.vocabulary_sizes[1], "the encoder's layout is not the expected one"

    def _player(self, x, at, p, nana):
        percent, facing, px, py, action, invulnerable, character, jumps, shield, ground = (getattr(p, k) for k in PLAYER)
        actions, characters, jump_size, _ = self.sizes
        action, character, jumps, h = min(int(action), actions - 1), int(character), int(jumps), self.hidden
        if not (0 <= character < characters and 0 <= jumps < jump_size):
            raise ValueError(f"character {character} or jumps {jumps} is outside the model's vocabulary")
        x[at:at + 4] = _clip(int(percent) * 0.01), 1.0 if facing else -1.0, _clip(float(px) * 0.05), _clip(float(py) * 0.05)
        at += 4
        x[at:at + h] = self.action[action] + self.joint[character * actions + action]
        x[at + h] = bool(invulnerable)
        at += h + 1
        x[at:at + h] = self.character[character]
        at += h
        x[at + jumps] = 1.0
        at += jump_size
        x[at], x[at + 1] = _clip(float(shield) * 0.01), bool(ground)
        at += 2
        if nana:
            x[at] = bool(p.exists)
            at += 1
        return at

    def _items(self, items):
        types, states, type_size = self.item_sizes
        total = np.zeros(self.hidden, np.float32)
        for item in items:
            if not item.exists:
                continue
            kind, state = min(int(item.type), types), min(int(item.state), states)
            w, last = self.item1, 1 + type_size + states + 1
            h = (w[0] + w[1 + kind] + w[1 + type_size + state] + w[last] * np.float32(_clip(float(item.x) * 0.05))
                 + w[last + 1] * np.float32(_clip(float(item.y) * 0.05)) + self.item1_bias)
            total += self.item2 @ np.maximum(h, 0) + self.item2_bias
        return total

    def encode(self, game, previous, name):
        x = np.zeros(self.width, np.float32)
        at = 0
        for p in (game.p0, game.p1):
            at = self._player(x, self._player(x, at, p, False), p.nana, True)
        x[at:at + 2] = _clip(float(game.randall.x) * 0.05), _clip(float(game.randall.y) * 0.05)
        at += 2
        if self.c.use_fod_platforms:
            x[at:at + 2] = _clip(float(game.fod_platforms.left) * 0.05), _clip(float(game.fod_platforms.right) * 0.05)
            at += 2
        x[at:] = self._items(game.items)
        out = self.dense @ x + self.stage_in[int(game.stage)] + self.button_in[previous[0]] + self.stick_in[previous[1]]
        if name is not None and 0 <= name < len(self.name_in):
            out += self.name_in[name]
        return out

    # the transformer

    def _backbone(self, b):
        c = self.c
        self.eps, self.heads, self.kv, self.dim = np.float32(c.norm_eps), c.n_heads, c.n_kv_heads, c.head_dim
        self.inv_freq = _np(b.layers[0].attention.rope.inv_freq)
        self.layers = [self._layer(layer) for layer in b.layers]
        self.out, self.final = self._read(b.output_residual), _np(b.final_norm.weight)
        n, k = self.heads * self.dim, self.kv * self.dim
        self.split = n, n + k, n + 2 * k
        self.keys = np.zeros((c.n_layers, self.kv, c.context_length, self.dim), np.float32)
        self.values = np.zeros_like(self.keys)
        self.sources = np.zeros((2 * c.n_layers + 1, c.d_model), np.float32)
        self.normed = np.zeros_like(self.sources)

    @staticmethod
    def _read(residual):
        return _np(residual.routing_norm.weight * residual.depth_query)

    def _layer(self, layer):
        a, f = layer.attention, layer.feed_forward
        return (self._read(layer.attention_residual), self._read(layer.ffn_residual),
                # each norm's weight is folded into the matrices that read it
                _np(torch.cat([m.weight for m in (a.q_proj, a.k_proj, a.v_proj, a.attention_gate)])
                    * layer.attention_norm.weight),
                _np(a.q_norm.weight), _np(a.k_norm.weight), _np(a.output_projection.weight),
                _np(torch.cat([f.gate_projection.weight, f.up_projection.weight]) * layer.ffn_norm.weight),
                _np(f.down_projection.weight))

    def _norm(self, x):
        if x.ndim == 1:
            return x / np.sqrt(x @ x / np.float32(x.size) + self.eps)
        return x / np.sqrt(np.square(x).mean(-1, keepdims=True) + self.eps)

    def _push(self, i, x):
        self.sources[i], self.normed[i] = x, self._norm(x)

    def _mix(self, n, read):
        return _softmax(self.normed[:n] @ read) @ self.sources[:n]

    def backbone(self, projected):
        slot, n = self.frame % self.c.context_length, min(self.frame + 1, self.c.context_length)
        angle = np.float32(self.frame) * self.inv_freq
        cos, sin, half = np.tile(np.cos(angle), 2), np.tile(np.sin(angle), 2), self.dim // 2
        nq, nk, nv = self.split
        scale = np.float32(self.dim ** -0.5)

        def rope(x):
            return x * cos + np.concatenate((-x[..., half:], x[..., :half]), -1) * sin

        self._push(0, projected)
        for i, (read_a, read_f, qkvg, q_norm, k_norm, project, up, down) in enumerate(self.layers):
            h = qkvg @ self._norm(self._mix(2 * i + 1, read_a))
            q = rope(self._norm(h[:nq].reshape(self.heads, self.dim)) * q_norm).reshape(self.kv, -1, self.dim)
            self.keys[i, :, slot] = rope(self._norm(h[nq:nk].reshape(self.kv, self.dim)) * k_norm)
            self.values[i, :, slot] = h[nk:nv].reshape(self.kv, self.dim)
            read = np.concatenate([_softmax(q[g] @ self.keys[i, g, :n].T * scale) @ self.values[i, g, :n]
                                   for g in range(self.kv)])
            self._push(2 * i + 1, project @ (read.reshape(-1) / (1 + np.exp(-h[nv:]))))
            gate, value = np.split(up @ self._norm(self._mix(2 * i + 2, read_f)), 2)
            self._push(2 * i + 2, down @ (gate / (1 + np.exp(-gate)) * value))
        self.frame += 1
        return self._norm(self._mix(len(self.sources), self.out)) * self.final

    # the pad

    def _head(self, head):
        self.residual, self.residual_bias = _np(head.to_residual.weight), _np(head.to_residual.bias)
        self.components = []
        for name in self.codec.component_order:
            one, _, two, _, three = head.components[name].encoder
            decoder, r = head.components[name].decoder, self.c.controller_residual_size
            self.components.append((_np(one.weight[:, :r]), _np(one.weight[:, r:].T + one.bias), _np(two.weight),
                                    _np(two.bias), _np(three.weight), _np(three.bias), _np(decoder.weight.T + decoder.bias)))
        labels = type(self.codec.encode(self.codec.decode((torch.tensor([0]), torch.tensor([0])))))
        buttons, sticks = map(torch.arange, self.codec.vocabulary_sizes)
        b = self.codec.decode(labels(buttons, torch.zeros_like(buttons)))
        s = self.codec.decode(labels(torch.zeros_like(sticks), sticks))
        # what each label's pad looks like, and the label it is read back as
        self.button_pad, self.stick_pad = _np(b.as_packed_tensor())[:, 2:].tolist(), _np(s.as_packed_tensor())[:, :2].tolist()
        self.button_back, self.stick_back = self.codec.encode(b).buttons.tolist(), self.codec.encode(s).main_stick.tolist()

    def logits(self, k, residual, previous):
        one, one_in, two, two_bias, three, three_bias, _ = self.components[k]
        h = np.maximum(one @ residual + one_in[previous], 0)
        return three @ np.maximum(two @ h + two_bias, 0) + three_bias

    def sample(self, hidden, previous, temperature):
        residual, chosen = self.residual @ hidden + self.residual_bias, []
        for k in range(2):
            total = np.cumsum(_softmax(self.logits(k, residual, previous[k]).astype(np.float64) / temperature))
            pick = min(int(np.searchsorted(total, self.rng.random() * total[-1], "right")), len(total) - 1)
            chosen.append(pick)
            residual = residual + self.components[k][-1][pick]
        return chosen

    def label(self, controller):
        """The labels of any pad: main x/y, c x/y, shoulder, buttons."""
        labels = self.codec.encode(controller)
        return int(labels.buttons), int(labels.main_stick)

    def back(self, chosen):
        """The labels the model reads for the pad it chose."""
        return self.button_back[chosen[0]], self.stick_back[chosen[1]]

    def pad(self, chosen):
        """Main x/y, c x/y, shoulder, A B X Y Z L R D_UP."""
        return self.stick_pad[chosen[1]] + self.button_pad[chosen[0]]

    def step(self, game, previous, name, temperature=1.0):
        """The labels chosen after reading `game`, with `previous` the labels of the pad it holds."""
        return self.sample(self.backbone(self.encode(game, previous, name)), previous, temperature)
