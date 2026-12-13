"""Rapier-style 2D physics planner for the Living Pen (pure Python).

**This is NOT the Rapier engine itself.** Rapier (dimforge/rapier) is a
Rust/WASM physics engine; ``@react-three/rapier`` runs it inside a
browser/Node + React Three Fiber pipeline. What lives here is a small,
from-scratch, deterministic 2-D re-implementation of the *ideas* Rapier
exposes through that wrapper -- a ``World`` holding ``RigidBody`` objects
with circle/rectangle colliders, gravity, restitution, friction, impulse
solving, fixed time steps, sleep and collision-event callbacks -- written
so the Pen can plan and preview falling/colliding motion offline, with
only numpy + Pillow. No ``cv2`` is used. No code was copied from Rapier
or from ``@react-three/rapier``; the API names (``Physics``/``RigidBody``/
``applyImpulse``/``onCollisionEnter`` ...) are mirrored only as *names*,
because that is the vocabulary the lesson teaches.

Conventions (mirroring the wrapper):
- ``World`` == ``<Physics>``: owns gravity, the fixed ``timeStep``
  (default 1/60, like the wrapper), the body list, and stepping.
- ``RigidBody`` == ``<RigidBody>``: ``type`` is ``"dynamic"`` (default),
  ``"fixed"`` (never moves, like a floor) or ``"kinematic"`` (moved only
  by explicit velocity). ``restitution`` (bounciness) and ``friction``
  live on the body, as in the wrapper's props.
- Colliders are shapes attached to a body: ``Circle`` (``BallCollider``)
  and ``Box`` (``CuboidCollider``, axis-aligned here -- the 2-D planner
  has no rotation, so boxes stay axis-aligned).
- ``apply_impulse`` / ``add_force`` mirror the wrapper's
  ``applyImpulse`` / ``addForce``; ``on_collision_enter`` mirrors the
  ``onCollisionEnter`` prop.
- ``take_snapshot`` / ``restore_snapshot`` mirror ``world.takeSnapshot``.

Physics (simplified, documented limits):
- Semi-implicit Euler integration, fixed step, with substeps.
- Circle-circle and circle-box contacts solved with a normal impulse
  (restitution applied only while the pair is approaching) plus a
  Coulomb friction impulse, and Baumgarte-style positional correction
  so bodies do not sink into each other or the floor.
- No rotation/angular dynamics, no joints, no continuous collision
  detection: fast bodies can tunnel at very large steps -- keep
  ``time_step`` small (1/60 or smaller) and speeds modest.
- Energy is *not* conserved by design when restitution < 1 or friction
  > 0: each bounce removes energy. ``check_energy`` verifies it never
  *increases* beyond a small numerical tolerance.
"""

import math

import numpy as np

GRAVITY = (0.0, -9.81)
DEFAULT_TIME_STEP = 1.0 / 60.0


# ---------------------------------------------------------------- shapes
class Circle:
    """A ball collider: radius ``r`` around the body origin."""

    def __init__(self, r):
        if r <= 0:
            raise ValueError("circle radius must be positive")
        self.r = float(r)
        self.kind = "circle"

    def __repr__(self):
        return f"Circle(r={self.r})"


class Box:
    """An axis-aligned cuboid collider: half-extents ``hx`` x ``hy``."""

    def __init__(self, hx, hy):
        if hx <= 0 or hy <= 0:
            raise ValueError("box half-extents must be positive")
        self.hx = float(hx)
        self.hy = float(hy)
        self.kind = "box"

    def __repr__(self):
        return f"Box(hx={self.hx}, hy={self.hy})"


