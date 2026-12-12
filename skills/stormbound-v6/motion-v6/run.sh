#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p pre
if [ "${BAKED:-0}" = 1 ]; then
  gcc -O3 -shared -fPIC water.c -lm -o water.so
else
  sh extra.sh
fi
python3 film.py
[ -z "${TEST:-}" ] || exit 0
sh verify.sh
