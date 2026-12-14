#!/bin/bash
set -eo pipefail
mkdir -p clips clean
for k in metro toy aisle hardware; do
 node ip.cjs "$k" "$1" | ffmpeg -v error -y -filter_threads 2 -f rawvideo -pix_fmt rgba -s 1920x1440 -framerate 24 -i - -vf "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p,setsar=1" -an -c:v libx264 -preset veryfast -crf 14 -g 96 -bf 0 -threads 6 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 12288 -force_key_frames 0.5 "$1/$k.mp4"
 echo "$1/$k done"
done
