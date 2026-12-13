"""Demo for the react-three-rapier lesson: a falling-balls scene, planned
with the Living Pen's own Rapier-style planner (engine/rapier_physics.py).

The scene mirrors the wrapper's canonical example -- a <Physics> world
with a floor, several <RigidBody> balls with different restitution, and
one crate -- but runs here as pure Python + Pillow, because the real
@react-three/rapier needs Node + React + a browser (WASM). The mapping
is spelled out in the lesson file next to this demo.

Outputs (in this directory):
  react_three_rapier_demo.gif   -- 5 s, 30 fps, 640x480
  react_three_rapier_demo.png   -- last frame poster
Checks printed: energy never increases, nothing sinks below the floor,
no circle overlap beyond 2 cm, and at least 3 bodies settle.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.abspath(os.path.join(HERE, "..", "..", "engine"))
if ENGINE not in sys.path:
    sys.path.insert(0, ENGINE)

from rapier_physics import World  # noqa: E402  (planner, not Rapier itself)

W, H = 640, 480
SCALE = 60.0            # pixels per world unit
ORIGIN_X, ORIGIN_Y = W // 2, H - 60   # world (0,0) on screen
FPS = 30
SECONDS = 5
COLORS = {
    "red": (214, 48, 49), "gold": (212, 175, 55), "blue": (52, 120, 198),
    "green": (39, 174, 96), "purple": (142, 68, 173),
    "crate": (150, 100, 50),
}


def to_screen(x, y):
    return (ORIGIN_X + x * SCALE, ORIGIN_Y - y * SCALE)


def build_world():
    """<Physics gravity={[0,-9.81,0]}> with a floor and two side walls."""
    world = World(gravity=(0.0, -9.81), time_step=1.0 / 60.0, ground_y=0.0)
    events = []
    # <RigidBody colliders="ball" restitution={...}> balls
    for name, pos, r, restitution in [
        ("red", (0.0, 5.0), 0.35, 0.55),
        ("gold", (0.9, 6.0), 0.30, 0.70),
        ("blue", (-0.9, 5.5), 0.28, 0.45),
        ("green", (0.4, 7.0), 0.22, 0.60),
        ("purple", (-0.4, 6.5), 0.25, 0.50),
    ]:
        ball = world.add_ball(pos, r=r, restitution=restitution,
                              friction=0.4, name=name)
        ball.on_collision_enter = (
            lambda other, pt, n=name: events.append(
                (n, other.name if other else "floor")))
    # <RigidBody type="fixed"> crate + side walls (keep balls in frame)
    world.add_box((-1.6, 4.0), hx=0.35, hy=0.35, type="fixed",
                  restitution=0.3, name="crate")
    world.add_box((-4.6, 4.0), hx=0.2, hy=4.0, type="fixed", name="wall_L")
    world.add_box((4.6, 4.0), hx=0.2, hy=4.0, type="fixed", name="wall_R")
    return world, events


def draw_frame(world):
    img = Image.new("RGB", (W, H), (16, 18, 28))
    d = ImageDraw.Draw(img)
    # floor
    d.rectangle([0, ORIGIN_Y, W, H], fill=(40, 44, 52))
    d.line([0, ORIGIN_Y, W, ORIGIN_Y], fill=(212, 175, 55), width=3)
    for body in world.bodies:
        x, y = to_screen(*body.pos)
        if body.shape.kind == "circle":
            r = body.shape.r * SCALE
            d.ellipse([x - r, y - r, x + r, y + r],
                      fill=COLORS.get(body.name, (200, 200, 200)),
                      outline=(255, 255, 255), width=2)
        else:
            hx, hy = body.shape.hx * SCALE, body.shape.hy * SCALE
            d.rectangle([x - hx, y - hy, x + hx, y + hy],
                        fill=COLORS.get(body.name, (120, 120, 120)),
                        outline=(255, 255, 255), width=2)
    return img


def main():
    world, events = build_world()
    e0 = world.total_energy()
    frames = []
    steps_per_frame = int((1.0 / FPS) / world.time_step)
    for _ in range(FPS * SECONDS):
        for _ in range(steps_per_frame):
            world.step()
        frames.append(draw_frame(world))
    e1 = world.total_energy()
    pen = world.max_ground_penetration()
    overlap = world.max_overlap()
    settled = sum(1 for b in world.bodies
                  if b.type == "dynamic" and b.sleeping)
    gif_path = os.path.join(HERE, "react_three_rapier_demo.gif")
    png_path = os.path.join(HERE, "react_three_rapier_demo.png")
    frames[0].save(gif_path, save_all=True, append_images=frames[1:],
                   duration=int(1000 / FPS), loop=0)
    frames[-1].save(png_path)
    print(f"frames: {len(frames)} ({SECONDS}s at {FPS} fps, {W}x{H})")
    print(f"energy: {e0:.2f} -> {e1:.2f} (increased: {e1 > e0 + 1e-6})")
    print(f"max ground penetration: {pen:.6f}")
    print(f"max circle overlap: {overlap:.6f}")
    print(f"collision events: {world.collision_count} "
          f"(callbacks fired: {len(events)})")
    print(f"settled bodies: {settled}/6 dynamic")
    print(f"final positions: "
          f"{ {b.name: (round(float(b.pos[0]), 2), round(float(b.pos[1]), 2)) for b in world.bodies if b.type == 'dynamic'} }")
    print(f"saved: {gif_path}")
    print(f"saved: {png_path}")
    assert e1 <= e0 + 1e-6, "energy increased"
    assert pen <= 1e-6, "body sank below the floor"
    assert overlap <= 0.02, "bodies overlap too much"
    assert settled >= 3, "bodies never settled"
    assert len(events) > 0, "no collision callbacks fired"
    print("react-three-rapier demo: ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
