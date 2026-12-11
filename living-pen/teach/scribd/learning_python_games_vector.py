"""A 2-D vector class — the data-model chapter (Ch. 9) of
Learning Python by Building Games (Sachin Kafle, Packt 2019),
re-implemented in our own words.

Book's ideas, distilled:
  * A game position is a vector; movement is vector arithmetic, so the
    Vector class overloads the operators with dunder ("data model")
    methods: __add__, __sub__, __mul__, __neg__, __eq__, __repr__.
  * Coordinates are rounded to a fixed PRECISION (6) on assignment.
  * x and y are private (_x, _y) and exposed through @property with a
    setter that refuses changes after the vector has been hashed —
    encapsulation (Ch. 6) plus property (Ch. 7).
  * __slots__ keeps the object lean: exactly ('_x', '_y', '_hash').
  * move() adds another vector in place; rotate() turns the vector
    counter-clockwise by an angle in place (used by the turtle snake
    in Ch. 10 to steer characters).
  * __hash__ is cached the first time it is computed, so a vector can
    be a dict key / set member (the Tetris grid in Ch. 13 uses a dict
    keyed by positions).

Run: python3 learning_python_games_vector.py
"""

import math

PRECISION = 6


class Vector:
    """Two-dimensional vector. Vectors can be modified in-place.

    >>> v = Vector(0, 1)
    >>> v += Vector(1, 1)
    >>> v
    Vector(1, 2)
    >>> v.rotate(90)
    >>> v == Vector(-2, 1)
    True
    """

    __slots__ = ("_x", "_y", "_hash")

    def __init__(self, x, y):
        self._hash = None
        self._x = round(x, PRECISION)
        self._y = round(y, PRECISION)

    # -- properties: read like attributes, guard like methods --
    @property
    def x(self):
        return self._x

    @x.setter
    def x(self, value):
        if self._hash is not None:
            raise ValueError("cannot set x after hashing")
        self._x = round(value, PRECISION)

    @property
    def y(self):
        return self._y

    @y.setter
    def y(self, value):
        if self._hash is not None:
            raise ValueError("cannot set y after hashing")
        self._y = round(value, PRECISION)

    # -- the data model: operators become vector arithmetic --
    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar):
        return Vector(self.x * scalar, self.y * scalar)

    __rmul__ = __mul__

    def __neg__(self):
        return Vector(-self.x, -self.y)

    def __eq__(self, other):
        return isinstance(other, Vector) and self.x == other.x and self.y == other.y

    def __hash__(self):
        if self._hash is None:
            self._hash = hash((self.x, self.y))
        return self._hash

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

    # -- in-place motion, as the turtle-snake chapter uses them --
    def move(self, other):
        """Add another vector to this one, in place."""
        self.x += other.x
        self.y += other.y

    def rotate(self, angle_degrees):
        """Rotate counter-clockwise by `angle_degrees`, in place."""
        radians = math.radians(angle_degrees)
        cos_a, sin_a = math.cos(radians), math.sin(radians)
        x, y = self.x, self.y
        self.x = x * cos_a - y * sin_a
        self.y = x * sin_a + y * cos_a

    def magnitude(self):
        return math.hypot(self.x, self.y)


def self_test():
    # 1. Construction + repr, from the book's doctest.
    v = Vector(0, 1)
    assert repr(v) == "Vector(0, 1)"
    # 2. Addition: (1, 2) + (3, 4) == (4, 6).
    assert Vector(1, 2) + Vector(3, 4) == Vector(4, 6)
    # 3. Subtraction, scalar multiplication, negation.
    assert Vector(4, 6) - Vector(1, 2) == Vector(3, 4)
    assert Vector(1, 2) * 3 == Vector(3, 6)
    assert 3 * Vector(1, 2) == Vector(3, 6)
    assert -Vector(1, 2) == Vector(-1, -2)
    # 4. In-place move() then rotate(90): (1, 2) -> (-2, 1).
    v = Vector(0, 1)
    v.move(Vector(1, 1))
    assert v == Vector(1, 2)
    v.rotate(90)
    assert v == Vector(-2, 1), v
    # 5. Four quarter-turns return to the start.
    v = Vector(3, 4)
    for _ in range(4):
        v.rotate(90)
    assert v == Vector(3, 4), v
    # 6. Precision rounding: 1/3 is stored to 6 places.
    assert Vector(1 / 3, 0).x == round(1 / 3, 6)
    # 7. Hashing freezes the vector (book's guard), and hashed vectors
    #    work as dict keys — the pattern the Tetris grid relies on.
    v = Vector(2, 5)
    grid = {v: "red"}
    assert grid[Vector(2, 5)] == "red"
    try:
        v.x = 9
    except ValueError as exc:
        assert "after hashing" in str(exc)
    else:
        raise AssertionError("setting x after hashing should raise")
    # 8. Movement demo: a point stepping right, then turning up.
    pos, vel = Vector(0, 0), Vector(1, 0)
    for _ in range(3):
        pos.move(vel)
    assert pos == Vector(3, 0)
    vel.rotate(90)
    pos.move(vel)
    assert pos == Vector(3, 1)
    print("vector self-test: all 8 checks passed "
          "(add/sub/scale/negate, move+rotate, 4x90 return, precision, "
          "hash-freeze + dict keys, steering demo)")
    print("Steering demo final position:", pos, "| magnitude:", Vector(3, 4).magnitude())


if __name__ == "__main__":
    self_test()
