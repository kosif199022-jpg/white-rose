"""Godot lesson demo — scene tree + code-driven tweens, re-implemented
in pure Python + Pillow (Godot itself is NOT installed here).

Godot ideas demonstrated (rephrased, original code):
1. A scene is a tree of nodes; a child inherits its parent's transform.
2. Signals decouple nodes: an emitter does not know who listens.
3. A Tween animates a property from a current value to a target over a
   duration with a named transition + ease (TRANS_QUAD/CUBIC/ELASTIC...
   x EASE_IN/OUT/IN_OUT); tweens chain and run in parallel.
4. AnimationPlayer is the authored counterpart: keyframed tracks on a
   visual timeline, for cutscenes and locomotion.

Run:  python3 godot_demo.py
Outputs (next to this file): godot_demo.gif (4 balls, 4 easings),
godot_demo_frames/ (PNGs), godot_scene_tree.txt (the node tree).
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "godot_demo_frames")
os.makedirs(OUT, exist_ok=True)

W, H, FPS, FRAMES = 640, 360, 24, 48
BG = (16, 18, 28)

# ---------------------------------------------------------------- nodes
class Node:
    """A minimal Godot-style node: name, parent, children, local position.

    A node's world position is its local position plus its parent's world
    position — the scene-tree transform inheritance (rule 2).
    """

    def __init__(self, name, x=0.0, y=0.0):
        self.name = name
        self.x, self.y = float(x), float(y)
        self.children = []
        self.parent = None
        self._listeners = {}  # signal name -> [callables]

    def add_child(self, child):
        child.parent = self
        self.children.append(child)
        return child

    def world_pos(self):
        if self.parent is None:
            return (self.x, self.y)
        px, py = self.parent.world_pos()
        return (px + self.x, py + self.y)

    def tree(self, depth=0):
        lines = ["  " * depth + self.name + " (%.0f, %.0f)" % self.world_pos()]
        for c in self.children:
            lines.append(c.tree(depth + 1))
        return "\n".join(lines)

    # --- signals (rule 3): emit without knowing who listens
    def connect(self, signal, callback):
        self._listeners.setdefault(signal, []).append(callback)

    def emit(self, signal, *args):
        for cb in self._listeners.get(signal, []):
            cb(*args)


# ---------------------------------------------------------------- tween
def ease(trans, ease_type, t):
    """Godot Tween easing: transition x ease, t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    if trans == "linear":
        return t
    if trans == "quad":
        f = {"in": lambda u: u * u,
             "out": lambda u: 1 - (1 - u) ** 2,
             "in_out": lambda u: 2 * u * u if u < 0.5 else 1 - (-2 * u + 2) ** 2 / 2}[ease_type]
        return f(t)
    if trans == "cubic":
        f = {"in": lambda u: u ** 3,
             "out": lambda u: 1 - (1 - u) ** 3,
             "in_out": lambda u: 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2}[ease_type]
        return f(t)
    if trans == "elastic" and ease_type == "out":
        if t in (0.0, 1.0):
            return t
        return math.pow(2, -10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1
    if trans == "bounce" and ease_type == "out":
        n1, d1 = 7.5625, 2.75
        if t < 1 / d1:
            return n1 * t * t
        if t < 2 / d1:
            t -= 1.5 / d1
            return n1 * t * t + 0.75
        if t < 2.5 / d1:
            t -= 2.25 / d1
            return n1 * t * t + 0.9375
        t -= 2.625 / d1
        return n1 * t * t + 0.984375
    raise ValueError("unsupported trans/ease: %s/%s" % (trans, ease_type))


class Tween:
    """A code-driven tween: property from -> to over N frames.

    ``chain`` appends a step after this one; ``parallel`` runs steps
    together. Mirrors create_tween().tween_property() / .set_parallel().
    """

    def __init__(self, target, prop, start, end, frames, trans="quad", ease_type="out"):
        self.target, self.prop = target, prop
        self.start, self.end, self.frames = start, end, frames
        self.trans, self.ease_type = trans, ease_type
        self._next = []
        self._parallel = []

    def chain(self, other):
        self._next.append(other)
        return self

    def parallel(self, other):
        self._parallel.append(other)
        return self

    def value_at(self, frame):
        if frame <= 0:
            return self.start
        if frame >= self.frames:
            base = self.end
            # chained steps continue after this one ends
            rest = frame - self.frames
            for nxt in self._next:
                base = nxt.value_at(rest)
                rest -= nxt.frames
            return base
        return self.start + (self.end - self.start) * ease(self.trans, self.ease_type, frame / self.frames)


def build_scene():
    """A reel scene as a node tree: Root -> Camera, Character -> Sprite, FX."""
    root = Node("ReelRoot")
    camera = root.add_child(Node("Camera2D", 320, 180))
    character = root.add_child(Node("Character", 100, 200))
    sprite = character.add_child(Node("Sprite2D", 0, -40))
    fx = root.add_child(Node("Particles2D", 320, 60))
    return root, camera, character, sprite, fx


def main():
    root, camera, character, sprite, fx = build_scene()
    tree_text = root.tree()
    with open(os.path.join(HERE, "godot_scene_tree.txt"), "w", encoding="utf-8") as f:
        f.write(tree_text + "\n")
    # Transform inheritance check: sprite world pos = char + sprite local.
    assert sprite.world_pos() == (100, 160), sprite.world_pos()

    # Signals: character emits "landed"; FX and the squash handler both
    # connect to the CHARACTER's signal — the emitter knows neither.
    events = []
    character.connect("landed", lambda: events.append("particles burst"))
    character.connect("landed", lambda: events.append("character squash"))
    character.emit("landed")
    assert events == ["particles burst", "character squash"], events

    # Four balls, one easing each, same start/end/duration — the visual
    # proof that easing, not distance, decides how motion feels.
    lanes = [
        ("linear", "linear", (200, 200, 200)),
        ("quad_out", "quad", (212, 175, 55)),
        ("cubic_in_out", "cubic", (120, 180, 255)),
        ("bounce_out", "bounce", (90, 200, 120)),
    ]
    ease_map = {"linear": "in", "quad": "out", "cubic": "in_out", "bounce": "out"}
    tweens = [Tween(None, "x", 60.0, 580.0, FRAMES - 1, tr, ease_map[tr]) for _, tr, _ in lanes]
    frames = []
    for i in range(FRAMES):
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        for lane, (label, _tr, color) in enumerate(lanes):
            y = 60 + lane * 80
            x = tweens[lane].value_at(i)
            d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=color)
            d.text((8, y - 6), label, fill=(200, 200, 200))
        frames.append(img)
        img.save(os.path.join(OUT, "frame_%02d.png" % i))
    frames[0].save(os.path.join(HERE, "godot_demo.gif"), save_all=True,
                    append_images=frames[1:], duration=1000 // FPS, loop=0)

    # Verification: all balls start together and arrive together...
    assert all(abs(tw.value_at(0) - 60.0) < 1e-9 for tw in tweens)
    assert all(abs(tw.value_at(FRAMES - 1) - 580.0) < 1e-9 for tw in tweens)
    # ...but mid-flight they differ: quad_out is ahead of linear at 25%.
    assert tweens[1].value_at(12) > tweens[0].value_at(12)
    # ...and bounce overshoots/settles: at frame 40 it is past 94% of the way.
    assert tweens[3].value_at(40) > 60 + 0.94 * 520
    # Pixel check: frame 0 has the grey linear ball at x=60, y=60.
    assert frames[0].getpixel((60, 60)) == (200, 200, 200)
    assert frames[FRAMES - 1].getpixel((580, 300)) == (90, 200, 120)
    print("godot demo OK: %d frames %dx%d, %d PNGs + gif" % (FRAMES, W, H, FRAMES))
    print("scene tree:\n" + tree_text)
    print("signals fired:", events)
    print("x at frame 12 — linear %.0f, quad_out %.0f, cubic_in_out %.0f, bounce %.0f"
          % tuple(tw.value_at(12) for tw in tweens))


if __name__ == "__main__":
    main()
