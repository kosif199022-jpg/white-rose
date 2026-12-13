#!/usr/bin/env python3
"""
nine_dot_solver.py — The 9-dot puzzle, solved and verified by code.

Puzzle (EPSM Unit 3, "Lateral Thinking Exercise"): nine dots in a 3x3
square. Join all nine with four straight lines WITHOUT lifting the pen.
The unit's point: the eye sees a square and assumes the solution must stay
inside it. It cannot — the lines must go BEYOND the perceived boundary.

This script:
  1. Checks the classic 4-line solution (vertices outside the square)
     and proves it covers all nine dots with one continuous pen stroke.
  2. Proves by exhaustive search that NO 4-line solution exists when
     every vertex is confined inside the 3x3 square (the "assumption trap").

Run:  python3 nine_dot_solver.py
"""

from fractions import Fraction
from itertools import product

# The nine dots: integer grid points (0..2, 0..2)
DOTS = [(x, y) for x in range(3) for y in range(3)]

# Candidate slopes: directions determined by pairs of dots.
SLOPES = [Fraction(0), Fraction(1), Fraction(-1),
          Fraction(1, 2), Fraction(-1, 2), Fraction(2), Fraction(-2),
          None]  # None = vertical


def line_points(slope, through):
    """All dots lying on the line with `slope` through point `through`."""
    x0, y0 = through
    out = []
    for (x, y) in DOTS:
        if slope is None:
            if x == x0:
                out.append((x, y))
        elif Fraction(y - y0) == slope * Fraction(x - x0):
            out.append((x, y))
    return out


def all_lines():
    """Every distinct line (slope, offset) that passes through >= 1 dot."""
    lines = []
    seen = set()
    for slope in SLOPES:
        for p in DOTS:
            pts = line_points(slope, p)
            # canonical key: slope + the set of dots on the line
            key = (str(slope), tuple(sorted(pts)))
            if key not in seen:
                seen.add(key)
                lines.append((slope, p, pts))
    return lines


def intersect(l1, l2):
    """Intersection point of two lines, as exact Fractions (or None)."""
    s1, p1, _ = l1
    s2, p2, _ = l2
    if s1 == s2:
        return None
    x1, y1 = p1
    x2, y2 = p2
    if s1 is None:  # l1 vertical: x = x1
        x = Fraction(x1)
        y = s2 * (x - x2) + y2
        return (x, y)
    if s2 is None:  # l2 vertical: x = x2
        x = Fraction(x2)
        y = s1 * (x - x1) + y1
        return (x, y)
    x = (s1 * x1 - s2 * x2 - y1 + y2) / (s1 - s2)
    y = s1 * (x - x1) + y1
    return (x, y)


def inside_square(pt):
    x, y = pt
    return 0 <= x <= 2 and 0 <= y <= 2


def point_on_segment(pt, a, b):
    """True if grid point pt lies on segment a->b (exact Fractions)."""
    x, y = pt
    ax, ay = a
    bx, by = b
    if (bx - ax) * (y - ay) != (by - ay) * (x - ax):
        return False
    return (min(ax, bx) <= x <= max(ax, bx)
            and min(ay, by) <= y <= max(ay, by))


