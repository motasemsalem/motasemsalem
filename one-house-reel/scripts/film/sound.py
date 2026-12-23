"""The film's own sound: recorded material sounds on the animation's beats, and a score made for this cut.

    python3 scripts/film/sound.py      writes public/music/one-house-film/{foley,oud,piano}.mp3

Sources sit in assets/film-sound/. The recordings are Creative Commons 0 from freesound.org (the number is the sound id).
The two scores were generated for this film with Stable Audio 3 from written briefs, so they are not library tracks.
"""
import glob, os, subprocess
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC, OUT = f'{ROOT}/assets/film-sound', f'{ROOT}/public/music/one-house-film'
SR, LEN = 48000, 37.5
rng = np.random.default_rng(4)


def load(path, ch):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)


# id, from, hit, to (seconds in the recording), film second of the hit, peak dB, speed, low cut, high cut, pan, room
CUES = [
    (833567, 0, 0, 3.6, 0, -27, 1, 300, 9000, 0, 0),                                                     # city and birds through the open window
    (704862, 3.40, 3.50, 3.75, 4.68, -17, 1, 90, 7000, .1, .10),                                         # finger on the phone
    (802603, 7.00, 7.10, 8.30, 5.05, -23, 1, 250, 9000, .25, .08), (802603, 8.40, 8.50, 9.00, 6.20, -24, 1, 250, 9000, -.2, .08),  # pencil
    (104002, .70, .75, 1.20, 6.65, -20, 1.2, 80, 6000, -.2, .15), (104002, .20, .25, .60, 6.95, -21, 1.35, 80, 6000, .2, .15),    # furniture on the plan
    (321477, 0, .02, .90, 9.50, -15, .72, 40, 5000, -.15, .30), (429402, .74, .80, 1.90, 10.25, -18, .75, 40, 5000, .2, .30),     # floors of the villa
    (321477, 0, .02, .90, 11.00, -15, .66, 40, 5000, .1, .30), (429402, .74, .80, 1.90, 11.70, -18, .68, 40, 5000, -.2, .30),
    (245922, .05, .10, 1.15, 12.25, -22, .85, 120, 8000, -.3, .22),                                      # timber cladding
    (631539, .60, .65, 1.10, 13.30, -24, 1, 150, 7000, .2, .15), (635601, 6.45, 6.60, 7.70, 13.80, -17, 1, 100, 9000, .1, .20),   # lights, then the key
    (483409, 5.10, 5.20, 6.20, 14.85, -19, 1, 60, 7000, -.2, .28),                                       # a brick set down
    (676610, 2.35, 2.50, 3.45, 15.85, -22, 1, 200, 8000, -.35, .22), (676610, 4.50, 4.65, 5.90, 16.80, -23, 1, 200, 8000, .3, .22),  # trowel
    *[(245922, a, a + .05, a + .19, 17.35 + i * .15, -23 - i % 2 * 2, .72 + .03 * (i % 3), 90, 6500, -.4 + .16 * i, .20) for i, a in enumerate([.05, .25, .55, .80, .25, .05])],  # parquet
    (849892, 4.90, 5.00, 5.09, 19.55, -25, .8, 60, 5000, 0, .15), (104002, .70, .75, 1.40, 19.62, -19, .8, 40, 4000, -.05, .20), (104002, .20, .25, .60, 19.95, -21, 1, 60, 5000, .2, .20),  # sofa, table
    (788643, 0, .10, .23, 20.35, -19, 1, 150, 9000, .3, .15),                                            # light switch
    (829756, .35, .45, .90, 23.60, -21, 1.15, 60, 6000, -.3, .16), (829756, .35, .45, .90, 23.98, -21, 1.05, 60, 6000, .3, .16), (634138, 1.10, 1.20, 1.70, 24.40, -20, 1, 60, 7000, 0, .16),  # the unit's panels
    (464567, 1.95, 2.02, 2.40, 24.98, -23, 1, 200, 9000, 0, .14), (700537, .30, .40, 1.40, 25.65, -18, .9, 50, 7000, 0, .18), (788643, 0, .10, .23, 26.45, -21, 1, 150, 9000, .2, .14),        # handle, basin, light
    (634138, 2.90, 3.02, 3.60, 27.20, -22, 1, 60, 7000, -.1, .16), (634138, 4.95, 5.02, 5.50, 28.02, -22, 1, 60, 7000, .1, .16),  # colour changes
    (802603, 8.40, 8.50, 9.60, 30.05, -24, 1, 250, 9000, .2, .10),                                       # the first line
    (125958, 1.80, 1.92, 2.85, 32.80, -17, .88, 45, 5500, 0, .30),                                       # the door
]


def foley(cues=CUES, length=LEN):
    n = int(length * SR)
    dry, wet = np.zeros((n + SR * 2, 2)), np.zeros((n + SR * 2, 2))
    for sid, a, hit, b, at, db, speed, lo, hi, pan, room in cues:
        x = load(glob.glob(f'{SRC}/{sid}_*.mp3')[0], 1)[:, 0][int(a * SR):int(b * SR)]
        x = np.interp(np.arange(0, len(x) - 1, speed), np.arange(len(x)), x)
        x = sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
        long = sid == 833567
        i, o = int((.4 if long else .006) * SR), min(int((1.2 if long else .12) * SR), len(x) // 2)
        i = min(i, len(x) // 4)
        x[:i] *= np.linspace(0, 1, i)
        x[-o:] *= np.linspace(1, 0, o) ** 1.5
        x *= 10 ** (db / 20) / np.abs(x).max()
        k = max(0, int((at - (hit - a) / speed) * SR))
        y = x[:, None] * [np.sqrt((1 - pan) / 2) * 1.41, np.sqrt((1 + pan) / 2) * 1.41]
        dry[k:k + len(y)] += y
        wet[k:k + len(y)] += y * room
    t = np.arange(int(1.1 * SR)) / SR
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t / .22)[:, None]
    ir = sosfilt(butter(1, [180, 4200], 'band', fs=SR, output='sos'), ir, axis=0)
    ir /= np.sqrt((ir ** 2).sum(0))
    return (dry + fftconvolve(wet, ir, axes=0)[:len(dry)] * 2.2)[:n]


def score(name, start):
    """The score placed so that its chords fall on the cuts."""
    x, out = load(f'{SRC}/{name}.wav', 2), np.zeros((int(LEN * SR), 2))
    k = int(start * SR)
    m = min(len(x), len(out) - k)
    out[k:k + m] = x[:m]
    f = int(1.6 * SR)
    out[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.4
    return out * .5 / np.abs(out).max()


def write(name, x, out=OUT):
    os.makedirs(out, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-b:a', '256k', f'{out}/{name}.mp3'], input=x.astype(np.float32).tobytes(), check=True)


if __name__ == '__main__':
    write('foley', foley())
    write('oud', score('oud', 3.0))      # opens with the phone, returns on the plaster, last chord on the end card
    write('piano', score('piano', 0))    # a chord on the first cut, the strings arrive as the villa rises
