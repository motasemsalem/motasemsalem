# film4.sh <film> <Composition>: final video with levels, contact sheet and transcript
set -e; cd "$(dirname "$0")/../.."; W=${FILM_TMP:-$PWD/.work}; mkdir -p $W/fin; R=renders/reels/$1.mp4
[ -f public/music/$1/score.mp3 ] || { echo "no score for $1"; exit 1; }
npx remotion render src/index.ts $2 $W/fin/$1.mp4 --concurrency=2 --crf=17 --log=error --props="{\"film\":\"$1\",\"score\":true}"
I=$(ffmpeg -hide_banner -nostats -i $W/fin/$1.mp4 -af ebur128=framelog=quiet -f null - 2>&1 | awk '/I:/{print $2}')
# the limiter takes the peaks; two passes land on the target
G=$(python3 -c "print(-14.5-($I))"); for i in 1 2; do
ffmpeg -v error -y -i $W/fin/$1.mp4 -vn -af "volume=${G}dB,alimiter=limit=.62:level=false:attack=2:release=60" -ar 48000 $W/fin/$1.wav
N=$(ffmpeg -hide_banner -nostats -i $W/fin/$1.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/I:/{print $2}'); G=$(python3 -c "print($G-14.5-($N))"); done
ffmpeg -v error -y -i $W/fin/$1.mp4 -i $W/fin/$1.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart $R
# GitHub refuses files over 100 MB
if [ $(stat -c %s $R) -gt 75000000 ]; then ffmpeg -v error -y -i $R -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart $W/fin/$1-s.mp4; cp $W/fin/$1-s.mp4 $R; fi
ffmpeg -hide_banner -nostats -i $R -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:|Peak:|Duration"; ls -la $R
ffmpeg -v error -y -i $R -vf "fps=1/2,scale=200:-1,tile=8x4" -frames:v 1 $W/z-$1.png
ffmpeg -v error -y -i $R -vn -ac 1 -ar 16000 $W/fin/$1-16k.wav
python3 - $W/fin/$1-16k.wav <<'P'
import sys
import numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel
s, _ = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=2).transcribe(wavfile.read(sys.argv[1])[1].astype(np.float32) / 32768, language='ar', beam_size=5)
print(' '.join(x.text.strip() for x in s))
P
echo film-ready
