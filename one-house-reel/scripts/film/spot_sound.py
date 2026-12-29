"""Sound for the three «اكتشف الغلط» games: no voice; material recordings on the picture's beats and a score made for each (Stable Audio 3, 120 a minute).

    python3 scripts/film/spot_sound.py [kitchen|power|site]     writes public/music/spot-<film>/{foley,score}.mp3
"""
import sys
import numpy as np
from sound import ROOT, SR, SRC, foley, load, write

knock = lambda at, db=-13, sp=1, pan=0: (634138, 1.10, 1.20, 1.70, at, db, sp, 90, 8000, pan, .15)
thud = lambda at, db=-15, sp=1, pan=0: (829756, .35, .45, .90, at, db, sp, 60, 7000, pan, .15)
metal = lambda at, db=-18, sp=1, pan=0: (464567, 1.95, 2.02, 2.40, at, db, sp, 200, 9000, pan, .15)
slide = lambda at, db=-19, sp=1, pan=0: (585634, 7.0, 7.08, 7.85, at, db, sp, 120, 9000, pan, .12)
brick = lambda at, db=-14, sp=1, pan=0: (483409, 5.1, 5.2, 5.8, at, db, sp, 70, 8000, pan, .15)
trowel = lambda at, db=-19, sp=1, pan=0: (676610, 2.35, 2.5, 3.45, at, db, sp, 200, 9000, pan, .12)
switch = lambda at, db=-14, sp=1, pan=0: (788643, 0, .10, .23, at, db, sp, 150, 9000, pan, .12)
pencil = lambda at: (683424, .05, .12, .48, at, -21, 1, 250, 9000, 0, .08)
tick = lambda at, n: (414470, 1.56 + n % 5, 1.62 + n % 5, 1.80 + n % 5, at, -15 + .5 * n, 1, 700, 11000, .15 if n % 2 else -.15, .10)

L = [3 + 8 * i for i in range(3)]          # kitchen levels; each reveal 4 s later
Q = [8.5 * i for i in range(3)]            # electricity rounds; each explanation 4 s later
V = [8 + 3 * i for i in range(4)]          # site reveals
FILMS = {
    'kitchen': (30.5, [3, 7, 11, 15, 19, 23, 27], [
        *[tick(l + 1 + n, n) for l in L for n in range(3)], *[pencil(l + 4 + d) for l, d in zip(L, (.35, .65, .52))],
        (104002, .70, .75, 1.40, L[0] + 6.45, -15, .8, 40, 5000, -.3, .15), thud(L[0] + 7.35, -14, .9, -.3),
        *[metal(L[1] + 4 + u, -12 - i * 2, .8, 0) for i, u in enumerate((.55, 1.15, 1.65))], slide(L[1] + 6.75, -17, .9), thud(L[1] + 7.35, -17, 1.2),
        *[knock(L[2] + 4 + u, -10 - i, 1.05, .2) for i, u in enumerate((.40, .82, 1.24))], slide(L[2] + 6.8, -15, .85, .1), thud(L[2] + 7.45, -16, 1, .1),
    ]),
    'power': (28.5, [4, 8.5, 12.5, 17, 21, 25.5], [
        *[tick(q + n, n) for q in Q for n in range(3)], *[switch(q + 3, -9) for q in Q],
        trowel(4.85, -15, .9, -.2), trowel(5.45, -15, 1, .2), thud(4 + 2.75, -10, 1.5), thud(4 + 3.25, -9, 1.6),
        *[brick(12.5 + .95 + i * .22, -14 - i, 1.1 + .1 * i, .2 * (-1) ** i) for i in range(4)], switch(21 + 2.0, -13, .9),
    ]),
    'site': (24.5, [8, 11, 14, 17, 20], [
        *[tick(n, n) for n in range(8)], *[pencil(v + .32) for v in V],
        brick(V[0] + 1.62, -11, .9), brick(V[0] + 1.80, -13, 1.05, .2), thud(V[0] + 2.1, -11, .8),
        slide(V[1] + 1.4, -18, .8), thud(V[1] + 1.95, -10, 1.3), trowel(V[2] + 1.45, -14, 1.2, -.2), trowel(V[2] + 1.85, -15, 1.4, .3),
        metal(V[3] + 1.60, -12, .7), metal(V[3] + 1.78, -14, .85, .2), metal(V[3] + 1.94, -14, .95, -.2),
        (383714, 2.0, 2.02, 5.2, 20.05, -13, .55, 50, 3000, 0, .15), (383714, 2.4, 2.45, 3.9, 22.2, -15, .6, 50, 3000, 0, .15),
    ]),
}


def score(name, sec, cuts):
    """Starts where the score's strongest hits meet the film's cuts, on the beat."""
    x = load(f'{SRC}/spot-{name}.wav', 2)
    m, h = x.mean(1), 240
    X = np.log1p(100 * np.abs(np.array([np.fft.rfft(m[i:i + 1024] * np.hanning(1024)) for i in range(0, len(m) - 1024, h)])))
    on = np.maximum(np.diff(X, axis=0), 0).sum(1); on = on - np.convolve(on, np.ones(100) / 100, 'same')
    at = lambda t: on[max(0, int(t * SR / h) - 3):int(t * SR / h) + 3].max(initial=0)
    power = lambda a, b: np.sqrt((m[int(a * SR):int(b * SR)] ** 2).mean())
    best = max((sum(at(s + b * .5) for b in range(int(sec * 2))) / 4 + sum(at(s + c) for c in cuts) * 1.5 + 900 * (power(s + cuts[0], s + cuts[0] + 4) - power(s, s + cuts[0])) * (name == 'site'), s) for s in np.arange(0, len(m) / SR - sec - .3, .01))[1]
    print(name, 'starts', round(best, 2))
    y = x[int(best * SR):int((best + sec) * SR)].copy()
    n = int(.02 * SR); y[:n] *= np.linspace(0, 1, n)[:, None]
    n = int(.6 * SR); y[-n:] *= np.linspace(1, 0, n)[:, None]
    y *= 10 ** (-17.5 / 20) / np.sqrt((y ** 2).mean())
    return np.tanh(y / .55) * .55  # rare peaks rounded off


for name in sys.argv[1:] or FILMS:
    sec, cuts, cues = FILMS[name]
    out = f'{ROOT}/public/music/spot-{name}'
    write('foley', foley(cues, sec), out); write('score', score(name, sec, cuts), out)
