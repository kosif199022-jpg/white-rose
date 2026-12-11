"""
Citigroup Centre column shift + wind sway — mini-models of the deck's
headline case and its wind-resistance notes.

Deck facts used (paraphrased, not copied):
- Citigroup Centre, New York: St. Peter's Lutheran Church occupied the
  NW corner; the church agreed to demolition only if a new church rose
  on the same corner with NO columns passing through it and no
  connection to the tower.
- Solution: move the columns from the corners to the middle of each
  facade, over an augmented superstructure (transfer structure) that
  carries the upper floors' load down around the church.
- Wind: tall buildings sway metres; the problem is occupant comfort,
  not just strength. Fix it by stiffening, or by passive / semi-active /
  active damping.

Model 1 — transfer beam: a corner column's load P must be carried
sideways by distance e (corner -> mid-facade) to the shifted column.
The transfer beam sees moment M = P * e and shear V = P. We check the
moment for a realistic tower load and show it grows linearly with the
shift distance — the price of the lateral-thinking move.

Model 2 — sway comfort: a building of height H swaying with amplitude
A and period T has peak acceleration a = A * (2*pi/T)^2. We check
whether a plausible sway amplitude stays under a common comfort
threshold (~0.05 m/s^2, about 0.5% g) and show how damping/stiffening
(reducing A) brings it back under.
"""
import math

G = 9.81


def transfer_moment(P_kN: float, shift_m: float) -> float:
    """Moment (kN*m) in the transfer beam from shifting a column load."""
    return P_kN * shift_m


def sway_acceleration(amplitude_m: float, period_s: float) -> float:
    """Peak horizontal acceleration (m/s^2) for sinusoidal sway."""
    omega = 2.0 * math.pi / period_s
    return amplitude_m * omega ** 2


def main() -> None:
    # --- Model 1: column shift ---
    P = 40_000.0  # kN — accumulated load of one corner column stack
    print("Citigroup-style column shift (transfer beam):")
    for shift in (5.0, 10.0, 15.0, 20.0):
        print(f"  shift {shift:4.0f} m -> transfer moment "
              f"{transfer_moment(P, shift):,.0f} kN*m, shear {P:,.0f} kN")
    m10, m20 = transfer_moment(P, 10.0), transfer_moment(P, 20.0)
    assert abs(m20 - 2 * m10) < 1e-9, "transfer moment scales with shift"
    print("PASS: transfer moment grows linearly with the shift distance.")
    # A transfer beam that big needs great depth — hence the deck's
    # "augmented superstructure": the cost is real, the church is saved.
    assert transfer_moment(P, 15.0) > 500_000
    print("  -> a 15 m shift needs a ~600,000 kN*m transfer structure: "
          "the price of keeping the corner clear.")

    # --- Model 2: sway comfort ---
    print("\nWind sway / occupant comfort:")
    comfort_limit = 0.05  # m/s^2, typical comfort threshold
    T = 6.0               # s — fundamental period of a tall tower
    for amp in (0.04, 0.15, 0.30, 1.0):
        a = sway_acceleration(amp, T)
        flag = "OK" if a <= comfort_limit else "UNCOMFORTABLE"
        print(f"  sway amplitude {amp:4.2f} m (T={T} s) -> "
              f"peak accel {a:.3f} m/s^2 [{flag}]")
    assert sway_acceleration(0.04, T) <= comfort_limit
    assert sway_acceleration(1.0, T) > comfort_limit
    print("PASS: small sway is comfortable; metre-scale sway is not, "
          "even though the structure is still safe.")
    # Damping fix: halving the amplitude halves the acceleration — but a
    # single halving (0.30 -> 0.15 m) is NOT enough here. Work out how far
    # damping must cut the sway to get under the comfort limit.
    a_before = sway_acceleration(0.30, T)
    a_half = sway_acceleration(0.15, T)
    assert abs(a_half - a_before / 2) < 1e-9
    print(f"  Damping that halves amplitude 0.30 -> 0.15 m cuts accel "
          f"{a_before:.3f} -> {a_half:.3f} m/s^2 (still over limit).")
    omega = 2.0 * math.pi / T
    amp_needed = comfort_limit / omega ** 2
    a_fixed = sway_acceleration(amp_needed, T)
    print(f"  To get under {comfort_limit} m/s^2 the sway must fall to "
          f"~{amp_needed:.3f} m (accel {a_fixed:.3f} m/s^2) — damping "
          f"must cut the motion ~7x, not just 2x.")
    assert a_fixed <= comfort_limit + 1e-12
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
