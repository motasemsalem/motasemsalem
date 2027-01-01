# enc2.sh <frames dir> <out dir>: every shot; shots drawn on twos are interpolated to 24 fps
s=$1;o=$2; mkdir -p $o
for d in $s/*/; do k=$(basename $d); V="scale=1080:1920:flags=lanczos,unsharp=5:5:0.4"
if [ -f $d/f0001.png ]; then ffmpeg -v error -y -framerate 24 -i $d/f%04d.png -vf "$V,tpad=stop_mode=clone:stop_duration=0.5" -pix_fmt yuv420p -crf 17 -movflags +faststart $o/$k.mp4
else ffmpeg -v error -y -framerate 12 -pattern_type glob -i "$d/f*.png" -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:mb_size=8:search_param=16:vsbmc=0,$V,tpad=stop_mode=clone:stop=14" -pix_fmt yuv420p -crf 17 -movflags +faststart $o/$k.mp4; fi
echo $k $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $o/$k.mp4); done
