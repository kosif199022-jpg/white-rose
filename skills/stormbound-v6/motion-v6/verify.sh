set -eu
python3 check.py StarParcel-V6.mp4 528 24 >qa.json
python3 qa_motion.py
ffmpeg -y -v error -i StarParcel-V6.mp4 -vf 'fps=1,scale=240:135,tile=4x6' -frames:v 1 review.jpg