def find_solutions(confine_to_square):
    """Search all 4-line continuous polylines covering all nine dots.

    Coverage is by SEGMENT, not by infinite line: the first and last
    segments may start/end beyond the farthest dot on their line (the
    pen can start anywhere), but the two middle segments only cover the
    dots lying strictly between their two vertices. Vertices are
    intersections of consecutive lines, bounded to (-2..4) so the
    search stays finite. If `confine_to_square`, every vertex must lie
    inside the 3x3 square — which (choosing start/end at the extreme
    dots) means the whole stroke stays inside the square.
    """
    lines = all_lines()
    n = len(lines)
    masks = []
    for _, _, pts in lines:
        m = 0
        for p in pts:
            m |= 1 << DOTS.index(p)
        masks.append(m)
    FULL = (1 << 9) - 1
    # precompute intersections once
    inter = {}
    for i in range(n):
        for j in range(n):
            if i != j:
                inter[(i, j)] = intersect(lines[i], lines[j])
    solutions = []
    for combo in product(range(n), repeat=4):
        if (masks[combo[0]] | masks[combo[1]] | masks[combo[2]]
                | masks[combo[3]]) != FULL:
            continue
        v1 = inter.get((combo[0], combo[1]))
        v2 = inter.get((combo[1], combo[2]))
        v3 = inter.get((combo[2], combo[3]))
        if v1 is None or v2 is None or v3 is None:
            continue
        verts = (v1, v2, v3)
        if not all(-2 <= v[0] <= 4 and -2 <= v[1] <= 4 for v in verts):
            continue
        if confine_to_square and not all(inside_square(v) for v in verts):
            continue
        # segment coverage: L1 and L4 fully (free start/end),
        # L2 only between v1..v2, L3 only between v2..v3
        covered = set(lines[combo[0]][2]) | set(lines[combo[3]][2])
        covered |= {p for p in lines[combo[1]][2]
                    if point_on_segment(p, v1, v2)}
        covered |= {p for p in lines[combo[2]][2]
                    if point_on_segment(p, v2, v3)}
        if len(covered) != 9:
            continue
        solutions.append((combo, verts))
    return solutions


def check_classic_solution():
    """Verify the textbook 4-line solution, vertices outside the square.

    Dots: (0,0) bottom-left ... (2,2) top-right. Pen path:
      P0=(-1,2) -> P1=(3,2)  : top row, extended past both ends
      P1=(3,2)  -> P2=(0,-1) : diagonal y = x-1, covers (2,1),(1,0)
      P2=(0,-1) -> P3=(0,2)  : left column, extended below the square
      P3=(0,2)  -> P4=(2,0)  : diagonal y = -x+2, covers (1,1),(2,0)
    """
    path = [
        (Fraction(-1), Fraction(2)),
        (Fraction(3), Fraction(2)),
        (Fraction(0), Fraction(-1)),
        (Fraction(0), Fraction(2)),
        (Fraction(2), Fraction(0)),
    ]
    covered = set()
    for (x1, y1), (x2, y2) in zip(path, path[1:]):
        for (dx, dy) in DOTS:
            # point on segment?
            if (x2 - x1) * (dy - y1) == (y2 - y1) * (dx - x1):
                t_num = (dx - x1) * (x2 - x1) + (dy - y1) * (y2 - y1)
                t_den = (x2 - x1) ** 2 + (y2 - y1) ** 2
                if 0 <= Fraction(t_num, t_den) <= 1:
                    covered.add((dx, dy))
    return path, covered


if __name__ == "__main__":
    path, covered = check_classic_solution()
    print("Classic 4-line path (vertices may lie OUTSIDE the square):")
    for p in path:
        print("   ", tuple(float(v) for v in p))
    print("Dots covered:", len(covered), "/ 9 ->",
          "PASS" if covered == set(DOTS) else "FAIL " + str(set(DOTS) - covered))

    free = find_solutions(confine_to_square=False)
    print(f"\nExhaustive search, lines allowed outside the square: "
          f"{len(free)} solutions found.")
    if free:
        combo, verts = free[0]
        print("Example solution vertices:",
              [(float(x), float(y)) for x, y in verts])

    boxed = find_solutions(confine_to_square=True)
    print(f"Exhaustive search, vertices CONFINED inside the 3x3 square: "
          f"{len(boxed)} solutions found.")
    assert len(boxed) == 0, "unexpected in-box solution!"
    print("\nCONCLUSION: no 4-line solution exists inside the square.")
    print("The assumption 'the lines must stay in the square' is the trap —")
    print("lateral thinking = noticing and dropping the hidden assumption.")
