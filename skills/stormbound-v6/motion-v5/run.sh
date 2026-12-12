set -eu
python3 film.py
python3 check.py StarParcel-V5.mp4 384 24 >qa.json
python3 qa_motion.py
ffmpeg -loglevel error -y -i StarParcel-V5.mp4 -vf "select='eq(n,2)+eq(n,6)+eq(n,12)+eq(n,18)+eq(n,24)+eq(n,30)+eq(n,36)+eq(n,47)+eq(n,50)+eq(n,65)+eq(n,78)+eq(n,93)+eq(n,204)+eq(n,209)+eq(n,226)+eq(n,284)+eq(n,312)+eq(n,342)+eq(n,348)+eq(n,375)',scale=320:180,tile=4x5" -frames:v 1 review.jpg
