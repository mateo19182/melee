"""One live game's transformer step on the CPU, several times faster than the released backbone's.

Same arithmetic as `CausalTransformer.step` in the weights' faynt_native.py for one game. The release copies each
layer's whole history into time order every frame; attention does not depend on the order (RoPE is already in the keys),
so this reads the ring in place.
"""
import torch
import torch.nn.functional as F


class FastBackbone:
    def __init__(self, backbone):
        c = backbone.config
        self.c, self.eps = c, c.norm_eps
        self.heads, self.kv, self.dim = c.n_heads, c.n_kv_heads, c.head_dim
        self.project = backbone.input_projection.weight.detach()
        self.inv_freq = backbone.layers[0].attention.rope.inv_freq
        self.layers = [self._layer(layer) for layer in backbone.layers]
        self.out = self._read(backbone.output_residual)
        self.final = backbone.final_norm.weight.detach()
        n, k = self.heads * self.dim, self.kv * self.dim
        self.split = (n, k, k, n)
        self.keys = torch.zeros(c.n_layers, self.kv, c.context_length, self.dim)
        self.values = torch.zeros_like(self.keys)
        self.sources = torch.zeros(2 * c.n_layers + 1, c.d_model)
        self.normed = torch.zeros_like(self.sources)
        self.reset()

    @staticmethod
    def fits(backbone):
        return backbone.config.residual_mode == "full_attnres" and backbone.config.qk_norm

    @staticmethod
    def _read(residual):
        return (residual.routing_norm.weight * residual.depth_query).detach()

    def _layer(self, layer):
        a, f = layer.attention, layer.feed_forward
        attention_norm, ffn_norm = layer.attention_norm.weight.detach(), layer.ffn_norm.weight.detach()
        return (self._read(layer.attention_residual), self._read(layer.ffn_residual),
                # each norm's weight is folded into the matrices that read it
                torch.cat([m.weight for m in (a.q_proj, a.k_proj, a.v_proj, a.attention_gate)]).detach() * attention_norm,
                a.q_norm.weight.detach(), a.k_norm.weight.detach(), a.output_projection.weight.detach(),
                torch.cat([f.gate_projection.weight, f.up_projection.weight]).detach() * ffn_norm,
                f.down_projection.weight.detach())

    def reset(self):
        self.frame = 0

    def _norm(self, x):
        return x * torch.rsqrt(x.square().mean(-1, keepdim=True) + self.eps)

    def _push(self, i, x):
        self.sources[i] = x
        self.normed[i] = self._norm(x)

    def _mix(self, n, read):
        return torch.softmax(self.normed[:n] @ read, 0) @ self.sources[:n]

    def step(self, encoded):
        """[1, input_dim] -> [1, d_model]."""
        slot, n = self.frame % self.c.context_length, min(self.frame + 1, self.c.context_length)
        angle = self.frame * self.inv_freq
        cos, sin = angle.cos().repeat(2), angle.sin().repeat(2)
        half = self.dim // 2

        def rope(x):
            return x * cos + torch.cat((-x[..., half:], x[..., :half]), -1) * sin

        self._push(0, self.project @ encoded[0])
        for i, (read_a, read_f, qkvg, q_norm, k_norm, project, up, down) in enumerate(self.layers):
            q, k, v, gate = (qkvg @ self._norm(self._mix(2 * i + 1, read_a))).split(self.split)
            q = rope(self._norm(q.view(self.heads, self.dim)) * q_norm).view(self.kv, -1, self.dim)
            self.keys[i, :, slot] = rope(self._norm(k.view(self.kv, self.dim)) * k_norm)
            self.values[i, :, slot] = v.view(self.kv, self.dim)
            score = torch.softmax(q @ self.keys[i, :, :n].transpose(1, 2) * self.dim ** -0.5, -1)
            self._push(2 * i + 1, project @ ((score @ self.values[i, :, :n]).reshape(-1) * gate.sigmoid()))
            gate, value = (up @ self._norm(self._mix(2 * i + 2, read_f))).chunk(2)
            self._push(2 * i + 2, down @ (F.silu(gate) * value))
        self.frame += 1
        return (self._norm(self._mix(len(self.sources), self.out)) * self.final)[None]
