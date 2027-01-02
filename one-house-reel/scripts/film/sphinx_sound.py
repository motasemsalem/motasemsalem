"""Sound for «أبو الهول مناخيره اتكسرت إزاي؟»: the voice take with its pauses stretched to the picture, material sounds, a score that stops dead when the nose goes.

    python3 scripts/film/sphinx_sound.py      writes public/music/sphinx/{voice,foley,score}.mp3
"""
import os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from sound import ROOT, SR, SRC, foley, load, write

OUT, LEN = f'{ROOT}/public/music/sphinx', 28.75
HIT, MG, FIT, CTA = 192 / 24, 298 / 24, 472 / 24, 589 / 24
TAKE = [(0, 7.55, .20), (8.70, 11.25, .81), (11.60, 20.85, .86), (21.15, 25.12, .78)]      # from, to (in the take, always inside a pause), shift
GROOVE = float(os.environ.get('GROOVE', 16.70))        # second of the score's file where the groove starts

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/public/voiceover/sphinx/voice.mp3', '-af', 'highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x, v = np.frombuffer(raw, np.float32).astype(float), np.zeros(int(LEN * SR))
for a, b, s in TAKE:
    y = x[int(a * SR):int(b * SR)].copy(); n = int(.02 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); k = int((a + s) * SR); y = y[:len(v) - k]; v[k:k + len(y)] += y

BRICK = (483409, 5.10, 5.20, 6.20); rnd = np.random.default_rng(3); land = 65 / 24 + .62
cues = [(125958, .30, .42, 1.0, land, -9, .55, 35, 3000, 0, .35), (321477, 0, .02, .9, land, -11, .5, 35, 3500, .1, .3), (*BRICK, land + .05, -15, .6, 50, 5000, -.2, .25),
        (464567, 1.95, 2.02, 2.40, HIT - 1.05, -17, .8, 90, 7000, -.3, .2),
        (452206, 4.80, 4.95, 5.25, HIT, -4, .8, 40, 6500, -.1, .3), (125958, .30, .42, 1.0, HIT, -8, .7, 35, 4000, 0, .35), *[(*BRICK, HIT + .02 + i * .05, -7 - i * 1.5, .62 + .16 * i, 60, 9000, (-.3, .3, 0, .2)[i], .3) for i in range(4)],
        *[(*BRICK, HIT + .55 + i * .13 + rnd.uniform(0, .06), -17 - i * 1.1, rnd.uniform(1.0, 1.7), 150, 10000, rnd.uniform(-.5, .5), .25) for i in range(9)],
        *[(704862, 3.40, 3.50, 3.75, MG + t / 24, d, 1, 90, 8000, p, .1) for t, d, p in ((13, -22, -.2), (29, -22, .2), (66, -15, 0), (90, -15, -.1), (102, -15, -.1), (110, -15, .1), (119, -15, .2), (142, -15, -.3))],
        (464567, 1.95, 2.02, 2.40, MG + 143 / 24, -18, 1, 90, 8000, -.1, .15), (125958, .30, .42, 1.0, FIT + .52, -17, .85, 50, 5000, 0, .2), (704862, 3.40, 3.50, 3.75, CTA + 43 / 24, -13, 1, 90, 8000, .1, .1)]
f = foley(cues, LEN)
w = sosfilt(butter(2, [120, 900], 'band', fs=SR, output='sos'), np.random.default_rng(1).normal(size=(len(f), 2)), axis=0); t = np.arange(len(f)) / SR      # the wind on the plateau, only while we are there
gate = np.clip(np.minimum(t / .4, (MG - t) / .3), 0, 1) + np.clip(np.minimum((t - FIT) / .2, (CTA - t) / .2), 0, 1); f += w / np.abs(w).max() * 10 ** (-29 / 20) * (gate * (.6 + .4 * np.sin(t * 1.3) * np.sin(t * .47 + 1)))[:, None]
write('voice', np.repeat(v[:, None], 2, 1), OUT); write('foley', f, OUT)

p = f'{SRC}/sphinx.wav'
if os.path.exists(p):
    m = load(p, 2); m /= np.sqrt((m ** 2).mean()); s = np.zeros((len(v), 2)); n = int(HIT * SR); s[:n] = m[:n]; s[n - 240:n] *= np.linspace(1, 0, 240)[:, None]
    k = int(MG * SR); a = int(GROOVE * SR); q = m[a:a + len(s) - k].copy(); e = int(.9 * SR); q[-e:] *= np.linspace(1, 0, e)[:, None]; s[k:k + len(q)] = q
    env = np.sqrt(np.convolve(v ** 2, np.ones(int(.25 * SR)) / int(.25 * SR), 'same')); duck = np.clip(env / .05, 0, 1); duck = np.convolve(duck, np.ones(int(.2 * SR)) / int(.2 * SR), 'same')
    write('score', s * (10 ** ((-21 - 6 * duck) / 20))[:, None], OUT)
