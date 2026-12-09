"""Reproducible one-shot graphic sparks in scene coordinates."""
import math
import random
import re


def _num(v, label, low, high, integer=False):
    if (type(v) is not int if integer else type(v) not in (int, float)) or not low <= v <= high:
        raise ValueError(f"spark_burst {label} must be in [{low}, {high}]")
    return v


def prepare(options, width, height, frames):
    keys = {"x", "y", "frame", "duration", "count", "seed", "spread", "color"}
    if not isinstance(options, dict) or set(options) != keys:
        raise ValueError("spark_burst requires x, y, frame, duration, count, seed, spread and color")
    x = _num(options["x"], "x", 0, width - 1)
    y = _num(options["y"], "y", 0, height - 1)
    frame = _num(options["frame"], "frame", 0, frames - 2, True)
    duration = _num(options["duration"], "duration", 4, frames - frame, True)
    count = _num(options["count"], "count", 1, 64, True)
    seed = _num(options["seed"], "seed", 0, 2**32 - 1, True)
    spread = _num(options["spread"], "spread", 4, min(width, height) * .8)
    value = options["color"]
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("spark_burst color must be #RRGGBB")
    rgb = tuple(int(value[i:i+2], 16) for i in (1, 3, 5))
    rng = random.Random(seed)
    particles = []
    for i in range(count):
        angle = math.tau * (i + rng.uniform(-.35, .35)) / count
        speed = rng.uniform(.40, 1.05)
        particles.append((math.cos(angle) * speed, math.sin(angle) * speed,
                          .14 * rng.random(), rng.uniform(.78, 1.0),
                          rng.uniform(.83, 1.0)))
    report = {"space": "scene", "x": x, "y": y, "frame": frame,
              "duration": duration, "count": count, "seed": seed,
              "spread": spread, "color": value.lower()}
    return report, rgb, particles


def apply(pixels, width, height, frame, prepared):
    report, rgb, particles = prepared
    i = frame - report["frame"]
    if i < 0 or i >= report["duration"]:
        return pixels
    t = i / report["duration"]
    cx, cy, scale = report["x"], report["y"], report["spread"]
    lights = {}

    def add(x, y, intensity):
        if 0 <= x < width and 0 <= y < height:
            offset = (y * width + x) * 3
            lights[offset] = min(1, lights.get(offset, 0) + intensity)

    for vx, vy, delay, end, power in particles:
        if not delay <= t < end:
            continue
        age = (t - delay) / (end - delay)
        fade = power * min(1, .60 + 7 * age) * (1 - age)**1.45
        def point(a):
            drift = 1 - (1 - a)**2
            return cx + scale * vx * drift, cy + scale * (vy * drift + .32 * a*a)
        x, y = point(age)
        tx, ty = point(max(0, age - .095))
        n = min(9, max(1, math.ceil(math.hypot(x - tx, y - ty))))
        for h in range(n + 1):
            p = h / n
            add(round(x + (tx - x) * p), round(y + (ty - y) * p), fade * (1 - .8 * p))
        ix, iy = round(x), round(y)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            add(ix + dx, iy + dy, fade * .27)

    if not lights:
        return pixels
    result = bytearray(pixels)
    for offset, opacity in lights.items():
        for c, component in enumerate(rgb):
            result[offset + c] = min(255, result[offset + c] + round(opacity * component))
    return bytes(result)
