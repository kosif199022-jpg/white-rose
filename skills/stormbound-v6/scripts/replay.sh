#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
src=references/Stormbound-V6.mp4
python3 scripts/check.py
case "${1:-extract}" in
extract)
 ffmpeg -n -v error -i "$src" -vf 'trim=start_frame=96:end_frame=188,setpts=PTS-STARTPTS' -an -c:v libx264 -crf 15 roar-reference.mp4 ;;
rebuild)
 test ! -e rebuilt.mp4
 python3 -c 'import cv2,numpy'
 sh references/Roar/render.sh
 ffmpeg -n -v error -i "$src" -i references/Roar/roar.mp4 -filter_complex '[0:v]split=2[x][y];[x]trim=end_frame=96,setpts=PTS-STARTPTS[a];[1:v]trim=end_frame=92,setpts=PTS-STARTPTS[b];[y]trim=start_frame=188,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]' -map '[v]' -map 0:a:0 -c:a copy -c:v libx264 -crf 16 -pix_fmt yuv420p rebuilt.mp4
 python3 scripts/check.py rebuilt.mp4 420 48 ;;
*) exit 2 ;;
esac
