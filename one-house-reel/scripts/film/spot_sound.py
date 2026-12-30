"""Sound for the six games («اكتشف الغلط» ×3, «صح ولا غلط؟», «خمّن المرحلة», «رتّب الخطوات»): the ElevenLabs voice line by line on its shot, material recordings on the picture's beats, and a score made for each (Stable Audio 3, 120 a minute).

    python3 scripts/film/spot_sound.py [kitchen|power|site|verdict|guess|order]     writes public/music/spot-<film>/{voice,foley,score}.mp3
"""
import subprocess, sys
import numpy as np
from sound import ROOT, SR, SRC, foley, load, write
from reel_sound import smooth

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
    'verdict': (28.5, [4, 8.5, 12.5, 17, 21, 25.5], [
        *[tick(q + 1 + n, n) for q in Q for n in range(3)], *[thud(q + 4, -9, .8) for q in Q],
        *[metal(1 + i, -13, .75, .1 * i) for i in range(3)], *[thud(1 + i, -16, 1.1) for i in range(3)],
        *[brick(4.52 + d, -8 - i, .8 + .15 * i, .25 * (-1) ** i) for i, d in enumerate((0, .10, .26, .45))], thud(4.85, -9, .7),
        *[metal(6.5 + .35 + .25 * i, -13, .75 + .04 * i, .1) for i in range(4)],
        (637495, 14.4, 14.6, 16.0, 12.75, -16, 1, 90, 8000, .1, .18), (637495, 14.4, 14.6, 16.0, 13.7, -19, .8, 90, 8000, -.1, .18), thud(15.0, -15, 1),
        *[brick(21.5 + d, -12 - i, 1.5 + .15 * i, .2 * (-1) ** i) for i, d in enumerate((0, .12, .3))], trowel(23.6, -17, 1),
    ]),
    'guess': (27, [4, 8, 12, 16, 20, 24], [
        *[tick(8 * i + 1 + n, n) for i in range(3) for n in range(3)], *[switch(8 * i + 4.4, -11) for i in range(3)],
        trowel(16.5, -20, .9), trowel(20.7, -17, .9, -.3), trowel(21.0, -17, 1, .1), trowel(21.3, -17, 1, .3), slide(21.6, -17, .8, -.1), slide(22.6, -18, .9, .1),
    ]),
    'order': (25.5, [2, 9, 12, 15, 18, 21], [
        slide(.05, -15, .9, -.2), knock(.72, -14, 1, .2), slide(.85, -16, 1, .2), knock(1.62, -14, 1.1, -.2),
        *[tick(2.75 + n, n) for n in range(6)], *[slide(9 + 3 * i, -17, .95 + .05 * i, (.2, -.2)[i % 2]) for i in range(4)],
        metal(9.45, -13, .8), knock(12.45, -14, 1), trowel(15.35, -16, 1.1), thud(18.45, -12, 1),
        *[slide(21.05 + .28 * i, -18, 1 + .05 * i, .2 * (-1) ** i) for i in range(4)], *[knock(21.85 + .28 * i, -13, 1 + .06 * i, .2 * (-1) ** i) for i in range(4)],
    ]),
}
# Each line of the take: where it starts and ends in the file (in its pauses), and the second of the film it is said at.
VOICE = {
    'kitchen': [(0, 2.95, .10), (2.95, 4.8, 3.10), (4.8, 6.7, 7.15), (6.7, 7.9, 9.55), (7.9, 10.2, 11.10), (10.2, 12.15, 15.15),
                (12.15, 13.85, 17.25), (13.85, 15.85, 19.10), (15.85, 17.95, 23.15), (17.95, 19.3, 25.55), (19.3, 22, 27.25)],
    'power': [(0, 2.45, .10), (2.45, 4.03, 4.10), (4.03, 5.69, 5.55), (5.69, 7.15, 7.10), (7.15, 7.98, 8.65), (7.98, 9.56, 12.55),
                (9.56, 10.93, 15.35), (10.93, 11.94, 17.10), (11.94, 13.3, 21.10), (13.3, 15.47, 22.85), (15.47, 17.92, 25.65)],
    'site': [(0, 3.95, .15), (3.95, 5.6, 8.05), (5.6, 7.15, 9.55), (7.15, 8.55, 11.10), (8.55, 9.34, 12.65), (9.34, 10.85, 14.10),
                (10.85, 12.02, 15.70), (12.02, 13.75, 17.05), (13.75, 14.9, 18.75), (14.9, 15.9, 20.15), (15.9, 18.48, 21.45)],
    'verdict': [(.2, 4.1, .10), (4.2, 6.32, 4.10), (6.32, 8.2, 6.55), (8.25, 10.8, 8.65), (11.1, 13.42, 12.55), (13.42, 15.5, 15.05),
                (15.55, 18.45, 17.10), (18.5, 21.54, 21.05), (21.54, 22.6, 24.15), (22.72, 24.8, 25.60)],
    'guess': [(.15, 3.75, .10), (3.82, 7.15, 4.40), (7.24, 9.3, 8.10), (9.34, 12.2, 12.35), (12.25, 13.9, 16.10), (13.95, 16.8, 20.35), (16.82, 19.2, 24.20)],
    'order': [(0, 6.2, .15), (6.24, 10.0, 9.02), (10.0, 12.2, 12.90), (12.24, 13.9, 16.00), (13.9, 16.0, 18.60), (16.0, 18.08, 22.90)],
}


