"""Puts the approved reading of «بورديوم» into the take: python3 bordium_word.py <take.mp3> <sample.mp3> <out.mp3>
Each cut sits in the closure of the ب, where the voice is all but silent, so the join is not heard."""
import subprocess, sys
import numpy as np
SR = 44100
load = lambda f, af='anull': np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
take, sample, out = sys.argv[1:4]
x, y = load(take).copy(), load(sample)
CUTS = [(3.825, 4.15, 3.145, 3.72, 1.0), (15.160, 15.64, 1.190, 1.80, 1.0), (20.070, 20.450, 3.145, 3.56, None)]      # out from, to; the word's from, to; speed (None: fit the gap)
for a, b, c, d, speed in CUTS:
    w = y[int(c * SR):int(d * SR)]
    if speed is None:
        k = len(w) / ((b - a) * SR)
        w = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.4f}', '-f', 'f32le', '-'], input=w.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).astype(float)
    loud = lambda v: np.percentile(np.sqrt(np.convolve(v ** 2, np.ones(882) / 882, 'same')), 92)
    w = w * loud(x[int(a * SR):int(b * SR)]) / loud(w) * 1.12       # the stressed word sits just above its neighbours
    i, n = int(a * SR), int(.008 * SR); j = max(int(b * SR), i + len(w)); fade = np.linspace(0, 1, n)
    old = x[i:i + n].copy(); tail = x[int(b * SR) - n:int(b * SR)].copy(); x[i:j] = 0; w[:n] *= fade; w[-n:] *= fade[::-1]
    x[i:i + len(w)] += w; x[i:i + n] += old * fade[::-1]
    if j == int(b * SR): x[j - n:j] += tail * fade
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', out], input=x.astype(np.float32).tobytes(), check=True)
