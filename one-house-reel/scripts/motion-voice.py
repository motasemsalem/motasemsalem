"""Spreads the owner's take of social/voice/brand-motion.txt over the film: cuts it in its own pauses and gives each phrase
its start frame. Writes public/voiceover/brand-motion/timed.mp3 and src/motion/voice.json (needs numpy, ffmpeg)."""
import json, subprocess
import numpy as np
SR, FPS, TOTAL = 44100, 30, 1110
D = 'public/voiceover/brand-motion/'
# phrase, start and end in the take (seconds, from silencedetect), start frame in the film
CHUNKS = [
    ('line', 0.0, 1.93, 10), ('diff', 2.41, 2.96, 82), ('doer', 3.31, 4.04, 109), ('below', 4.66, 6.42, 150),
    ('footings', 6.79, 7.40, 216), ('columns', 7.68, 8.22, 252), ('slabs', 8.54, 9.06, 288), ('review', 9.53, 11.32, 327),
    ('then', 11.79, 12.29, 393), ('finishing', 12.63, 13.16, 416), ('electric', 13.61, 14.06, 447), ('plumbing', 14.40, 14.96, 489),
    ('tiles', 15.25, 15.86, 531), ('paint', 16.13, 16.53, 573), ('first', 17.03, 17.95, 615), ('key', 18.23, 19.33, 651),
    ('team', 19.83, 21.81, 705), ('s1', 22.18, 22.61, 774), ('s2', 23.04, 23.97, 801), ('s3', 24.30, 24.80, 838),
    ('s4', 25.11, 25.60, 864), ('brand', 26.20, 26.88, 902), ('built', 27.20, 28.83, 930), ('book', 29.33, 31.68, 993),
]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', D + 'voice.mp3', '-af', 'highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=9', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32)
out = np.zeros(TOTAL * SR // FPS, np.float32)
for _, a, b, at in CHUNKS:
    pre, post = min(a, 0.06), 0.12
    c = x[int((a - pre) * SR):int((b + post) * SR)].copy()
    n = int(0.03 * SR)
    c[:n] *= np.linspace(0, 1, n); c[-n:] *= np.linspace(1, 0, n)
    s = max(0, int((at / FPS - pre) * SR))
    out[s:s + len(c)] += c
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-b:a', '192k', D + 'timed.mp3'], input=out.tobytes(), check=True)
json.dump({k: [at, at + round((b - a) * FPS)] for k, a, b, at in CHUNKS}, open('src/motion/voice.json', 'w'), indent=1)
