"""Sound for the red trend film: a drum score written for its cuts, over real recordings of brick, tile and metal.

    python3 scripts/film/trend_sound.py     writes public/music/trend/{foley,score,fx}.mp3; fx is the effects alone, for a film that gets its own track later
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from sound import ROOT, SR, foley, write

L = 8.5; N = int(L * SR); RNG = np.random.default_rng(7)
BOOM, ONE, HOUSE, DROP, HIT, BREAK, WORD = 1.75, 2.0, 2.5, 4.05, 4.5, 5.5, 6.5
CUES = [(585634, 7.0, 7.08, 7.85, .10 + i * .085, -21 + i * .4, 1.5 + .05 * i, 200, 9000, -.4 + i * .11, .12) for i in range(7)] + [       # tiles
    (464567, 1.95, 2.02, 2.40, .92, -15, 1.5, 200, 9000, -.1, .15), (788643, 0, .10, .23, 1.33, -12, 1, 150, 9000, .1, .15),               # handle, switch
    (483409, 5.10, 5.20, 6.20, HIT, -7, .42, 30, 5000, 0, .35), (483409, 5.10, 5.20, 6.20, HIT + .02, -12, .7, 60, 8000, .2, .3),          # the block lands
] + [(676610, 2.35, 2.50, 3.45, HIT + .30 + i * .20, -20 + i * 2, .55 + .05 * i, 80, 7000, -.3 + .2 * i, .2) for i in range(4)] + [          # it cracks
    (483409, 5.10, 5.20, 6.20, BREAK + a, g, r, 40, 9000, p, .35) for a, g, r, p in ((0, -6, .5, 0), (.015, -10, .8, -.4), (.03, -10, .95, .4), (.07, -15, 1.2, -.2))
] + [(483409, 5.10, 5.20, 5.60, t, g, r, 60, 8000, p, .3) for t, g, r, p in ((6.95, -20, .8, -.5), (7.1, -18, .65, .4), (7.25, -21, .9, -.2), (7.42, -19, .7, .6), (7.7, -22, 1, -.6))]


def lp(x, f, kind='low', o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x)


def put(bus, y, at, gain=1., pan=0.):
    i = int(at * SR); y = y[:max(0, N - i)]; a = (pan + 1) * np.pi / 4; bus[i:i + len(y), 0] += y * gain * np.cos(a) * 1.414; bus[i:i + len(y), 1] += y * gain * np.sin(a) * 1.414


def drum(f0=120, f1=46, dur=1.1, slap=.35, seed=0):
    """A large skin drum: the pitch falls, two detuned heads, a short slap of noise."""
    t = np.arange(int(dur * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t * 26); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-t * 4.2) + .45 * np.sin(ph * 1.59) * np.exp(-t * 11) + .25 * np.sin(ph * 2.14) * np.exp(-t * 17)
    return np.tanh((y + lp(np.random.default_rng(seed).normal(0, 1, len(t)), 2600) * np.exp(-t * 75) * slap * 3) * 1.6)


def stick(dur=.12, f=1900, seed=0):
    t = np.arange(int(dur * SR)) / SR; return (lp(np.random.default_rng(seed).normal(0, 1, len(t)), [f * .6, f * 2.4], 'band') * 1.6 + .5 * np.sin(2 * np.pi * f * .5 * t)) * np.exp(-t * 60)


def brass(notes, dur, bright=1800, attack=.02, grow=0):
    t = np.arange(int(dur * SR)) / SR; y = np.zeros(len(t))
    for n in notes:
        f = 440 * 2 ** ((n - 69) / 12)
        for d in (-.004, 0, .0035): ph = f * (1 + d) * t + .0009 * f * np.sin(2 * np.pi * 5.1 * t) / 5; y += 2 * (ph % 1) - 1
    y /= len(notes) * 3; e = np.minimum(1, t / attack) * (np.exp(-t * (2.6 / dur)) if not grow else (t / dur) ** grow); lo, hi = lp(y, bright * .28, o=2), lp(y, bright, o=2); m = np.exp(-t * 5) if not grow else (t / dur) ** 2
    e[-400:] *= np.linspace(1, 0, 400); return (lo * (1 - m) + hi * m) * e


def score():
    dry, wet = np.zeros((N, 2)), np.zeros((N, 2))
    for i in range(int(BOOM / .125)): put(dry, stick(seed=i, f=1700 + 300 * (i % 4 == 0)), i * .125, .10 + .012 * i, -.5 + (i % 3) * .5)     # quick sticks under the macro cuts
    for t, g in ((0, .5), (.75, .55), (1.25, .6)): put(dry, drum(90, 44, .6, .2), t, g); put(wet, brass([38, 45], .45, 900), t, .22)
    for t, g, c in ((BOOM, 1, [26, 38, 45, 50]), (ONE, .85, [38, 45, 53]), (HOUSE, .95, [34, 46, 50, 58])):       # house, ONE, HOUSE
        put(dry, drum(130, 43, 1.2, .45, int(t * 9)), t + .10, g); put(wet, brass(c, .9, 2600), t + .08, .60 * g)
    for i, t in enumerate(np.arange(3.0, DROP, .25)): put(dry, drum(150, 62, .4, .5, i), t, .30 + .06 * (i % 2 == 0), .25 * (-1) ** i); put(dry, stick(seed=40 + i), t + .125, .12, -.3)
    put(wet, brass([34, 41, 46, 53], 1.0, 1500), 3.0, .38)
    put(dry, drum(150, 34, 1.6, .7, 3), HIT, 1.25); put(wet, brass([26, 27, 38], 1.0, 1300), HIT, .60)          # the block
    y = brass([50, 51, 57, 58, 63], BREAK - HIT - .20, 3800, .2, 1.6); t = np.arange(len(y)) / SR; put(wet, y * (.7 + .3 * np.sign(np.sin(2 * np.pi * 14 * t))), HIT + .12, .50)       # strain, bowed fast
    for i in range(7): put(dry, drum(120, 58, .25, .4, 60 + i), HIT + .5 + i * .0625, .18 + .05 * i)
    put(dry, drum(170, 32, 2.0, .9, 4), BREAK, 1.4); put(wet, brass([26, 38, 45, 50, 57], 1.6, 3400), BREAK, .75)            # it breaks
    t = np.arange(int(1.4 * SR)) / SR; put(dry, np.sin(2 * np.pi * 36.7 * t) * np.sin(np.pi * t / 1.4) ** .6, BREAK + .08, .30)
    for t in (5.98, 6.10): put(dry, drum(80, 44, .5, .08), t, .45)
    put(dry, drum(140, 37, 2.0, .6, 5), WORD + .08, 1.25); put(wet, brass([26, 38, 45, 50, 54, 62], 2.0, 3000), WORD + .06, .95); put(wet, brass([50, 57, 62, 66], 1.9, 2200, .25), WORD + .08, .30)        # «ثابت»: the chord turns major
    k = int(1.9 * SR); ir = RNG.normal(0, 1, (k, 2)) * np.exp(-np.arange(k) / SR * 3.6)[:, None]; ir = np.stack([lp(ir[:, c], 4200) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    rev = np.stack([fftconvolve(wet[:, c] + .30 * dry[:, c], ir[:, c])[:N] for c in (0, 1)], 1); x = dry * .8 + wet * .75 + rev * .55
    gate = np.ones(N); a, b = int((BREAK - .07) * SR), int(BREAK * SR); gate[a:b] = np.linspace(1, .05, b - a); x *= gate[:, None]         # a held breath before it goes
    x = np.tanh(lp(x.T, 28, 'high').T * .9); n = int(.35 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5
    return x * .8 / np.abs(x).max()


def room(x, amount, tail=1.6, tone=3800):
    k = int(tail * SR); ir = np.random.default_rng(3).normal(0, 1, (k, 2)) * np.exp(-np.arange(k) / SR * 4.5 / tail * 1.6)[:, None]; ir = np.stack([lp(ir[:, c], tone) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
    return x + amount * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)


def fx():
    """Weight for the picture, no notes: skin and stone thumps under the recordings."""
    d = np.zeros((N, 2))
    for t, f, g, dur in [(BOOM + .10, 60, .55, 1.0)] + [(ONE + .16 + k * .055, 78 - 4 * k, .34, .4) for k in range(3)] + [(HOUSE + .16 + k * .055, 84 - 4 * k, .28, .35) for k in range(5)] + [(HIT, 36, 1.0, 1.6), (BREAK, 33, 1.15, 2.0), (WORD + .14, 42, .7, 1.2)]: put(d, drum(f * 3, f, dur, .55, int(t * 50)), t, g)
    t = np.arange(int((BREAK - HIT) * SR)) / SR; g = np.zeros(len(t))      # the slab straining: stone grinding, closer and closer clicks
    for k in range(34): a = 1 - (1 - k / 34) ** 1.8; i = int(a * (len(t) - 2000)); n = 900; g[i:i + n] += RNG.normal(0, 1, n) * np.exp(-np.arange(n) / 130) * (.25 + .75 * k / 34)
    put(d, lp(g, [300, 5200], 'band') + .10 * lp(RNG.normal(0, 1, len(t)), [60, 260], 'band') * (t / t[-1]) ** 1.5 * 4, HIT, .42)
    x = room(foley(CUES, L) * 1.5 + d * .62, .5); x = np.tanh(x * 1.25); n = int(.25 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None]; return x * .82 / np.abs(x).max()


if __name__ == '__main__':
    out = f'{ROOT}/public/music/trend'; write('foley', foley(CUES, L), out); write('score', score(), out); write('fx', fx(), out)
