"""Bed and taps for «إزاي تصمّم وحدتك»: a light plucked tune in G, 100 bpm, and a soft wooden tick under each tap. Then the mix with the voice.

    python3 scripts/studio-guide/sound.py     writes public/music/guide/{score,taps}.mp3 and mix.wav
"""
import os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../film')
import trend_sound as T
import design_score as D
from trend_sound import SR, drum, room, lp, write

L, BT = 28.9, .6; T.N = N = int(L * SR); RNG = np.random.default_rng(4); put, ST = D.put, D.ST
CH = [(43, (62, 67, 71, 74)), (40, (64, 67, 71, 76)), (36, (64, 67, 72, 76)), (38, (62, 66, 69, 74))]; PAT = (0, None, 2, 3, None, 1, 3, 2)
tsx = open(HERE + '/../../src/motion/StudioGuide.tsx').read()
TAPS = [float(x) + .3 for x in re.findall(r'at: F\(([\d.]+)\), n:', tsx)] + [float(re.search(r'ORDER = F\(([\d.]+)\)', tsx)[1]) + .3]


def score():
    wet, dry = np.zeros((N, 2)), np.zeros((N, 2))
    for bar in range(12):
        r, c = CH[bar % 4] if bar < 11 else CH[0]; s = bar * 4 * BT
        put(wet, ST(D.pad([m - 12 for m in c], 4 * BT + .4), 0), s, .13)
        for k, q in enumerate(PAT):
            if q is not None and s + k * BT / 2 < 26.4: put(wet, ST(D.mallet(c[q] + (12 if bar % 4 == 3 and k == 6 else 0)), (-.4, .4)[k % 2]), s + k * BT / 2 + RNG.uniform(0, .008), .19 * (1 if k % 4 == 0 else .75))
        for k, d in ((0, 1.5), (2.5, 1.2)): put(dry, ST(D.bass(r, d * BT), 0), s + k * BT, .17)
        if 1 <= bar < 11:
            put(dry, drum(110, 50, .3, .3, bar), s, .24); put(dry, drum(110, 50, .3, .3, bar + 9), s + 2 * BT, .20); [put(wet, ST(D.clap(), .1), s + k * BT, .08) for k in (1, 3)]
    for i, m in enumerate((67, 71, 74, 79)): put(wet, ST(D.mallet(m, 2.2), (i - 1.5) / 3), 25.65 + i * .05, .24)
    x = np.tanh((room(wet, .45) + dry) * 1.3); n = int(1.4 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; return x * .7 / np.abs(x).max()


def taps():
    x = np.zeros((N, 2)); t = np.arange(int(.12 * SR)) / SR
    for i, at in enumerate(TAPS):
        y = (np.sin(2 * np.pi * 940 * t) * np.exp(-t * 70) + .6 * np.sin(2 * np.pi * 330 * t) * np.exp(-t * 48) + .35 * lp(RNG.normal(size=len(t)), 4200) * np.exp(-t * 190)); put(x, ST(y, 0), at, .5)
    return x


if __name__ == '__main__':
    out = f'{T.ROOT}/public/music/guide'; write('score', score(), out); write('taps', taps(), out)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{out}/voice.mp3', '-i', f'{out}/taps.mp3', '-i', f'{out}/score.mp3', '-filter_complex', f'[0]aformat=sample_rates=48000:channel_layouts=stereo,adelay=300:all=1,volume=7dB,apad=whole_dur={L},asplit=2[v][k];[1]aformat=sample_rates=48000:channel_layouts=stereo,volume=-9dB[t];[2]aformat=sample_rates=48000:channel_layouts=stereo,volume=-5dB[s];[s][k]sidechaincompress=threshold=.03:ratio=2.5:attack=20:release=350[sd];[v][t][sd]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]', '-map', '[a]', '-t', str(L), f'{out}/mix.wav'], check=True)
