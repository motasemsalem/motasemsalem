"""Sound for the three studio films: a bed of its own for each, a soft wooden tick under every tap, then the mix with the voice.

    python3 scripts/studio-guide/beds.py <kitchen|wardrobe|home>     writes public/music/st-<film>/{score,taps}.mp3 and mix.wav
"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../film')
import trend_sound as T
import design_score as D
from trend_sound import SR, drum, room, lp, write
film = sys.argv[1]; M = json.load(open(HERE + '/../../src/motion/studios.json'))[film]
# tempo, chords (bass, four notes), eighth-note pattern, the instrument's decay, bass beats, clap
BED = {
    'kitchen': (112, [(48, (64, 67, 72, 76)), (45, (64, 69, 72, 76)), (41, (65, 69, 72, 77)), (43, (62, 67, 71, 74))], (0, 2, None, 3, 1, None, 2, 3), .7, (0, 1.5, 3), .09),
    'wardrobe': (92, [(41, (65, 69, 72, 76)), (38, (65, 69, 72, 77)), (46, (65, 70, 74, 77)), (48, (64, 67, 72, 74))], (0, None, 1, None, 2, 3, None, 1), 1.3, (0, 2.5), .06),
    'home': (104, [(45, (64, 69, 73, 76)), (42, (66, 69, 73, 78)), (38, (66, 69, 74, 78)), (40, (64, 68, 71, 76))], (0, 1, 2, None, 3, 2, None, 1), .95, (0, 2, 3.5), .08)}[film]
L = M['end'] + .3; BT = 60 / BED[0]; T.N = N = int(L * SR); RNG = np.random.default_rng(len(film)); put, ST = D.put, D.ST
home = M['card'] + .3; TAPS = [s['at'] + .3 for s in M['shots'] if s['box'] or s['path']] + [M['order'][0] + .3]


def score():
    _, ch, pat, ring, low, clap = BED; wet, dry = np.zeros((N, 2)), np.zeros((N, 2)); bars = int(np.ceil(home / (4 * BT)))
    for bar in range(bars):
        r, c = ch[bar % 4]; s = bar * 4 * BT; put(wet, ST(D.pad([m - 12 for m in c], 4 * BT + .4), 0), s, .13)
        for k, q in enumerate(pat):
            t = s + k * BT / 2
            if q is not None and t < home - .1: put(wet, ST(D.mallet(c[q] + (12 if bar % 4 == 3 and k == 4 else 0), ring), (-.4, .4)[k % 2]), t + RNG.uniform(0, .008), .19 * (1 if k % 4 == 0 else .75))
        for k in low:
            if s + k * BT < home: put(dry, ST(D.bass(r if r < 46 else r - 12, 1.1 * BT), 0), s + k * BT, .17)
        if bar:
            for k in (0, 2):
                if s + k * BT < home - .3: put(dry, drum(112, 50, .3, .3, bar + k), s + k * BT, .22)
            for k in (1, 3):
                if s + k * BT < home - .3: put(wet, ST(D.clap(), .1), s + k * BT, clap)
    r, c = ch[0]; put(dry, ST(D.bass(r if r < 46 else r - 12, 2.2), 0), home, .16); put(wet, ST(D.pad([m - 12 for m in c], L - home), 0), home, .13)
    for i, m in enumerate(c): put(wet, ST(D.mallet(m, 2.2), (i - 1.5) / 3), home + i * .05, .22)
    x = np.tanh((room(wet, .45) + dry) * 1.3); n = int(1.4 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; return x * .7 / np.abs(x).max()


def taps():
    x = np.zeros((N, 2)); t = np.arange(int(.12 * SR)) / SR; y = (np.sin(2 * np.pi * 940 * t) * np.exp(-t * 70) + .6 * np.sin(2 * np.pi * 330 * t) * np.exp(-t * 48) + .35 * lp(RNG.normal(size=len(t)), 4200) * np.exp(-t * 190))
    for at in TAPS: put(x, ST(y, 0), at, .5)
    return x


out = f'{T.ROOT}/public/music/st-{film}'; write('score', score(), out); write('taps', taps(), out)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{T.ROOT}/public/voiceover/st-{film}/voice.mp3', '-i', f'{out}/taps.mp3', '-i', f'{out}/score.mp3', '-filter_complex', f'[0]aformat=sample_rates=48000:channel_layouts=stereo,adelay=300:all=1,volume=7dB,apad=whole_dur={L},asplit=2[v][k];[1]aformat=sample_rates=48000:channel_layouts=stereo,volume=-9dB[t];[2]aformat=sample_rates=48000:channel_layouts=stereo,volume=-5dB[s];[s][k]sidechaincompress=threshold=.03:ratio=2.5:attack=20:release=350[sd];[v][t][sd]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]', '-map', '[a]', '-t', str(L), f'{out}/mix.wav'], check=True)