# ---------------------------------------------------------------- bodies
class RigidBody:
    """One physical body: a position, a velocity, a shape, a mass."""

    _next_id = 0

    def __init__(self, position, shape, type="dynamic", mass=1.0,
                 restitution=0.5, friction=0.4, name=None):
        if type not in ("dynamic", "fixed", "kinematic"):
            raise ValueError("type must be dynamic, fixed or kinematic")
        self.id = RigidBody._next_id
        RigidBody._next_id += 1
        self.name = name or f"body_{self.id}"
        self.pos = np.array(position, dtype=float)
        self.vel = np.zeros(2, dtype=float)
        self.shape = shape
        self.type = type
        self.mass = float(mass) if type == "dynamic" else math.inf
        self.inv_mass = 0.0 if type != "dynamic" else 1.0 / float(mass)
        self.restitution = float(restitution)
        self.friction = float(friction)
        self.force = np.zeros(2, dtype=float)
        self.sleeping = False
        self._sleep_timer = 0.0
        self.on_collision_enter = None  # callback(other_body, contact_point)

    # -- wrapper-style API -------------------------------------------------
    def apply_impulse(self, impulse, wake_up=True):
        """One-off push: velocity += impulse / mass (dynamic only)."""
        if self.type != "dynamic":
            return
        if wake_up:
            self.sleeping = False
            self._sleep_timer = 0.0
        self.vel += np.asarray(impulse, dtype=float) * self.inv_mass

    def add_force(self, force):
        """Continuous force, accumulated until the next step."""
        self.force += np.asarray(force, dtype=float)

    def set_translation(self, position, wake_up=True):
        self.pos = np.array(position, dtype=float)
        if wake_up:
            self.sleeping = False

    def set_velocity(self, velocity, wake_up=True):
        self.vel = np.array(velocity, dtype=float)
        if wake_up:
            self.sleeping = False

    def translation(self):
        return tuple(self.pos)

    def linvel(self):
        return tuple(self.vel)

    # -- internal ----------------------------------------------------------
    def kinetic_energy(self):
        if self.type != "dynamic":
            return 0.0
        return 0.5 * self.mass * float(np.dot(self.vel, self.vel))

    def potential_energy(self, gravity_y):
        if self.type != "dynamic":
            return 0.0
        return self.mass * abs(gravity_y) * float(self.pos[1])


