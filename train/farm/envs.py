"""The simulator over threads: one melee_sim batch per thread (independent batches may step at once, outside the GIL),
seen as one batch of lanes."""
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from .run import DATA

RING = 16  # frames a batch buffers: few, so that they stay in the CPU cache


class Envs:
    """`obs` [lanes]: the current gamestate rows; `step` plays a frame. Both frames of a transition stay readable."""

    def __init__(self, lanes, threads=1, ucf=True):
        import melee_sim as msl

        cuts = np.linspace(0, lanes, min(threads, lanes) + 1).astype(int)
        self.parts = [slice(a, b) for a, b in zip(cuts, cuts[1:])]
        self.envs = [msl.EnvBatch(batch_size=p.stop - p.start, length=RING, action_format="raw", data_dir=str(DATA),
                                  ucf_cardinals_1_0_enabled=ucf) for p in self.parts]
        self.obs, self.last = (np.zeros(lanes, self.envs[0].current_frame.dtype) for _ in range(2))
        self.input_dtype = self.envs[0].raw_action_view.dtype
        self.pool = ThreadPoolExecutor(len(self.parts))

    def _own(self, lanes):
        """(batch, its slice, the wanted lanes numbered within it) for every batch that holds any."""
        lanes = np.asarray(lanes)
        for env, p in zip(self.envs, self.parts):
            mine = lanes[(lanes >= p.start) & (lanes < p.stop)]
            if len(mine):
                yield env, p, mine - p.start

    def configure(self, lane, match):
        for env, _, own in self._own([lane]):
            env.configure_matches([match], env_ids=own.tolist())

    def reset(self, lanes):
        for env, p, own in self._own(lanes):
            env.reset_matches(own.tolist())
            self.obs[p][own] = env.current_frame[own]

    def step(self, raw):
        """Play one frame with raw input rows [lanes]; which lanes' games ended. `last` is the frame before."""
        self.obs, self.last = self.last, self.obs
        done = np.zeros(len(raw), bool)

        def play(env, p):
            if env.t >= env.length:
                env.reset_cursor()
            t = env.t
            env.raw_action_view[t][:] = raw[p]
            env.step()
            self.obs[p], done[p] = env.current_frame, env.terminal_view[t]["done"]

        list(self.pool.map(play, self.envs, self.parts))
        return done

    def close(self):
        self.pool.shutdown()
        for env in self.envs:
            env.close()
