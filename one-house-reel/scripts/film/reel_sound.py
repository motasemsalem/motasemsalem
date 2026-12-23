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