# ---------------------------------------------------------------- world
class World:
    """A 2-D physics world, stepped at a fixed rate like <Physics>."""

    def __init__(self, gravity=GRAVITY, time_step=DEFAULT_TIME_STEP,
                 ground_y=0.0, sleep_speed=0.05, sleep_time=0.5):
        self.gravity = np.array(gravity, dtype=float)
        self.time_step = float(time_step)
        self.ground_y = float(ground_y)
        self.bodies = []
        self.sleep_speed = float(sleep_speed)
        self.sleep_time = float(sleep_time)
        self.step_count = 0
        self.collision_count = 0
        self._contact_pairs = set()  # pairs touching in the previous step

    def add_body(self, body):
        self.bodies.append(body)
        return body

    def add_ball(self, position, r=0.3, **kwargs):
        return self.add_body(RigidBody(position, Circle(r), **kwargs))

    def add_box(self, position, hx=0.5, hy=0.5, **kwargs):
        return self.add_body(RigidBody(position, Box(hx, hy), **kwargs))

    # -- stepping ---------------------------------------------------------
    def step(self, dt=None):
        """Advance the world by one fixed step (substepped if dt given)."""
        dt = self.time_step if dt is None else float(dt)
        sub = max(1, int(math.ceil(dt / (1.0 / 240.0))))
        h = dt / sub
        for _ in range(sub):
            self._substep(h)
        self.step_count += 1

    def _substep(self, h):
        for b in self.bodies:
            if b.type != "dynamic" or b.sleeping:
                continue
            acc = self.gravity + b.force * b.inv_mass
            b.vel += acc * h
            b.pos += b.vel * h
            b.force[:] = 0.0
        self._solve_contacts(h)
        self._update_sleep(h)

    # -- contacts ----------------------------------------------------------
    def _solve_contacts(self, h=1.0 / 240.0):
        current_pairs = set()
        dyn = [b for b in self.bodies if b.type == "dynamic"]
        stat = [b for b in self.bodies if b.type != "dynamic"]
        for i, a in enumerate(dyn):
            for b in dyn[i + 1:]:
                if self._circle_circle(a, b) or self._circle_box_pair(a, b):
                    current_pairs.add((a.id, b.id))
            for b in stat:
                if self._body_vs_static(a, b):
                    current_pairs.add((a.id, b.id))
        # ground plane y = ground_y
        for a in dyn:
            if self._ground_contact(a, h):
                current_pairs.add((a.id, -1))
        new_pairs = current_pairs - self._contact_pairs
        for pair in new_pairs:
            self.collision_count += 1
            a = self._body_by_id(pair[0])
            other = self._body_by_id(pair[1]) if pair[1] >= 0 else None
            if a is not None and a.on_collision_enter is not None:
                a.on_collision_enter(other, tuple(a.pos))
            if other is not None and other.on_collision_enter is not None:
                other.on_collision_enter(a, tuple(other.pos))
        self._contact_pairs = current_pairs

    def _body_by_id(self, body_id):
        for b in self.bodies:
            if b.id == body_id:
                return b
        return None

    def _ground_contact(self, a, h=1.0 / 240.0):
        """Circle vs the infinite floor; boxes rest on their bottom edge."""
        if a.shape.kind == "circle":
            bottom = a.pos[1] - a.shape.r
            if bottom < self.ground_y:
                a.pos[1] = self.ground_y + a.shape.r
                if a.vel[1] < 0:
                    a.vel[1] = -a.vel[1] * a.restitution
                    a.vel[0] *= max(0.0, 1.0 - a.friction * 0.1)
                    if abs(a.vel[1]) < 0.05:
                        a.vel[1] = 0.0
                return True
            if bottom <= self.ground_y + 0.005 and abs(a.vel[1]) < 0.1:
                # rolling/sliding friction while resting on the floor
                a.vel[0] *= max(0.0, 1.0 - a.friction * 3.0 * h)
                if abs(a.vel[0]) < 0.01:
                    a.vel[0] = 0.0
                return True
        else:
            bottom = a.pos[1] - a.shape.hy
            if bottom < self.ground_y:
                a.pos[1] = self.ground_y + a.shape.hy
                if a.vel[1] < 0:
                    a.vel[1] = -a.vel[1] * a.restitution
                    a.vel[0] *= max(0.0, 1.0 - a.friction * 0.1)
                    if abs(a.vel[1]) < 0.05:
                        a.vel[1] = 0.0
                return True
            if bottom <= self.ground_y + 0.005 and abs(a.vel[1]) < 0.1:
                a.vel[0] *= max(0.0, 1.0 - a.friction * 3.0 * h)
                if abs(a.vel[0]) < 0.01:
                    a.vel[0] = 0.0
                return True
        return False

    def _circle_circle(self, a, b):
        if a.shape.kind != "circle" or b.shape.kind != "circle":
            return False
        delta = b.pos - a.pos
        dist = float(np.linalg.norm(delta))
        min_dist = a.shape.r + b.shape.r
        if dist >= min_dist or dist == 0.0:
            return False
        normal = delta / dist
        self._resolve_pair(a, b, normal, min_dist - dist, b.pos - normal * b.shape.r)
        return True

    def _circle_box_pair(self, a, b):
        """Circle vs box when both are dynamic (box treated as AABB)."""
        circle, box = (a, b) if a.shape.kind == "circle" else (b, a)
        if box.shape.kind != "box":
            return False
        closest = np.array([
            min(max(circle.pos[0], box.pos[0] - box.shape.hx),
                box.pos[0] + box.shape.hx),
            min(max(circle.pos[1], box.pos[1] - box.shape.hy),
                box.pos[1] + box.shape.hy),
        ])
        delta = circle.pos - closest
        dist = float(np.linalg.norm(delta))
        if dist >= circle.shape.r or dist == 0.0:
            return False
        normal = delta / dist  # from box toward circle
        # impulse direction is from a toward b in _resolve_pair; flip here
        self._resolve_pair(box, circle, -normal,
                           circle.shape.r - dist, closest)
        return True

    def _body_vs_static(self, a, s):
        """Dynamic body vs a fixed/kinematic body (circle or box)."""
        if s.shape.kind == "box" and a.shape.kind == "circle":
            closest = np.array([
                min(max(a.pos[0], s.pos[0] - s.shape.hx),
                    s.pos[0] + s.shape.hx),
                min(max(a.pos[1], s.pos[1] - s.shape.hy),
                    s.pos[1] + s.shape.hy),
            ])
            delta = a.pos - closest
            dist = float(np.linalg.norm(delta))
            if dist >= a.shape.r:
                return False
            if dist == 0.0:  # centre inside the box: push up out of it
                a.pos[1] = s.pos[1] + s.shape.hy + a.shape.r
                a.vel[1] = abs(a.vel[1]) * a.restitution
                return True
            normal = delta / dist
            self._resolve_vs_static(a, normal, a.shape.r - dist, closest)
            return True
        if s.shape.kind == "circle" and a.shape.kind == "circle":
            delta = a.pos - s.pos
            dist = float(np.linalg.norm(delta))
            min_dist = a.shape.r + s.shape.r
            if dist >= min_dist or dist == 0.0:
                return False
            normal = delta / dist
            self._resolve_vs_static(a, normal, min_dist - dist,
                                    s.pos + normal * s.shape.r)
            return True
        return False

    def _resolve_pair(self, a, b, normal, penetration, point):
        """Impulse + positional correction between two dynamic bodies."""
        total_inv = a.inv_mass + b.inv_mass
        if total_inv == 0.0:
            return
        # positional correction, split by inverse mass
        correction = normal * (penetration / total_inv * 0.8)
        a.pos -= correction * a.inv_mass
        b.pos += correction * b.inv_mass
        rel_vel = b.vel - a.vel
        vn = float(np.dot(rel_vel, normal))
        if vn < 0:
            e = min(a.restitution, b.restitution)
            j = -(1.0 + e) * vn / total_inv
            impulse = normal * j
            a.vel -= impulse * a.inv_mass
            b.vel += impulse * b.inv_mass
            # Coulomb friction on the tangent
            tangent = np.array([-normal[1], normal[0]])
            vt = float(np.dot(rel_vel, tangent))
            mu = math.sqrt(a.friction * b.friction)
            jt = -vt / total_inv
            jt = max(-mu * j, min(mu * j, jt))
            a.vel -= tangent * jt * a.inv_mass
            b.vel += tangent * jt * b.inv_mass

    def _resolve_vs_static(self, a, normal, penetration, point):
        a.pos += normal * penetration
        vn = float(np.dot(a.vel, normal))
        if vn < 0:
            a.vel -= normal * (1.0 + a.restitution) * vn
            tangent = np.array([-normal[1], normal[0]])
            vt = float(np.dot(a.vel, tangent))
            a.vel -= tangent * vt * min(1.0, a.friction * 0.2)
            if abs(float(np.dot(a.vel, normal))) < 0.05:
                a.vel -= normal * float(np.dot(a.vel, normal))

    def _update_sleep(self, h):
        for b in self.bodies:
            if b.type != "dynamic":
                continue
            speed = float(np.linalg.norm(b.vel))
            if speed < self.sleep_speed and abs(b.pos[1]
                    - self._rest_height(b)) < 0.02:
                b._sleep_timer += h
                if b._sleep_timer >= self.sleep_time:
                    b.sleeping = True
                    b.vel[:] = 0.0
            else:
                b._sleep_timer = 0.0

    def _rest_height(self, b):
        if b.shape.kind == "circle":
            return self.ground_y + b.shape.r
        return self.ground_y + b.shape.hy

    # -- energy / checks ----------------------------------------------------
    def total_energy(self):
        gy = abs(float(self.gravity[1]))
        return sum(b.kinetic_energy() + b.potential_energy(gy)
                   for b in self.bodies)

    def max_ground_penetration(self):
        """Largest amount any body dips below the floor (0 if none)."""
        worst = 0.0
        for b in self.bodies:
            if b.type != "dynamic":
                continue
            bottom = (b.pos[1] - b.shape.r if b.shape.kind == "circle"
                      else b.pos[1] - b.shape.hy)
            worst = max(worst, self.ground_y - bottom)
        return worst

    def max_overlap(self):
        """Largest circle-circle overlap (0 if none)."""
        worst = 0.0
        dyn = [b for b in self.bodies
               if b.type == "dynamic" and b.shape.kind == "circle"]
        for i, a in enumerate(dyn):
            for b in dyn[i + 1:]:
                dist = float(np.linalg.norm(b.pos - a.pos))
                worst = max(worst, a.shape.r + b.shape.r - dist)
        return worst

    # -- snapshots -----------------------------------------------------------
    def take_snapshot(self):
        return [(b.id, tuple(b.pos), tuple(b.vel), b.sleeping)
                for b in self.bodies]

    def restore_snapshot(self, snapshot):
        by_id = {b.id: b for b in self.bodies}
        for body_id, pos, vel, sleeping in snapshot:
            b = by_id.get(body_id)
            if b is not None:
                b.pos = np.array(pos, dtype=float)
                b.vel = np.array(vel, dtype=float)
                b.sleeping = sleeping


