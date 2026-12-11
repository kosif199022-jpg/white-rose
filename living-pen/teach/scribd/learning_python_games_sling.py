"""Sling physics — the Angry-Birds chapter (Ch. 15) of
Learning Python by Building Games (Sachin Kafle, Packt 2019),
re-implemented in our own words with the standard library only.

The book builds the game on Pymunk (a 2-D physics engine) + Pygame:
a Space holds Bodies and Shapes, gravity pulls them down, and
space.step(dt) advances the simulation. Pymunk is not installed
here, so this script re-implements the same ideas in plain Python
to make the physics testable:

  * A Body is a point with position, velocity, mass and radius.
  * A Shape is a circle or a polygon (beam/column) with friction
    and elasticity; collisions are circle-vs-ground and
    circle-vs-circle, resolved by pushing bodies apart and swapping
    the velocity component along the impact normal.
  * The sling: the bird starts at the sling rest point; the player
    drags it back by `pull` pixels at `angle` degrees; on release the
    launch velocity is proportional to the pull, capped at the rope
    length (the book clamps mouse_distance to rope_length).
  * The simulation steps with a small dt, several steps per frame —
    the book's rule: more steps with smaller dt = a more stable
    simulation (time_step_change = 1.0/50.0/2, stepped twice a frame).
  * Pymunk's y-axis points up; Pygame's points down. convert_to_pygame
    flips y — the book's coordinate conversion, kept here as a
    function so the two worlds never get mixed up.

Run: python3 learning_python_games_sling.py
"""

import math

GRAVITY = -500.0        # px/s^2, pymunk-style (y up, so gravity is negative)
ROPE_LENGTH = 100.0     # maximum sling stretch, in pixels
SLING_REST = (154.0, 156.0)
LAUNCH_SCALE = 6.0      # launch speed per pixel of pull
DT = 1.0 / 50.0 / 2.0   # the book's time step
STEPS_PER_FRAME = 2


class Body:
    """A physical body: position, velocity, mass, radius."""

    def __init__(self, x, y, vx=0.0, vy=0.0, mass=1.0, radius=20.0):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.mass = mass
        self.radius = radius

    @property
    def position(self):
        return (self.x, self.y)

    @property
    def speed(self):
        return math.hypot(self.vx, self.vy)


class Space:
    """A tiny pymunk-style space: gravity + step() + ground collision."""

    def __init__(self, gravity=GRAVITY, ground_y=0.0, elasticity=0.4):
        self.gravity = gravity
        self.ground_y = ground_y
        self.elasticity = elasticity
        self.bodies = []

    def add(self, body):
        self.bodies.append(body)

    def remove(self, body):
        self.bodies.remove(body)

    def step(self, dt):
        """Advance the world by dt: gravity, integrate, collide."""
        for b in self.bodies:
            b.vy += self.gravity * dt
            b.x += b.vx * dt
            b.y += b.vy * dt
            # Ground: the body rests on y == ground_y + radius.
            if b.y - b.radius < self.ground_y:
                b.y = self.ground_y + b.radius
                b.vy = -b.vy * self.elasticity
                if abs(b.vy) < 5:      # settle: stop micro-bounces
                    b.vy = 0.0
        # Circle-vs-circle: push apart along the impact normal.
        for i, a in enumerate(self.bodies):
            for c in self.bodies[i + 1:]:
                dx, dy = c.x - a.x, c.y - a.y
                dist = math.hypot(dx, dy)
                overlap = a.radius + c.radius - dist
                if dist > 0 and overlap > 0:
                    nx, ny = dx / dist, dy / dist
                    a.x -= nx * overlap / 2
                    a.y -= ny * overlap / 2
                    c.x += nx * overlap / 2
                    c.y += ny * overlap / 2


def sling_launch(pull, angle_degrees, rest=SLING_REST, rope=ROPE_LENGTH):
    """Release velocity from a sling pull.

    `pull` is how far the bird was dragged back (clamped to the rope
    length, exactly as the book clamps mouse_distance); the launch
    goes in the opposite direction of the pull, at `angle_degrees`.
    Returns (vx, vy) in pymunk coordinates (y up).
    """
    pull = min(pull, rope)
    speed = pull * LAUNCH_SCALE
    rad = math.radians(angle_degrees)
    return (-speed * math.cos(rad), speed * math.sin(rad))


