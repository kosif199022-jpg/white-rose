"""Cast registry: recurring characters as prompt words + lessons (never face images or private links).

    from living_pen.cast import load, prompt
    c = load("el-ragel-wel-sit"); p = prompt(c, "They sit on old stone stairs ...", mood="golden hour")
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def ids():
    return sorted(f[:-5].replace("_", "-") for f in os.listdir(HERE) if f.endswith(".json"))


def load(cast_id):
    p = os.path.join(HERE, cast_id.replace("-", "_") + ".json")
    if not os.path.isfile(p):
        raise KeyError(f"unknown cast {cast_id!r}; known: {ids()}")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def prompt(cast, scene, mood=""):
    """Full image prompt: the fixed character words, then the scene, the mood and the no-text tail."""
    head = cast["prompt_head"].format(**cast["characters"])
    return head + scene.strip() + (" " + mood.strip() if mood else "") + cast["prompt_tail"]