# ---------------------------------------------------------------- demo
def build_demo_world():
    """Five balls dropped from staggered heights + one box, like the
    <Physics> scene in the react-three-rapier lesson demo."""
    world = World(gravity=(0.0, -9.81), time_step=1.0 / 60.0, ground_y=0.0)
    events = []
    specs = [
        ("red", (0.0, 5.0), 0.35, 0.55, 0.4),
        ("gold", (0.9, 6.0), 0.30, 0.70, 0.3),
        ("blue", (-0.9, 5.5), 0.28, 0.45, 0.5),
        ("green", (0.4, 7.0), 0.22, 0.60, 0.35),
        ("purple", (-0.4, 6.5), 0.25, 0.50, 0.45),
    ]
    for name, pos, r, restitution, friction in specs:
        ball = world.add_ball(pos, r=r, restitution=restitution,
                              friction=friction, name=name)
        ball.on_collision_enter = (
            lambda other, pt, n=name: events.append((n, other.name
                                                     if other else "floor")))
    world.add_box((-1.6, 4.0), hx=0.35, hy=0.35, restitution=0.3,
                  friction=0.6, name="crate")
    return world, events


def run_checks():
    """Drop the demo scene for 6 s and verify physics invariants."""
    world, events = build_demo_world()
    e0 = world.total_energy()
    for _ in range(360):  # 6 s at 60 Hz
        world.step()
    e1 = world.total_energy()
    pen = world.max_ground_penetration()
    overlap = world.max_overlap()
    settled = sum(1 for b in world.bodies
                  if b.type == "dynamic" and b.sleeping)
    return {
        "energy_initial": e0,
        "energy_final": e1,
        "energy_increased": e1 > e0 + 1e-6,
        "max_ground_penetration": pen,
        "max_circle_overlap": overlap,
        "collision_events": world.collision_count,
        "callback_events": len(events),
        "bodies_settled": settled,
        "bodies_total": sum(1 for b in world.bodies
                            if b.type == "dynamic"),
        "final_positions": {b.name: (round(float(b.pos[0]), 3),
                                     round(float(b.pos[1]), 3))
                            for b in world.bodies},
    }


if __name__ == "__main__":
    results = run_checks()
    for key, value in results.items():
        print(f"{key}: {value}")
    assert not results["energy_increased"], "energy grew -- solver bug"
    assert results["max_ground_penetration"] <= 1e-6, "body sank into floor"
    assert results["max_circle_overlap"] <= 0.02, "bodies overlap too much"
    assert results["bodies_settled"] >= 3, "bodies never settled"
    assert results["callback_events"] > 0, "no collision callbacks fired"
    print("rapier_physics checks: ALL PASSED")