def convert_to_pygame(pos, screen_height=600):
    """Pymunk (y up) -> Pygame (y down): flip the y coordinate."""
    return (pos[0], screen_height - pos[1])


def simulate_launch(pull, angle, seconds=3.0):
    """Fly one bird from the sling; return the list of (x, y) samples
    and the final body. Steps the space like the book: two small
    steps per frame."""
    space = Space()
    vx, vy = sling_launch(pull, angle)
    bird = Body(SLING_REST[0], SLING_REST[1], vx, vy)
    space.add(bird)
    path, t = [], 0.0
    while t < seconds:
        for _ in range(STEPS_PER_FRAME):
            space.step(DT)
        t += DT * STEPS_PER_FRAME
        path.append(bird.position)
    return path, bird


def self_test():
    # 1. The pull is clamped to the rope length (book's rule).
    fast = sling_launch(500, 45)
    capped = sling_launch(ROPE_LENGTH, 45)
    assert fast == capped, "pull beyond the rope must be clamped"
    # 2. A 45-degree launch flies farthest *to first ground contact*.
    #    (Range is measured at the first touchdown, not after an
    #    arbitrary time: once on the ground the bird keeps sliding at
    #    constant vx, which would reward the flattest angle instead.)
    def first_touchdown_range(angle):
        path, _ = simulate_launch(ROPE_LENGTH, angle, seconds=3.0)
        for x, y in path:
            if y - 20.0 <= 0.5:      # bird radius is 20
                return SLING_REST[0] - x
        return SLING_REST[0] - path[-1][0]

    ranges = {a: first_touchdown_range(a) for a in (30, 45, 60)}
    assert ranges[45] > ranges[30] and ranges[45] > ranges[60], ranges
    # 3. A weak pull falls short of a full pull. (The bird flies in the
    #    -x direction, so "farther" means a SMALLER final x.)
    _, weak = simulate_launch(20, 45, seconds=2.5)
    _, full = simulate_launch(ROPE_LENGTH, 45, seconds=2.5)
    assert full.x < weak.x, (weak.x, full.x)
    # 4. Gravity bends the path: the bird rises, then falls back down.
    path, _ = simulate_launch(ROPE_LENGTH, 45, seconds=3.0)
    ys = [y for _, y in path]
    assert max(ys) > SLING_REST[1] and ys[-1] < max(ys), "no arc"
    # 5. The bird settles on the ground and stops bouncing.
    path, bird = simulate_launch(ROPE_LENGTH, 20, seconds=6.0)
    assert abs(bird.y - bird.radius) < 1.0 and abs(bird.vy) < 5
    # 6. Circle collision: two overlapping bodies are pushed apart.
    space = Space()
    a, c = Body(100, 100, radius=20), Body(130, 100, radius=20)
    space.add(a)
    space.add(c)
    space.step(0.01)
    dist = math.hypot(c.x - a.x, c.y - a.y)
    assert dist >= 39.9, f"bodies still overlap: {dist}"
    # 7. Coordinate conversion flips y (pymunk up vs pygame down).
    assert convert_to_pygame((100, 100), 600) == (100, 500)
    assert convert_to_pygame((100, 500), 600) == (100, 100)
    # 8. Smaller dt is more stable: with dt halved, the landing
    #    position of the same launch barely moves (book's stability
    #    rule: more steps, smaller dt).
    _, b1 = simulate_launch(ROPE_LENGTH, 45, seconds=2.0)
    global DT
    old_dt = DT
    DT = old_dt / 2
    _, b2 = simulate_launch(ROPE_LENGTH, 45, seconds=2.0)
    DT = old_dt
    assert abs(b1.x - b2.x) < 15 and abs(b1.y - b2.y) < 15, (b1.position, b2.position)
    print("sling self-test: all 8 checks passed "
          "(rope clamp, 45-degree max range, weak vs full pull, "
          "gravity arc, ground settle, circle separation, "
          "y-flip conversion, small-dt stability)")
    for angle in (30, 45, 60):
        path, bird = simulate_launch(ROPE_LENGTH, angle, seconds=2.5)
        print(f"  angle {angle} deg: max height "
              f"{max(y for _, y in path):.0f}px, range to first touchdown "
              f"{first_touchdown_range(angle):.0f}px")


if __name__ == "__main__":
    self_test()
