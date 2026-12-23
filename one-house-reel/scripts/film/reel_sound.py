"""Sound for the daily reels made with the ElevenLabs voice: the take as it came, material sounds on the picture's beats, and a score per reel.

    python3 scripts/film/reel_sound.py <reel>     writes public/music/<reel>/{voice,foley,score}.mp3 (score only once assets/film-sound/<reel>.wav exists)
"""
import os, subprocess, sys
import numpy as np
from sound import ROOT, SR, SRC, foley, load, write

SWITCH = (788643, 0, .10, .23)
# reel: seconds, second the voice starts, second the score's file starts from, cues (see sound.py)
REELS = {
    'four-lights': (20.33, .30, 0, [
        *[(*SWITCH, t, -17, 1 + .04 * i, 150, 9000, -.2 + .13 * i, .15) for i, t in enumerate((.05, 1.04, 2.08, 3.12))],
        *[(*SWITCH, t + .22, -13, 1, 120, 9000, p, .18) for t, p in ((4.375, 0), (7.083, -.2), (10.083, .3), (12.917, .3))],
    ]),
    'itemized-quote': (26.65, .30, 0, [
        (802603, 8.40, 8.50, 9.60, .35, -24, 1, 250, 9000, 0, .08),
        (802603, 7.00, 7.10, 8.30, 8.15, -18, .9, 250, 9000, -.2, .10),                                              # the page is swept off
        (104002, .20, .25, .60, 9.20, -18, .8, 50, 5000, .3, .18), (245922, .05, .10, .30, 9.53, -21, 1.1, 120, 8000, .3, .15), (829756, .35, .45, .90, 9.86, -19, 1.3, 90, 7000, .3, .15),
        (585634, 7.0, 7.08, 7.85, 10.19, -19, 1, 150, 8000, .3, .15), (700537, .30, .40, 1.40, 10.52, -18, 1.1, 60, 7000, .3, .15),   # sacks, conduit, pipe, tiles, paint
        (585634, 7.0, 7.08, 7.85, 13.28, -19, 1.2, 150, 9000, -.3, .15), (829756, .35, .45, .90, 13.56, -19, 1.2, 90, 7000, -.3, .15), (104002, .20, .25, .60, 13.84, -19, 1.1, 60, 6000, -.3, .15),  # tools
        (767047, 1.20, 1.98, 2.70, 16.9, -17, 1, 250, 10000, .1, .15),                                              # the tape
        *[(788643, 0, .10, .23, 18.42 + .36 * i, -20, 1 + .04 * i, 150, 9000, .2, .1) for i in range(5)],           # ticks
        (802603, 7.00, 7.10, 7.95, 20.70, -21, 1, 250, 9000, .1, .08),                                              # the signature
    ]),
    'extra-floor': (29.33, .30, 0, [
        (245922, .05, .10, 1.15, .75, -24, .7, 120, 8000, 0, .22),                                                  # the new floor hangs there
        (802603, 7.00, 7.10, 8.30, 5.40, -25, .8, 250, 9000, .2, .10),                                               # the walls clear
        (321477, 0, .02, .90, 9.33, -10, .55, 35, 5000, 0, .35), (429402, .74, .80, 1.90, 9.36, -15, .6, 40, 5000, .1, .35),  # it lands
        (483409, 5.10, 5.20, 6.20, 10.15, -17, .7, 100, 7000, -.2, .25), (676610, 2.35, 2.50, 3.45, 10.70, -20, .6, 100, 8000, .1, .25),  # the column splits
        (321477, 0, .02, .90, 11.95, -14, .45, 30, 3000, .3, .35),                                                  # the ground gives
        *[(683424, .05, .12, .48, t, -19, 1, 250, 9000, .1 * i, .08) for i, t in enumerate((13.80, 14.60, 15.40))],    # the red pencil
        (104002, .70, .75, 1.40, 18.30, -20, .7, 40, 4000, -.2, .25), (104002, .20, .25, .60, 19.10, -21, .8, 60, 5000, .2, .25),  # strengthening
        (321477, 0, .02, .90, 21.55, -16, .8, 40, 5000, 0, .3),                                                     # and the floor sits
        (788643, 0, .10, .23, 23.10, -17, 1, 150, 9000, .2, .15),
    ]),
    'small-room': (19.75, .30, 0, [
        (802603, 7.00, 7.10, 8.30, 4.95, -22, .8, 250, 9000, -.3, .12),                                             # the curtain runs up, then down
        (802603, 8.40, 8.50, 9.60, 5.75, -21, .7, 200, 9000, -.3, .12),
        (849892, 4.90, 5.00, 5.09, 8.55, -22, .8, 60, 5000, 0, .15), (104002, .70, .75, 1.40, 8.85, -18, .8, 40, 4000, -.05, .20), (104002, .20, .25, .60, 9.25, -20, 1, 60, 5000, .1, .20),  # sofa, table
        (829756, .35, .45, .90, 11.55, -18, 1, 60, 6000, .3, .18),                                                  # mirror
        (676610, 2.35, 2.50, 3.45, 13.95, -24, 1.2, 300, 8000, -.3, .2), (676610, 4.50, 4.65, 5.90, 14.75, -25, 1.2, 300, 8000, .3, .2),  # paint
        (788643, 0, .10, .23, 17.15, -20, 1, 150, 9000, 0, .1),
    ]),
    'behind-the-wall': (20.08, .30, 0, [
        (676610, 2.35, 2.50, 3.45, 1.50, -21, 1, 200, 8000, .1, .22),                                              # the plaster comes away
        (676610, 2.35, 2.50, 3.45, 6.55, -20, 1, 200, 8000, -.3, .22), (676610, 4.50, 4.65, 5.90, 7.45, -21, 1, 200, 8000, .3, .22),  # and is put back
        (708024, 2.40, 2.50, 2.85, 9.575, -13, 1, 60, 9000, -.1, .22), (708024, 2.82, 2.90, 3.30, 10.095, -12, 1, 60, 9000, -.1, .22), (708024, 4.27, 4.35, 4.80, 10.575, -10, 1, 60, 9000, -.1, .25),  # three blows
        (383714, 2.0, 2.02, 3.60, 10.80, -17, 1, 200, 10000, -.2, .12),                                             # water
        (788643, 0, .10, .23, 12.95, -19, 1.2, 150, 9000, 0, .1),                                                  # record
        (767047, 1.60, 1.98, 2.70, 15.45, -17, 1, 250, 10000, .2, .15),                                             # the tape
        (788643, 0, .10, .23, 16.80, -20, 1, 150, 9000, 0, .1),
    ]),
}


def voice(name, length, at):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/public/voiceover/{name}/voice.mp3', '-af', 'highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x, out = np.frombuffer(raw, np.float32).astype(float), np.zeros(int(length * SR))
    k = int(at * SR)
    x = x[:len(out) - k]
    out[k:k + len(x)] = x
    return np.repeat(out[:, None], 2, 1)


def score(name, length, start):
    x = load(f'{SRC}/{name}.wav', 2)[int(start * SR):][:int(length * SR)].copy()
    n = int(1.0 * SR)
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x * .5 / np.abs(x).max()


if __name__ == '__main__':
    name = sys.argv[1]
    length, at, start, cues = REELS[name]
    out = f'{ROOT}/public/music/{name}'
    write('voice', voice(name, length, at), out); write('foley', foley(cues, length), out)
    if os.path.exists(f'{SRC}/{name}.wav'):
        write('score', score(name, length, start), out)
