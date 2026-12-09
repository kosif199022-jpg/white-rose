"""Seeded water reflections in the shared 180×320 design space."""
import math
import random
import sys

rng = random.Random(int(sys.argv[1]))
for i in range(14):
    y = 201 + i * 6.8
    center = 90 + rng.uniform(-11, 11)
    half = 16 + i * 3.2 + rng.uniform(0, 6)
    color = ("#f8b875", "#a06b78", "#586895", "#33476e")[i % 4]
    points = [
        (center - half + 2 * half * p / 18,
         y + math.sin(p / 2 + i) * (1 + .05 * i))
        for p in range(19)
    ]
    print(f"{color} {0.75 + i * .05:.2f} {.29 + i*.019:.4f} {.52 + i*.021:.4f}",
          " ".join(f"{x:.3f} {yy:.3f}" for x, yy in points))
