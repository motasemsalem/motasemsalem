"""Effects only for «نفس البيت» (src/motion/SameHouse.tsx): each world sounds of what it is made of. The track is added later.

    python3 scripts/film/same_sound.py     writes public/music/same/fx.mp3
"""
import numpy as np
import trend_sound as T
from trend_sound import SR, lp, put, drum, room, foley, write

BEAT = .64                                          # keep with BEAT in SameHouse.tsx (15.36 frames)
B = lambda n: n * BEAT
BANDS, DRAW, FRAME, PIPES, DONE, GRID, END, OUT = (B(n) for n in (2, 5, 10, 16, 22, 28, 35, 41))
WIPE = B(1); T.N = N = int(OUT * SR); RNG = np.random.default_rng(11)
BLOCK, TILE, HANDLE, SWITCH, WATER = (483409, 5.10, 5.20, 5.60), (585634, 7.0, 7.08, 7.85), (464567, 1.95, 2.02, 2.40), (788643, 0, .10, .23), (383714, 2.0, 2.02)
CUES = [(*TILE, .30, -13, .8, 120, 9000, 0, .3)] \
    + [(*BLOCK, FRAME + .62 + j * .20 + k, g, r, 60, 8000, p, .25) for j in range(10) for k, g, r, p in ((0, -14, .75 + .05 * (j % 3), -.35), (.13, -17, .95, .3))] \
    + [(*WATER, 5.4, PIPES + .45, -15, .8, 100, 7000, -.4, .2), (*WATER, 4.6, PIPES + 1.5, -20, 1.2, 250, 10000, .1, .2)] \
    + [(*SWITCH, PIPES + t, -13, 1.1, 200, 9000, p, .15) for t, p in ((2.3, .3), (2.4, -.4), (2.6, -.1), (2.9, .3))] \
    + [(*HANDLE, DONE + 1.22 + i * .12, -13 - i, 1 + .1 * i, 150, 9000, -.3 + .2 * i, .2) for i in range(4)] + [(*SWITCH, DONE + 2.80, -8, 1, 150, 9000, .1, .25)] \
    + [(*TILE, GRID + BEAT * i, -11, (.9 + .1 * (i % 4)), 150, 9000, (-.4, .4)[i % 2], .2) for i in range(7)] + [(*BLOCK, END + B(1) + .12, -8, .5, 35, 6000, 0, .35), (*SWITCH, END + B(2) + .1, -12, .8, 120, 8000, 0, .3)]


def line(dur, left, seed=0, f=92):
    """The glowing line going by: mains hum swelling as it reaches the house, with small sparks, panned with it."""
    t = np.arange(int(dur * SR)) / SR; e = np.sin(np.pi * t / dur) ** 1.6; ph = 2 * np.pi * f * np.cumsum(1 + .10 * np.cos(np.pi * t / dur)) / SR
    y = np.tanh(2.2 * (np.sin(ph) + .5 * np.sin(2 * ph) + .32 * np.sin(5 * ph) + .2 * np.sin(9 * ph))) * .32; r = np.random.default_rng(seed); s = np.zeros(len(t))
    for k in r.uniform(.12, .88, 26): i = int(k * len(t)); m = min(700, len(t) - i); s[i:i + m] += r.normal(0, 1, m) * np.exp(-np.arange(m) / r.uniform(30, 160)) * r.uniform(.2, 1)
    y = (lp(y, 2400) + .8 * lp(s, [1500, 9000], 'band')) * e; a = (np.linspace(0, 1, len(t)) if left else np.linspace(1, 0, len(t))) * np.pi / 2; return np.stack([y * np.cos(a), y * np.sin(a)], 1)


def pencil(dur, seed):
    """One ruled stroke of a pencil on paper."""
    t = np.arange(int(dur * SR)) / SR; r = np.random.default_rng(seed); y = lp(r.normal(0, 1, len(t)), [1700, 6800], 'band') + .5 * lp(r.normal(0, 1, len(t)), [350, 900], 'band'); g = 1 + .6 * lp(r.normal(0, 1, len(t)), 45) / .03 * .5
    return y * np.clip(g, .1, 2.5) * np.minimum(1, t / .015) * np.minimum(1, (dur - t) / .04) * (.7 + .3 * np.sin(np.pi * t / dur))


def roller(dur):
    """A paint roller: soft wet noise that pulses as the sleeve turns."""
    t = np.arange(int(dur * SR)) / SR; return lp(RNG.normal(0, 1, len(t)), [500, 4200], 'band') * (.6 + .4 * np.sin(2 * np.pi * 7 * t) ** 2) * np.sin(np.pi * t / dur) ** .5


def fx():
    d = np.zeros((N, 2)); add = lambda y, at, g: d.__setitem__(slice(int(at * SR), int(at * SR) + len(y)), d[int(at * SR):int(at * SR) + len(y)] + y * g)
    for i in range(4): add(line(B(2), i % 2 == 0, i, (92, 110, 123, 138)[i]), BANDS + i * 5 / 24, .34)
    for i, c in enumerate((DRAW, FRAME, PIPES, DONE)): add(line(WIPE, i % 2 == 0, 9 + i, 92), c, .85); put(d, drum(120, 48, .9, .3, i), c + WIPE * .5, .50)
    for k, (t, n) in enumerate(((.25, .5), (.42, .75), (.72, .7), (1.05, .4), (1.30, .35), (1.50, .5), (1.70, .3), (1.92, .22), (2.05, .22), (2.18, .22))): put(d, pencil(n, k), DRAW + t, .30, -.5 + .11 * k)
    t = np.arange(int(3.2 * SR)) / SR; hum = np.tanh(1.8 * (np.sin(2 * np.pi * 50 * t) + .6 * np.sin(2 * np.pi * 100 * t) + .25 * np.sin(2 * np.pi * 300 * t))) * np.minimum(1, t / .5) * np.minimum(1, (3.2 - t) / .4); put(d, hum, PIPES + 1.6, .055)
    put(d, roller(1.5), DONE + .30, .34, -.2)
    for t, g, f in ((.02, .55, 60), (END, .8, 44), (END + B(1) + .10, 1.0, 38), (END + B(2) + .1, .5, 52)): put(d, drum(f * 3, f, 1.2, .4, int(t * 9)), t, g)
    for i in range(7): put(d, drum(150, 56 + 4 * (i % 4), .45, .5, 20 + i), GRID + BEAT * i, .5)
    x = room(foley(CUES, OUT)[:N] * 1.6 + d * .62, .40); x = np.tanh(x * 1.2); n = int(.6 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None]; return x * .82 / np.abs(x).max()


if __name__ == '__main__':
    out = T.ROOT / 'public/music/same' if hasattr(T.ROOT, 'joinpath') else f'{T.ROOT}/public/music/same'
    import os; os.makedirs(out, exist_ok=True); write('fx', fx(), out)