def voice(name, sec):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/public/voiceover/spot-{name}/voice.mp3', '-af', 'highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x, out, end = np.frombuffer(raw, np.float32).astype(float), np.zeros(int(sec * SR)), 0
    for a, b, at in VOICE[name]:
        y = x[int(a * SR):int(b * SR)]
        loud = np.flatnonzero(np.abs(y) > .015); y = y[max(0, loud[0] - int(.05 * SR)):loud[-1] + int(.12 * SR)].copy()
        n = int(.012 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
        q = int(at * SR)
        print(f'  {at:5.2f}–{at + len(y) / SR:5.2f}', 'OVERLAPS' if q < end else ''); end = q + len(y)
        out[q:q + len(y)] += y[:len(out) - q]
    return np.repeat(out[:, None], 2, 1)


def under(x, v):
    """The score steps back 9 dB while somebody speaks."""
    w = SR // 100; n = len(x) // w
    talk = np.convolve(np.sqrt((v[:n * w, 0].reshape(n, w) ** 2).mean(1)) > .01, np.ones(31), 'same') > 0
    return x * np.interp(np.arange(len(x)) / w, np.arange(n), 10 ** (smooth(np.where(talk, -9., 0.), .3) / 20))[:, None]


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


def gas(sec):
    """Foam hissing out of the gun, then the torch: noise shaped by hand, louder when the camera is close."""
    rng, out = np.random.default_rng(5), np.zeros((int(sec * SR), 2))
    for a, b, lo, hi, db, deep in ((0, 8, 2600, 7500, -36, .25), (8, 16, 60, 900, -23, .45)):
        n = int((b - a) * SR); F = np.fft.rfftfreq(n, 1 / SR); t = np.arange(n) / SR
        shape = 1 / (1 + (lo / np.maximum(F, 1)) ** 4) / (1 + (F / hi) ** 3) / np.sqrt(np.maximum(F, 40) / 40)
        wob = 1 + deep * np.interp(t, np.arange(0, b - a + 1, .07), smooth(rng.normal(size=len(np.arange(0, b - a + 1, .07))), 1))
        for c in (0, 1):
            y = np.fft.irfft(np.fft.rfft(rng.normal(size=n)) * shape, n); y *= 10 ** (db / 20) / y.std() * wob * np.interp(t, [0, .08, 4, 5, b - a - .3, b - a], [0, 1, 1, .4, .4, 0])
            out[int(a * SR):int(a * SR) + n, c] += y
    return out


for name in sys.argv[1:] or FILMS:
    sec, cuts, cues = FILMS[name]
    out = f'{ROOT}/public/music/spot-{name}'
    v = voice(name, sec)
    write('voice', v, out); write('foley', foley(cues, sec) + (gas(sec) if name == 'guess' else 0), out); write('score', under(score(name, sec, cuts), v), out)
