#!/bin/sh
set -eu
# Execute in a fresh output directory with Blender 4.3 and the Python environment active.
src=$(cd "$(dirname "$0")" && pwd)
mkdir -p seq
blender -b --python-exit-code 1 -P "$src/arena.py"
blender -b ThreeTrials.blend --python-exit-code 1 -P "$src/cameras.py"
blender -b Trials-Editable.blend --python-exit-code 1 -P "$src/insert.py"
blender -b Arena-3D.blend --python-exit-code 1 -P "$src/angles.py"
blender -b Arena-3D.blend -o //seq/ -a
python3 "$src/finish.py"
python3 "$src/../director_qa.py" ThreeTrials-3D.mp4 --frames 252 --fps 24 --width 768 --height 432 --planned-cuts 21,69,84,107,152,168,189,237 --image-method "Blender Cycles procedural 3D" --executed bones,geometry,lighting,render,sound --require-bt709 --out audit.json
