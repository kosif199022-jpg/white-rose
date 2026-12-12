#!/bin/sh
set -eu
cd "$(dirname "$0")"
for tool in python3 node npm pmpost upmpost ffmpeg ffprobe g++ gcc java texlua tclsh perl sha256sum; do
  command -v "$tool" >/dev/null || { echo "Missing: $tool"; exit 1; }
done
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install --only-binary=:all: -r requirements.txt
python3 -m pip check
npm ci --prefix runtime --ignore-scripts --no-audit --no-fund
sh regenerate.sh
sha256sum -c curves.sha256
sh extra.sh
