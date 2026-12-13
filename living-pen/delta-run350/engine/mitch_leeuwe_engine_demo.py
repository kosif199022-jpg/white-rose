#!/usr/bin/env python3
"""Render the Mitch Leeuwe engine figures (WAVE-6 worker W6-35).

Calls each new module's renderer and saves the PNGs under
``engine/figures/``. All figures are original code-drawn diagrams built
from the lesson's rules -- no art or text from the book is reproduced.

Run:  PYTHONPATH=engine python3 engine/mitch_leeuwe_engine_demo.py
"""

import os

from PIL import Image

import character_build
import colour
import gesture
import painting
import perspective
import squash_stretch

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")


def save(name, arr):
    # Create figures/ lazily on first save, not at import time, so
    # importing this demo has no filesystem side effects (run 350).
    os.makedirs(FIGDIR, exist_ok=True)
    path = os.path.join(FIGDIR, name)
    Image.fromarray(arr).save(path)
    print("figure:", path, os.path.getsize(path), "bytes")
    return path


def main():
    paths = [
        save("mitch_w6_35_gesture.png", gesture.render_gesture()),
        save("mitch_w6_35_squash_stretch.png",
             squash_stretch.render_squash_stretch()),
        save("mitch_w6_35_sphere_study.png",
             painting.render_sphere_study()),
        save("mitch_w6_35_perspective.png",
             perspective.render_perspective()),
        save("mitch_w6_35_dual_scheme.png",
             colour.render_dual_scheme()),
        save("mitch_w6_35_composition.png",
             colour.render_composition()),
        save("mitch_w6_35_character_joy.png",
             character_build.render_character_build("joy", stretch=1.25)),
        save("mitch_w6_35_character_anger.png",
             character_build.render_character_build("anger", stretch=0.8)),
    ]
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 0, p
    print(f"ALL FIGURES OK — {len(paths)} figures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
