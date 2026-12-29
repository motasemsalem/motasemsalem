#!/bin/bash
# frames -> shots -> film: bash scripts/film/spot.sh <kitchen|power|site> <frames dir> <bundle dir>
set -e
film=$1 src=$2 bundle=$3 comp=Spot${1^}
cd "$(dirname "$0")/../.."
mkdir -p public/reels/spot-$film
for d in $src/*/; do
  id=$(basename $d); h=1920; case $id in linew|liner|boxw|boxr|earthw|earthr) h=790;; esac
  if [ -f $d/f0001.png ]; then in="-framerate 24"; f=""; else in="-framerate 12"; f="minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,tpad=stop_mode=clone:stop=3,"; fi  # slow drifts are drawn on twos
  ffmpeg -v error -y $in -pattern_type glob -i "$d/f*.png" -vf "${f}scale=1080:$h:flags=lanczos,unsharp=5:5:.35,format=yuv420p" -r 24 -c:v libx264 -crf 14 -preset fast -movflags +faststart public/reels/spot-$film/$id.mp4 &
  [ $(jobs -r | wc -l) -ge 4 ] && wait -n
done; wait
if [ $film = power ]; then ffmpeg -v error -y -sseof -0.05 -i public/reels/spot-power/earth_show.mp4 -vf "loop=-1:1,fps=24" -t 3.1 -c:v libx264 -crf 14 -pix_fmt yuv420p public/reels/spot-power/last.mp4; fi
npx remotion bundle src/index.ts --out-dir $bundle --log=error > /dev/null
npx remotion render $bundle $comp $bundle-$film.mp4 --concurrency=4 --crf=$([ $film = site ] && echo 21 || echo 17) --log=error
I=$(ffmpeg -hide_banner -nostats -i $bundle-$film.mp4 -af ebur128=framelog=quiet -f null - 2>&1 | awk '/I:/{print $2}')
ffmpeg -v error -y -i $bundle-$film.mp4 -c:v copy -af "volume=$(python3 -c "print(-14.5-($I))")dB,alimiter=limit=.80:level=false:attack=2:release=60" -c:a aac -b:a 192k -ar 48000 -movflags +faststart renders/reels/spot-$film.mp4
ffmpeg -hide_banner -nostats -i renders/reels/spot-$film.mp4 -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "I:|Peak:|Duration"
