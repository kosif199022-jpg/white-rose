"""Render one wet-ink simulation as a local production shot."""
import hashlib
import json
import math
from pathlib import Path
import tempfile

from .ink_sim import InkTank, ink_sim_plan
from .local_edit import run_tool

PAPER = (247, 239, 218)
PIGMENT = (16, 40, 56)


def _color(spec, key, default):
    rgb = spec.get(key, default)
    if (not isinstance(rgb, (list, tuple)) or len(rgb) != 3
            or any(type(c) is not int or not 0 <= c <= 255 for c in rgb)):
        raise ValueError(f"{key} must contain three RGB integers")
    return tuple(rgb)


def _validated(spec):
    if not isinstance(spec, dict):
        raise ValueError("ink shot needs a JSON object")
    keys = {"size", "drops", "strokes", "steps", "dt", "viscosity",
            "diffusion", "edge_strength"}
    if spec.keys() - keys - {"paper", "pigment"}:
        raise ValueError("unknown ink shot option")
    plan = ink_sim_plan(**{key: spec[key] for key in keys & spec.keys()})
    if not plan["ok"]:
        raise ValueError("; ".join(plan["errors"]))
    size = plan["size"]
    if not 1 <= plan["steps"] <= 96 or not 0 < plan["dt"] <= 1:
        raise ValueError("ink shot needs 1–96 steps and dt in (0, 1]")
    if any(not 0 <= plan[k] <= 1 for k in ("viscosity", "diffusion", "edge_strength")):
        raise ValueError("ink coefficients must be in [0, 1]")
    def brush(mark):
        if not .5 <= mark["radius"] <= size or not 0 < mark["amount"] <= 4:
            raise ValueError("invalid ink radius or amount")
    def point(x, y):
        if not (0 <= x < size and 0 <= y < size):
            raise ValueError("ink points must lie on the paper")
    work = len(plan["drops"])
    for d in plan["drops"]:
        brush(d)
        point(d["x"], d["y"])
        if max(abs(d["push_x"]), abs(d["push_y"])) > 4:
            raise ValueError("ink push must be in [-4, 4]")
    for s in plan["strokes"]:
        brush(s)
        for x, y in s["points"]:
            point(x, y)
        for a, b in zip(s["points"], s["points"][1:]):
            work += 1 + max(1, math.ceil(math.dist(a, b) / s["radius"]))
    if not 0 < work * size * size <= 2_000_000:
        raise ValueError("ink shot needs marks within the rendering budget")
    paper, pigment = _color(spec, "paper", PAPER), _color(spec, "pigment", PIGMENT)
    if paper == pigment:
        raise ValueError("paper and pigment must differ")
    return plan, paper, pigment


def canvases(spec, *, width, height, frames):
    """Yield (simulation step, mass, RGB canvas, optional final grid digest)."""
    from PIL import Image

    if (any(type(v) is not int for v in (width, height, frames))
            or not (64 <= width <= 1080 and 64 <= height <= 1920 and 12 <= frames <= 96)
            or width % 2 or height % 2 or width * height * frames > 80_000_000):
        raise ValueError("ink shot exceeds canvas or frame limits")
    plan, paper, pigment = _validated(spec)
    n = plan["size"]
    tank = InkTank(n, plan["viscosity"], plan["diffusion"])
    for d in plan["drops"]:
        tank.drop(d["x"], d["y"], d["radius"], d["amount"],
                  push=(d["push_x"], d["push_y"]))
    for s in plan["strokes"]:
        tank.stroke(s["points"], s["radius"], s["amount"])
    mass = tank.mass()
    exposure = tank.peak()
    if mass <= 0 or exposure <= 0:
        raise ValueError("ink shot must deposit pigment")
    started = 0
    side = min(width, height)
    xy = ((width - side) // 2, (height - side) // 2)
    for frame in range(frames):
        step = frame * plan["steps"] // (frames - 1)
        while started < step:
            tank.step(plan["dt"])
            started += 1
        now = tank.mass()
        if abs(now - mass) > mass * 1e-8:
            raise ValueError("ink shot lost pigment mass")
        grid = tank.edge_darkening(plan["edge_strength"])
        rgb = bytearray()
        for row in grid:
            for density in row:
                a = min(1.0, max(0.0, density / exposure))
                rgb.extend(round(p + (q - p) * a) for p, q in zip(paper, pigment))
        patch = Image.frombytes("RGB", (n, n), bytes(rgb))
        canvas = Image.new("RGB", (width, height), paper)
        canvas.paste(patch.resize((side, side), Image.Resampling.BILINEAR), xy)
        digest = None
        if frame == frames - 1:
            rounded = [[round(v, 6) for v in row] for row in tank.ink]
            digest = hashlib.sha256(json.dumps(rounded, sort_keys=True).encode()).hexdigest()
        yield step, now, canvas, digest


def render(spec, output, *, width, height, fps, frames, ff):
    if type(fps) is not int or not 12 <= fps <= 30:
        raise ValueError("ink shot needs 12–30 fps")
    steps, hashes = [], []
    minimum, maximum = float("inf"), 0
    output = Path(output)
    with tempfile.TemporaryDirectory(prefix="ink-shot-", dir=output.parent) as folder:
        for i, (step, mass, image, digest) in enumerate(canvases(
                spec, width=width, height=height, frames=frames)):
            steps.append(step)
            minimum, maximum = min(minimum, mass), max(maximum, mass)
            hashes.append(hashlib.sha256(image.tobytes()).hexdigest())
            image.save(Path(folder) / f"frame-{i:03}.png", compress_level=1)
        if len(set(hashes)) < 2:
            raise ValueError("ink shot has no visible evolution")
        run_tool(ff, ["-v", "error", "-nostdin", "-protocol_whitelist", "file",
                      "-f", "image2", "-framerate", str(fps), "-start_number", "0",
                      "-i", str(Path(folder) / "frame-%03d.png"), "-frames:v", str(frames),
                      "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                      "-pix_fmt", "yuv420p", "-threads", "2", str(output)], timeout=120)
    return {"simulation_steps_by_frame": steps, "unique_source_canvases": len(set(hashes)),
            "final_grid_sha256": digest, "max_mass_drift": maximum - minimum,
            "canvas_sequence_sha256": hashlib.sha256("".join(hashes).encode()).hexdigest()}
