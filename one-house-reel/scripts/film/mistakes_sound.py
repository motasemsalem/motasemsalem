"""Sound for «الحمام ده فيه ٥ غلطات»: the owner's take spread over the cut, material sounds, and a score made for it (Stable Audio 3).

    python3 scripts/film/mistakes_sound.py     writes public/music/five-mistakes/{voice,foley,score}.mp3 and src/motion/mistakes-voice.json
"""
import json
import numpy as np
from sound import ROOT, SR, SRC, foley, load, write

FPS, LEN = 24, 22.125
BAR = 60 / 104 * 4                       # the score's bar; every reveal lasts one
AT = [7.8 + i * BAR for i in range(6)]   # five reveals, then the closing shot
OUT = f'{ROOT}/public/music/five-mistakes'
# phrase, from and to in the take, second in the video
VOICE = [('ask', 0, 1.96, .25), ('many', 2.35, 2.97, 2.55), ('door', 3.55, 4.72, AT[0] + .12), ('socket', 5.21, 6.46, AT[1] + .1), ('water', 6.88, 8.40, AT[2] + .1),
         ('tap', 8.85, 10.21, AT[3] + .1), ('mirror', 10.58, 11.54, AT[4] + .1), ('found', 12.07, 12.57, AT[5] + .15), ('write', 12.94, 13.78, AT[5] + .95)]
FIX = 1.25
CUES = [
    *[(414470, 1.56 + n, 1.62 + n, 1.80 + n, AT[0] - (5 - n) * BAR * 3 / 8, -17 + n, 1, 700, 11000, .15 if n % 2 else -.15, .12) for n in range(5)],  # a wall clock, one tick a count
    (452206, 4.80, 4.95, 5.25, AT[0] + .42, -11, 1, 45, 6000, -.3, .25),                                           # the door hits the unit
    (125958, .30, .42, 1.0, AT[0] + FIX + .10, -20, 1, 60, 6000, -.35, .2),                                        # and is hung the other way
    (788643, 0, .10, .23, AT[1] + FIX + .34, -15, 1, 150, 9000, .3, .15), (829756, .35, .45, .90, AT[1] + FIX + .62, -19, 1.3, 80, 7000, -.1, .15),
    (637495, 14.4, 14.6, 16.0, AT[2] + FIX + .25, -17, 1, 90, 8000, .2, .18),                                      # the water finds the drain
    (634161, 3.0, 3.1, 3.75, AT[3] + FIX + .15, -17, 1, 120, 8000, .1, .15),
    (585634, 7.0, 7.08, 7.85, AT[4] + FIX + .15, -20, .9, 100, 7000, -.1, .18), (829756, .35, .45, .90, AT[4] + FIX + .72, -18, 1, 60, 6000, -.1, .18),
    *[(683424, .05, .12, .48, AT[i] + (.50 if i == 0 else .30), -21, 1, 250, 9000, 0, .08) for i in range(5)],     # the red pencil ring
]


def voice():
    import subprocess
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/public/voiceover/five-mistakes/voice.mp3', '-af', 'highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x, out = np.frombuffer(raw, np.float32), np.zeros(int(LEN * SR))
    for _, a, b, at in VOICE:
        pre = min(a, .06)
        c = x[int((a - pre) * SR):int((b + .10) * SR)].astype(float)
        n = int(.03 * SR)
        c[:n] *= np.linspace(0, 1, n); c[-n:] *= np.linspace(1, 0, n)
        k = int((at - pre) * SR)
        out[k:k + len(c)] += c[:len(out) - k]
    return np.repeat(out[:, None], 2, 1)


def score():
    """Starts inside the first bar so that a downbeat falls on every reveal."""
    x = load(f'{SRC}/five-mistakes.wav', 2)
    a = int((BAR - 7.8 % BAR) * SR)
    out = x[a:a + int(LEN * SR)].copy()
    n = int(.25 * SR)
    out[-n:] *= np.linspace(1, 0, n)[:, None]
    return out * .5 / np.abs(out).max()


if __name__ == '__main__':
    write('voice', voice(), OUT); write('foley', foley(CUES, LEN), OUT); write('score', score(), OUT)
    json.dump({k: [round(at * FPS), round((at + b - a) * FPS)] for k, a, b, at in VOICE}, open(f'{ROOT}/src/motion/mistakes-voice.json', 'w'))
