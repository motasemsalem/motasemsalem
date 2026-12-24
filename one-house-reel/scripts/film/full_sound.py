"""Effects for «من الأساس لآخر مسمار» (scripts/film/full.py), to sit under its track.

    python3 scripts/film/full_sound.py     writes public/music/full/fx.mp3
"""
import os
import numpy as np
import trend_sound as T
from trend_sound import SR, lp, put, drum, room, foley, write

BEAT = 60 / 109.8; B = lambda n: n * BEAT; L = B(52); T.N = N = int(L * SR); RNG = np.random.default_rng(3)
K = BEAT / .5                                      # the sample's seconds, slowed to the track
b, c = lambda n: B(17 + n), lambda n: B(27 + n)
BLOCK, TILE, HANDLE, SWITCH = (483409, 5.10, 5.20, 5.60), (585634, 7.0, 7.08, 7.85), (464567, 1.95, 2.02, 2.40), (788643, 0, .10, .23)
A = [(*q[:4], q[4] * K, *q[5:]) for q in T.CUES]
C = [(*BLOCK, b(n), -7, 1.15 - .1 * i, 90, 9000, 0, .25) for i, n in enumerate((.75, 1.5, 2.25))] \
    + [(*BLOCK, b(3) + .42 + (b(6.7) - b(3) - .3) * (i / 46) ** .8, -17 + 5 * i / 46, RNG.uniform(.8, 1.5), 90, 9000, RNG.uniform(-.7, .7), .3) for i in range(47)] \
    + [(*TILE, b(3) + .5 + (b(6.7) - b(3) - .3) * (i / 16), -19, RNG.uniform(.8, 1.3), 150, 9000, RNG.uniform(-.7, .7), .3) for i in range(17)] + [(*BLOCK, b(7), -5, .5, 40, 7000, 0, .35), (*TILE, b(7) + .03, -9, .8, 120, 9000, .2, .3), (*BLOCK, b(8), -7, .6, 45, 7000, 0, .35)] \
    + [(*BLOCK, c(.5), -7, .55, 40, 7000, 0, .35)] + [(*q, c(2 + i) - .02, g, r, 90, 9000, p, .25) for i, (q, g, r, p) in enumerate(((BLOCK, -8, .7, -.2), (BLOCK, -9, .85, .2), (HANDLE, -9, .9, -.2), (SWITCH, -7, .9, .2), (HANDLE, -9, .7, -.1), (BLOCK, -10, 1, .1), (TILE, -8, .9, 0)))] \
    + [(*BLOCK, c(12.4) + .17 + i * .028, -13, .7 + .06 * i, 60, 8000, (-.3, .3)[i % 2], .25) for i in range(6)] + [(*BLOCK, c(13), -3, .42, 30, 6000, 0, .4), (*TILE, c(13) + .02, -8, .7, 100, 9000, 0, .35), (*HANDLE, c(13) + .06, -10, .7, 90, 8000, 0, .3)]


def fx():
    d = np.zeros((N, 2)); full = T.N; T.N = int(8.5 * SR) + 1
    for t, f, g, dur in [(T.BOOM + .10, 60, .55, 1.0)] + [(T.ONE + .16 + k * .055, 78 - 4 * k, .34, .4) for k in range(3)] + [(T.HOUSE + .16 + k * .055, 84 - 4 * k, .28, .35) for k in range(5)] + [(T.HIT, 36, 1.0, 1.6), (T.BREAK, 33, 1.15, 2.0), (T.WORD + .14, 42, .7, 1.2)]:
        T.N = full; put(d, drum(f * 3, f, dur, .55, int(t * 50)), t * K, g)
    for i, n in enumerate((.75, 1.5, 2.25)): put(d, drum(170, 62 - 6 * i, .7, .4, i), b(n), .6)
    for t, f, g in [(b(3) + .1, 55, .5), (b(4.5) + .1, 60, .4), (b(5.8) + .1, 55, .4), (b(7), 40, 1.0), (b(8) + .06, 44, .8), (c(.5), 38, 1.0)] + [(c(2 + i), 66 - 3 * i, .5) for i in range(7)] + [(c(9.2), 48, .5), (c(13), 32, 1.35), (c(14) + .12, 50, .6), (c(16) + .12, 46, .7), (c(19) + .14, 48, .7), (c(20) + .14, 42, .8)]: put(d, drum(f * 3, f, 1.1, .45, int(t * 50) % 97), t, g)
    x = room(foley([q for q in A + C if q[4] < L - .3], L)[:N] * 1.6 + d * .6, .42); x = np.tanh(x * 1.2); n = int(.8 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None]; return x * .82 / np.abs(x).max()


if __name__ == '__main__':
    out = f'{T.ROOT}/public/music/full'; os.makedirs(out, exist_ok=True); write('fx', fx(), out)
