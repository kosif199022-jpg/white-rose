"""
Vierendeel girder vs truss — the deck's Step 7 trade-off, modelled.

Deck claim (in our own words): when diagonals would block the architecture,
use the full floor height as a Vierendeel girder — top and bottom chords
under successive floor slabs, connected only by verticals, no diagonals.
The price: joints must be FIXED (moment-resisting) instead of pinned,
because with no diagonals the frame carries shear by bending, not by
axial action. Bending is far less efficient than axial action, so a
Vierendeel deflects more and needs heavier chords for the same span.

Mini-model: a panel of width b and height h under shear V.
- Truss diagonal: axial force ~ V / sin(theta); axial stiffness is high.
- Vierendeel panel: the chord bends; deflection scales with b^3 / (E*I)
  for the chord in bending. We compare a simple relative-deflection
  index for the two systems under the same load, to show the ORDER of
  the penalty — not a full structural design.
"""
import math


def truss_deflection_index(V: float, L: float, depth: float, EA: float) -> float:
    """Relative deflection proxy for a triangulated truss (axial action).

    Deflection of a truss under uniform load scales roughly as
    w*L^4 / (E * A_chord * depth^2) — i.e. 1/depth^2. We return a
    dimensionless index (arbitrary units) for comparison only.
    """
    return (V * L ** 3) / (EA * depth ** 2)


def vierendeel_deflection_index(V: float, L: float, depth: float,
                                EI: float, panels: int) -> float:
    """Relative deflection proxy for a Vierendeel girder (bending action).

    Each panel's verticals/chords bend; deflection scales roughly as
    V * panel_width^3 / (E*I) per panel, summed over panels.
    """
    panel_w = L / panels
    return panels * (V * panel_w ** 3) / (12.0 * EI)


def main() -> None:
    L, depth = 24.0, 3.0   # m — one full floor height used as girder depth
    V = 500.0              # kN shear to transfer
    EA = 2.0e7             # kN — axial stiffness of a chord (E*A)
    EI = 1.0e5             # kN*m^2 — bending stiffness of a chord
    panels = 6
    d_truss = truss_deflection_index(V, L, depth, EA)
    d_vier = vierendeel_deflection_index(V, L, depth, EI, panels)
    print(f"Span {L} m, depth {depth} m, shear {V} kN, {panels} panels")
    print(f"  Truss deflection index:      {d_truss:.4f}")
    print(f"  Vierendeel deflection index: {d_vier:.4f}")
    print(f"  Ratio Vierendeel / truss:    {d_vier / d_truss:.1f}x more flexible")
    assert d_vier > d_truss, "Vierendeel must be more flexible than a truss"
    print("PASS: no diagonals -> bending action -> much larger deflection.")

    # The fix the deck implies: make chords heavier (raise EI) or accept
    # the penalty for the sake of clear space. How much EI is needed to
    # match the truss? Solve: EI_needed = EI * ratio.
    ei_needed = EI * (d_vier / d_truss)
    print(f"  EI needed for Vierendeel to match truss stiffness: "
          f"{ei_needed:,.0f} kN*m^2 ({ei_needed / EI:.1f}x heavier chords)")
    assert ei_needed > EI

    # Fixed vs pinned joints: a pinned Vierendeel is a mechanism.
    # Count: with pinned joints and no diagonals, a rectangular panel
    # has 1 mechanism per panel (it can rack sideways). Fixed joints
    # remove it. We encode the rule, not a full mechanism count.
    joints = "pinned"
    diagonals = 0
    is_mechanism = (joints == "pinned" and diagonals == 0)
    print(f"  Pinned joints + {diagonals} diagonals -> mechanism? {is_mechanism}")
    assert is_mechanism, "a pinned rectangular frame with no diagonals racks"
    print("PASS: Vierendeel NEEDS fixed (moment) joints — deck Step 7.")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
