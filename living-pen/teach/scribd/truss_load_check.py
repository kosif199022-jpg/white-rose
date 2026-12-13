"""
Truss load check — mini-model of the deck's Step 5/6 argument.

Deck claims (in our own words):
- A truss bridges a large span more efficiently than a frame and is
  lightweight and stiff, but one failed member can fail the whole system,
  diagonals block clear space, and thin members resist fire poorly.
- Chord force falls as truss depth grows: for a simply supported truss
  under uniform load w over span L, midspan moment M = w*L^2/8 and the
  chord force is roughly M / depth. So doubling depth halves chord force
  — but depth > ~1.5 m is hard to fit inside a building floor.

This script verifies that relationship numerically and checks a
member-failure sensitivity: remove one diagonal and the model flags
the loss of the load path (the deck's "failure of a member usually
means failure of the entire system" warning).
"""
import math


def midspan_moment(w_kN_per_m: float, L_m: float) -> float:
    """kN*m for a simply supported beam under uniform load."""
    return w_kN_per_m * L_m ** 2 / 8.0


def chord_force(w: float, L: float, depth: float) -> float:
    """Approximate top/bottom chord axial force (kN) at midspan."""
    if depth <= 0:
        raise ValueError("depth must be positive")
    return midspan_moment(w, L) / depth


def main() -> None:
    w, L = 20.0, 30.0  # kN/m, m — a long-span floor/roof truss
    print(f"Uniform load {w} kN/m over span {L} m")
    print(f"Midspan moment M = {midspan_moment(w, L):,.0f} kN*m")
    for depth in (1.0, 1.5, 2.0, 3.0, 4.0):
        print(f"  depth {depth:.1f} m -> chord force {chord_force(w, L, depth):,.0f} kN")
    # Rule check: doubling depth halves the chord force.
    f1, f2 = chord_force(w, L, 1.5), chord_force(w, L, 3.0)
    assert abs(f2 - f1 / 2) < 1e-9, "depth doubling must halve chord force"
    print("PASS: doubling depth halves chord force (M/depth).")

    # Depth > 1.5 m is flagged as hard to fit in a building (deck Step 6).
    usable = [d for d in (1.0, 1.5, 2.0, 3.0) if d <= 1.5]
    print(f"Depths that fit a normal floor zone (<=1.5 m): {usable}")
    assert usable == [1.0, 1.5]

    # Member-failure sensitivity: a truss is a chain of load paths.
    # Model: N diagonals share the shear; lose one and the rest take more.
    n_diagonals = 10
    shear = w * L / 2  # support shear, kN
    per_member = shear / n_diagonals
    capacity = per_member * 1.05  # only 5% spare capacity (efficient = lean)
    print(f"Shear {shear:.0f} kN shared by {n_diagonals} diagonals: "
          f"{per_member:.0f} kN each (capacity {capacity:.0f} kN)")
    after_loss = shear / (n_diagonals - 1)
    print(f"After losing 1 diagonal: {after_loss:.0f} kN each -> "
          f"{'OVERLOAD -> system at risk' if after_loss > capacity else 'still OK'}")
    assert after_loss > capacity, "deck warns one member loss can fail the system"
    print("PASS: single-member loss overloads the survivors (no redundancy).")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
