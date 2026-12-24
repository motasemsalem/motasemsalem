"""The bed under the voice in «صمّم وحدتك»: written here note by note, 120 bpm, D major, ten bars.

    python3 scripts/film/design_score.py     writes public/music/design/score.mp3
"""
import numpy as np
import trend_sound as T
from trend_sound import SR, lp, put, drum, room, write
from design_beats import B, AR, PLACED, DROP, LINE, END

L = B(END) + .3; T.N = N = int(L * SR); RNG = np.random.default_rng(9)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
ST = lambda x, p: (x, p)


def put(bus, y, at, gain):
    y, p = y if isinstance(y, tuple) else (y, 0)
    T.put(bus, y, at, gain, p)


def mallet(m, d=.9):
    t = np.arange(int(d * SR)) / SR; f = hz(m); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + .28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22) + .10 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 55)
    return x * np.minimum(1, t / .002)


def pad(ms, d):
    t = np.arange(int(d * SR)) / SR; x = sum(np.sin(2 * np.pi * hz(m) * (1 + c) * t + k) * (.5 if c else 1) + .22 * np.sin(4 * np.pi * hz(m) * t) for k, m in enumerate(ms) for c in (0, .0016, -.0016))
    return x / len(ms) * np.minimum(1, t / .35) * np.minimum(1, (d - t) / .45)


def bass(m, d):
    t = np.arange(int(d * SR)) / SR; f = hz(m); return np.tanh(1.4 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t))) * np.minimum(1, t / .006) * np.exp(-t * 2.4) * np.minimum(1, (d - t) / .03)


def clap():
    t = np.arange(int(.16 * SR)) / SR; x = RNG.normal(size=len(t)); x -= lp(x, 1100); return lp(x, 6500) * (np.exp(-t * 34) + .6 * np.exp(-np.abs(t - .011) * 300))


# two beats of rest where the phone comes up; the chords come home on the closing words
CH = [(50, (66, 69, 74, 76)), (47, (66, 69, 74, 78)), (43, (67, 71, 74, 78)), (45, (64, 69, 73, 76))]
PAT = (0, 2, 1, 3, 2, 1, 3, 2)


def score():
    d = np.zeros((N, 2)); dry = np.zeros((N, 2))
    for bar in range(int(END // 4)):
        r, c = (CH[bar % 4] if bar * 4 < LINE - 1 else ((43, CH[2][1]) if bar == 8 else (50, (66, 69, 74, 78)))); s = bar * 4; full = 2 <= bar and not (AR - 1 < s + 1 < PLACED)
        put(d, ST(pad([m - 12 for m in c], B(4) + .4), 0), B(s), .16)
        for k in range(8):
            at = s + k / 2
            if AR <= at < PLACED or at >= END - 2: continue
            put(d, ST(mallet(c[PAT[k]] + (12 if bar % 2 and k in (3, 6) else 0)), (-.35, .35)[k % 2]), B(at) + RNG.uniform(0, .006), .20 * (1 if k % 2 == 0 else .72))
        for k, q in ((0, 1.4), (1.5, .45), (2.5, 1.3)):
            if not AR <= s + k < PLACED and bar: put(dry, ST(bass(r - 12 if r > 45 else r, B(q)), 0), B(s + k), .20)
        if full:
            for k in (0, 2):
                if s + k < END - 3: put(dry, drum(120, 52, .32, .35, 5 + bar), B(s + k), .28)
            for k in (1, 3):
                if s + k < END - 3: put(d, ST(clap(), .1), B(s + k), .11)
    for m in (62, 69, 74, 78): put(d, ST(mallet(m, 2.2), (m - 70) / 20), B(END - 4), .22)
    x = room(d, .5) + dry; x = np.tanh(x * 1.3); n = int(1.2 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; return x * .7 / np.abs(x).max()


if __name__ == '__main__': write('score', score(), f'{T.ROOT}/public/music/design')
