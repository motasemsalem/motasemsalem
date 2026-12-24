"""Effects only for «صمّم وحدتك» (src/motion/DesignUnit.tsx). The track is added later.

    python3 scripts/film/design_sound.py     writes public/music/design/fx.mp3
"""
import os
import numpy as np
import trend_sound as T
from trend_sound import SR, lp, put, drum, room, foley, write
from design_beats import *

T.N = N = int(B(END) * SR); RNG = np.random.default_rng(5)
BLOCK, TILE, HANDLE, SWITCH = (483409, 5.10, 5.20, 5.60), (585634, 7.0, 7.08, 7.85), (464567, 1.95, 2.02, 2.40), (788643, 0, .10, .23)
CUES = [(*SWITCH, B(s) - .10, -14, 1.3, 200, 9000, .2, .15) for s in STYLES] + [(*HANDLE, B(s) + .28, -11, r, 90, 8000, 0, .25) for s, r in zip((STYLES[0], STYLES[2], STYLES[3]), (.8, .65, .9))] + [(*TILE, B(s) + .28, -12, r, 120, 9000, 0, .25) for s, r in zip((STYLES[1], STYLES[4]), (.9, .7))] \
    + [(*BLOCK, B(s), -15 + 2 * i, 1.1 - .15 * i, 70, 7000, 0, .25) for i, s in enumerate(SIZES)] + [(*HANDLE, B(OPEN + .5 * j) + .36, -13, .75, 90, 7000, (-.2, .2)[j], .2) for j in (0, 1)] + [(*HANDLE, B(SHUT + .25 * j) + .27, -9, .6, 60, 6000, (-.2, .2)[j], .25) for j in (0, 1)] \
    + [(*SWITCH, B(PLACED + .6) - .1, -10, 1.2, 150, 9000, 0, .15), (*BLOCK, B(DROP) + .14, -8, .7, 45, 7000, 0, .35), (*TILE, B(DROP) + .17, -14, .6, 120, 8000, 0, .3)] + [(*SWITCH, B(s), -11, 1.1 + .1 * i, 150, 9000, 0, .15) for i, s in enumerate(SWAPS)] + [(*HANDLE, B(s) + .03, -13, .8, 90, 8000, 0, .2) for s in SWAPS] + [(*SWITCH, B(LINE + 2), -12, .8, 120, 8000, 0, .3)]


def air(dur, f0=260, f1=900):
    """Something heavy turning close by: low moving air, no whistle."""
    t = np.arange(int(dur * SR)) / SR; e = np.sin(np.pi * t / dur) ** 2; n = RNG.normal(0, 1, len(t)); return (lp(n, [f0 * .5, f0 * 2], 'band') * (1 - e) + lp(n, [f1 * .4, f1 * 1.6], 'band') * e) * e


def slide(dur):
    """A drawer on its runners."""
    t = np.arange(int(dur * SR)) / SR; return lp(RNG.normal(0, 1, len(t)), [220, 1900], 'band') * (.75 + .25 * np.sin(2 * np.pi * 34 * t)) * np.sin(np.pi * np.minimum(1, t / dur)) ** .7


def fx():
    d = np.zeros((N, 2))
    for i, s in enumerate(STYLES): put(d, air(.56), B(s) - .12, .62, (-.3, .3)[i % 2]); put(d, drum(140, 50, .8, .3, i), B(s) + .30, .42)
    for i, s in enumerate(SIZES): put(d, drum(150, 64 - 7 * i, .7, .4, 30 + i), B(s), .5)
    for j in (0, 1): put(d, slide(.40), B(OPEN + .5 * j), .5, (-.2, .2)[j]); put(d, slide(.27), B(SHUT + .25 * j), .5, (-.2, .2)[j])
    put(d, air(.55, 180, 500), B(AR) + .05, .5); t = np.arange(int(.68 * SR)) / SR
    for k in range(4): y = np.sin(2 * np.pi * (1180 + 120 * k) * t[:3600]) * np.exp(-t[:3600] * 42); put(d, y, B(PLACED + .6) + .1 + k * .15, .10, -.4 + .27 * k)            # looking for the wall
    put(d, drum(160, 40, 1.4, .5, 9), B(DROP) + .14, .95)
    for i, s in enumerate(SWAPS): put(d, drum(140, 58, .5, .3, 40 + i), B(s), .42)
    put(d, air(1.0, 120, 420), B(31.8) - .1, .8); put(d, drum(120, 38, 1.6, .4, 8), B(LINE), .9); put(d, drum(120, 50, 1.0, .3, 7), B(LINE + 1), .5); put(d, drum(120, 46, 1.2, .3, 6), B(LINE + 2), .5)
    x = room(foley(CUES, B(END))[:N] * 1.6 + d * .62, .36); x = np.tanh(x * 1.2); n = int(.8 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None]; return x * .82 / np.abs(x).max()


if __name__ == '__main__':
    out = f'{T.ROOT}/public/music/design'; os.makedirs(out, exist_ok=True); write('fx', fx(), out)
