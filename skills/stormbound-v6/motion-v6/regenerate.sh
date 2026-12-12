#!/bin/sh
set -eu
cd "$(dirname "$0")"
pmpost -ini -interaction=nonstopmode step.mp
upmpost -ini -interaction=nonstopmode lift.mp
runtime/node_modules/.bin/cnako3 neck.nako3 > newneck.tmp
node ruby.cjs
mkdir -p gait/js
node runtime/node_modules/tonyu2-compiler/index.js "$PWD/gait" -r > tonyu-output.log
grep '^GAIT=' tonyu-output.log |cut -c6- >gait.tmp
python3 -c "import json;assert len(json.load(open('newneck.tmp')))==92 and len(json.load(open('gait.tmp')))==24"
mv newneck.tmp newneck.json
mv gait.tmp gait.json
python3 pyxel_tracks.py
runtime/node_modules/.bin/tsc star.ts --target es2022 --outDir build --skipLibCheck
node build/star.js > star.json
