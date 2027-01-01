# Daily film pipeline
Work files go to `$FILM_TMP` (default: `.work/`, not committed). After a fresh machine: `pip install bpy faster-whisper gradio_client scipy`, `npm ci`, `python3 scripts/film/fetch.py`.

1. `python3 scripts/pipeline/rq.py`: renders the next film in date order (two workers, resumes, stops after one film).
2. `bash scripts/pipeline/enc2.sh <frames dir> public/reels/<film>`: frames to shots. Shots drawn on twos are interpolated: look for ghosting, and draw the odd frames where things move.
3. Music goes to `assets/film-sound/<film>.wav` (46 s, prompts in `scores.txt`), then `python3 scripts/film/reel_sound.py <film>`.
4. `bash scripts/pipeline/film4.sh <film> <Composition>`: final video, levels, contact sheet, transcript.
5. `bash scripts/pipeline/sched.sh <film> <DD>`: puts it on the calendar at 21:00 and into Facebook's queue.
`python3 scripts/pipeline/sched.py swap` moves spot-guess and spot-order from 11/12 to 30/31 January.
