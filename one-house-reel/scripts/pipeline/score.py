"""Makes the missing scores listed in scores.txt on the free stabilityai/stable-audio-3 Space (needs HF_TOKEN) into assets/film-sound/<film>.wav. Stops at the first refusal (the daily free quota)."""
import os, subprocess
from gradio_client import Client
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, '../../assets/film-sound')
c = None
for l in open(f'{D}/scores.txt').read().splitlines()[1:]:
    n, seed, p = l.split('|'); o = f'{OUT}/{n}.wav'
    if os.path.exists(o): continue
    c = c or Client('stabilityai/stable-audio-3', token=os.environ['HF_TOKEN'], verbose=False)
    try: r = c.predict(variant_key='medium', prompt=f'{p}, instrumental, 120 bpm, clean mix, steady, no vocals', duration=46, steps=8, cfg_scale=1.0, sampler_type='pingpong', seed=int(seed), api_name='/infer')
    except Exception as e: print(n, 'refused:', str(e)[:300]); break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', r, '-ar', '44100', '-c:a', 'pcm_s16le', o], check=True); print(n, 'ok', flush=True)
