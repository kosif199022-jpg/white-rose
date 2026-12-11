"""ديمو cannon-es — فيزياء أجسام صلبة (تنفيذنا الخالص بـ numpy).

cannon-es نفسها (pmndrs/cannon-es) مكتبة JavaScript — تحقّقنا منها فعلًا
في Node (انظر الدرس cannon-es.md): كرة تسقط وتستقر عند y = 1.000 تمامًا.
هذا الديمو يعيد بناء المعنى نفسه في Python ليندمج في محرك القلم الحي:
  World (جاذبية -9.82) + Body (كرة ديناميكية، مستوى أرضي ساكن)
  + خطوة زمنية ثابتة 1/60 + تصادم كرة/مستوى مع ارتداد (restitution)
  + قيد مسافة (DistanceConstraint) كبندول بسيط
  + رسم مسار السقوط PNG بـ Pillow.

مطابقة cannon-es: وحدات SI (متر/كغ/ثانية)، mass=0 تعني ساكنًا،
world.step(dt) بخطوة ثابتة، والجسم يستقر عند y = نصف القطر.

التشغيل: python3 cannon_es_demo.py
المخرجات: cannon_es_demo_trajectory.png + cannon_es_demo_result.json
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
G = -9.82          # جاذبية الأرض m/s^2 (مثل World({gravity: (0,-9.82,0)}))
DT = 1.0 / 60.0    # خطوة ثابتة (مثل world.step(1/60))
RESTITUTION = 0.3  # ارتداد الكرة (مثل material restitution)


class Body:
    """جسم صلب مبسّط: موضع + سرعة + كتلة (0 = ساكن، مثل cannon-es)."""

    def __init__(self, mass: float, position, radius: float = 0.0):
        self.mass = mass
        self.type = "static" if mass == 0 else "dynamic"
        self.position = np.array(position, dtype=float)
        self.velocity = np.zeros(3)
        self.radius = radius

    def apply_impulse(self, impulse):
        if self.type == "dynamic":
            self.velocity += np.asarray(impulse, dtype=float) / self.mass


class World:
    """عالم cannon-es مصغّر: جاذبية + خطوة + تصادم كرة/مستوى."""

    def __init__(self, gravity=(0.0, G, 0.0)):
        self.gravity = np.array(gravity, dtype=float)
        self.bodies: list[Body] = []

    def add_body(self, body: Body) -> None:
        self.bodies.append(body)

    def step(self, dt: float = DT) -> None:
        for b in self.bodies:
            if b.type != "dynamic":
                continue
            b.velocity += self.gravity * dt            # تكامل نصف ضمني
            b.position += b.velocity * dt
            # تصادم مع المستوى y=0: الكرة تستقر عند y = نصف قطرها
            if b.position[1] < b.radius:
                b.position[1] = b.radius
                if b.velocity[1] < 0:
                    b.velocity[1] = -b.velocity[1] * RESTITUTION
                    if abs(b.velocity[1]) < 0.05:
                        b.velocity[1] = 0.0


def distance_constraint(a: Body, b: Body, length: float, iters: int = 20):
    """قيد مسافة (DistanceConstraint): صحّح الموضعين ليبقى البعد = length."""
    for _ in range(iters):
        delta = b.position - a.position
        d = float(np.linalg.norm(delta))
        if d < 1e-9:
            return
        corr = delta * (d - length) / d
        wa = 0.0 if a.type == "static" else 1.0 / max(a.mass, 1e-9)
        wb = 0.0 if b.type == "static" else 1.0 / max(b.mass, 1e-9)
        if wa + wb == 0:
            return
        a.position += corr * (wa / (wa + wb))
        b.position -= corr * (wb / (wa + wb))


def draw_trajectory(ys: list[float], path: Path) -> None:
    """ارسم مسار السقوط (y مع الزمن) PNG."""
    img = Image.new("RGB", (640, 360), (16, 18, 28))
    d = ImageDraw.Draw(img)
    d.line([(0, 330), (640, 330)], fill=(90, 90, 90))  # الأرض
    top = max(ys) + 0.5
    pts = [(20 + i * 600 / max(len(ys) - 1, 1),
            330 - (y / top) * 300) for i, y in enumerate(ys)]
    d.line(pts, fill=(212, 175, 55), width=2)
    d.ellipse([pts[-1][0] - 6, pts[-1][1] - 6, pts[-1][0] + 6, pts[-1][1] + 6],
              fill=(212, 175, 55))
    img.save(path)


def main() -> int:
    # --- 1) كرة تسقط من y=10 وتستقر على الأرض (مثال cannon-es الأساسي)
    world = World()
    sphere = Body(mass=5.0, position=(0.0, 10.0, 0.0), radius=1.0)
    ground = Body(mass=0.0, position=(0.0, 0.0, 0.0))  # مستوى ساكن
    world.add_body(sphere)
    world.add_body(ground)
    ys, bounces = [], 0
    prev_vy = 0.0
    for _ in range(240):  # 4 ثوانٍ
        world.step()
        ys.append(float(sphere.position[1]))
        if prev_vy < 0 and sphere.velocity[1] >= 0 and sphere.position[1] <= 1.0:
            bounces += 1
        prev_vy = float(sphere.velocity[1])

    # --- 2) بندول بقيد مسافة: نقطة تثبيت ساكنة + كرة على بُعد 2 م
    anchor = Body(mass=0.0, position=(0.0, 5.0, 0.0))
    bob = Body(mass=1.0, position=(2.0, 5.0, 0.0), radius=0.2)
    w2 = World()
    w2.add_body(anchor)
    w2.add_body(bob)
    bob.velocity = np.array([0.0, 0.0, 1.5])
    dists = []
    for _ in range(120):
        w2.step()
        distance_constraint(anchor, bob, 2.0)
        dists.append(float(np.linalg.norm(bob.position - anchor.position)))

    draw_trajectory(ys, HERE / "cannon_es_demo_trajectory.png")

    # الطاقة قبل أول اصطدام وبعده: الارتداد يبدّد الطاقة (restitution < 1)
    e_start = 5.0 * 9.82 * 10.0
    e_end = 5.0 * 9.82 * ys[-1] + 0.5 * 5.0 * float(sphere.velocity[1]) ** 2
    result = {
        "source": "pmndrs/cannon-es (idea only — our own Python physics)",
        "sphere_rest_y": round(ys[-1], 3),
        "expected_rest_y": 1.0,
        "bounces": bounces,
        "min_y": round(min(ys), 3),
        "energy_start_J": round(e_start, 1),
        "energy_end_J": round(e_end, 1),
        "pendulum_distance_mean": round(float(np.mean(dists)), 4),
        "pendulum_distance_max_dev": round(float(np.max(np.abs(np.array(dists) - 2.0))), 4),
    }
    out = HERE / "cannon_es_demo_result.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    assert abs(ys[-1] - 1.0) < 0.01, ys[-1]      # تستقر عند نصف القطر
    assert bounces >= 1, "no bounce detected"
    assert e_end < e_start, "energy should dissipate"
    assert max(abs(np.array(dists) - 2.0)) < 0.01, dists[-1]
    print("CANNON-ES DEMO PASS: rest y =", round(ys[-1], 3),
          "| bounces =", bounces, "| pendulum length held = 2.0 m")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
