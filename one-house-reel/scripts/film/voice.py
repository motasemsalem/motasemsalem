"""Spreads the owner's take of social/voice/one-house-film.txt over the 3D film: cuts it in its own pauses and gives each phrase
its place. Writes public/voiceover/one-house-film/timed.mp3 and src/motion/film-voice.json (needs numpy, ffmpeg)."""
import json, subprocess
import numpy as np
SR, FPS, TOTAL = 44100, 30, 1125
D = 'public/voiceover/one-house-film/'
# phrase, start and end in the take, start in the film (seconds)
CHUNKS = [(k, a, b, round(at * FPS)) for k, a, b, at in [
    ('ask', 0.0, 0.74, .35), ('where', 1.08, 2.35, 1.35), ('open', 2.83, 4.56, 3.1), ('draw', 4.97, 6.74, 5.15), ('send', 7.0, 7.93, 7.25),
    ('we', 8.35, 9.47, 9.2), ('brick', 9.73, 10.9, 10.55), ('key', 11.17, 12.66, 12.2), ('build', 13.01, 13.57, 15.0), ('finish', 13.75, 14.45, 15.75),
    ('plaster', 14.68, 15.56, 16.75), ('floors', 15.88, 16.63, 18.0), ('light', 16.8, 17.31, 19.95), ('every', 17.54, 18.94, 20.95),
    ('factory', 19.32, 20.51, 23.25), ('units', 20.82, 22.92, 24.85), ('team', 23.29, 24.14, 28.95), ('line', 24.32, 25.68, 30.0),
    ('touch', 25.92, 26.82, 31.65), ('brand', 27.21, 27.92, 33.1), ('yours', 28.2, 29.07, 34.05), ('rest', 29.33, 30.42, 35.2)]]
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
json.dump({k: [at, at + round((b - a) * FPS)] for k, a, b, at in CHUNKS}, open('src/motion/film-voice.json', 'w'), indent=1)
