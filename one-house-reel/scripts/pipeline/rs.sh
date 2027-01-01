# rs.sh <film>: contact sheet of the encoded shots, two stills each, plus odd frames of each shot for ghosting
W=${FILM_TMP:-$(cd $(dirname $0)/../..; pwd)/.work}; mkdir -p $W/rs-$1; cd $(dirname $0)/../../public/reels/$1
for f in *.mp4; do n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $f); for p in 3 9; do ffmpeg -v error -y -i $f -vf "select=eq(n\,$((n*p/11))),scale=270:-1" -frames:v 1 $W/rs-$1/${f%.mp4}-$p.png; done
ffmpeg -v error -y -i $f -vf "select='mod(n,2)',scale=190:-1,tile=12x5" -frames:v 1 $W/gh-$1-${f%.mp4}.png; done
ffmpeg -v error -y -pattern_type glob -i "$W/rs-$1/*.png" -vf "tile=8x3" -frames:v 1 $W/rs-$1.png
