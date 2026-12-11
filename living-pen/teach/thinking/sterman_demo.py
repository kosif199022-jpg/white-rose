#!/usr/bin/env python3
"""System Dynamics demos for the Living Pen — companion to the Sterman lesson.

Own code, written for this lesson. No code copied from any source.
Implements, in small executable procedures:
  1. Stock-and-flow integration (the bathtub: stock = integral of inflow - outflow).
  2. A balancing (negative) feedback loop (production control toward a goal).
  3. A reinforcing (positive) feedback loop (exponential growth).
  4. The effect of a time delay in a balancing loop (overshoot / oscillation).
  5. The GM leasing bathtub: an unstoppable inflow (off-lease returns) into a
     stock of late-model cars while sales drain it.

Run:  python3 sterman_demo.py
"""

from __future__ import annotations

import math


# ---------------------------------------------------------------- stock/flow
def integrate_stock(initial: float, inflow, outflow, dt: float, steps: int):
    """Euler integration of  dS/dt = inflow(t) - outflow(t).

    inflow/outflow are callables of time t. Returns the stock trajectory.
    Conservation of matter is built in: the stock changes ONLY through
    the flows, so no water (or cars, or money) is ever created or destroyed.
    """
    stock = initial
    history = [stock]
    for step in range(steps):
        t = step * dt
        stock = stock + (inflow(t) - outflow(t)) * dt
        history.append(stock)
    return history


# ------------------------------------------------------- balancing feedback
def balancing_loop(goal: float, initial: float, gain: float,
                   dt: float, steps: int):
    """Negative feedback: the flow corrects the gap between goal and stock.

    flow = gain * (goal - stock).  The stock approaches the goal and stays
    there — a goal-seeking loop (loop B1, production control, in the paper).
    """
    stock = initial
    history = [stock]
    for _ in range(steps):
        stock = stock + gain * (goal - stock) * dt
        history.append(stock)
    return history


# ----------------------------------------------------- reinforcing feedback
def reinforcing_loop(initial: float, rate: float, dt: float, steps: int):
    """Positive feedback: the flow is proportional to the stock itself.

    dS/dt = rate * S  ->  exponential growth (loop R1, the purchase-option
    vicious cycle in the paper, runs the same way in reverse when negative).
    """
    stock = initial
    history = [stock]
    for _ in range(steps):
        stock = stock + rate * stock * dt
        history.append(stock)
    return history


# ------------------------------------------------------------ delayed loop
def delayed_balancing_loop(goal: float, initial: float, gain: float,
                           delay_steps: int, dt: float, steps: int):
    """Balancing loop with a time delay: the correction is based on the stock
    as it was `delay_steps` ago. The delay turns goal-seeking into
    overshoot and oscillation — the paper's time-delay argument (the Beer
    Game, the semiconductor boom-bust cycle, drunk driving).
    """
    stock = initial
    history = [stock]
    past = [initial] * (delay_steps + 1)  # queue of past stock values
    for _ in range(steps):
        delayed_stock = past.pop(0)
        past.append(stock)
        stock = stock + gain * (goal - delayed_stock) * dt
        history.append(stock)
    return history


# ------------------------------------------------- GM leasing bathtub demo
def leasing_bathtub(months: int = 60):
    """The GM leasing bathtub (Exhibit 9 in the paper).

    Stock: late-model cars on the market (new + off-lease substitutes).
    Inflows: production + the flow of cars coming off lease. The off-lease
    flow cannot be turned off: leases signed during a boom keep expiring
    during a recession. Outflow: sales, which fall in a recession.

    Scenario: a boom (months 0-23), then a recession (months 24-59).
    Short lease term = 24 months, long lease term = 48 months.
    Returns the stock trajectory for each term.
    """
    results = {}
    for term in (24, 48):
        stock = 100.0          # late-model cars on the market, index units
        history = [stock]
        for m in range(months):
            production = 10.0
            # leases signed `term` months ago expire now; during the boom
            # many leases were signed, so the off-lease flow is large and
            # arrives even after the recession starts.
            boom_leases = 12.0 if m < 24 else 0.0
            off_lease = 0.0
            if m >= term:
                # leases signed during the boom expire `term` months later
                off_lease = 12.0 if (m - term) < 24 else 2.0
            sales = 10.0 if m < 24 else 5.0   # recession halves sales
            stock = stock + (production + off_lease - sales)
            history.append(stock)
        results[term] = history
    return results


def main():
    # --- 1. Bathtub (Exhibit 5): inflow 75 then 25, outflow 50 constant
    # Stock starts at 100 L; net +25 L/min for 4 min, then -25 L/min.
    # After 16 min: 100 + 4*25 - 12*25 = -100 -> clamped by the test below
    # using a shorter window; here we check the first 8 minutes only.
    def inflow(t):
        return 75.0 if t < 4 else 25.0

    def outflow(t):
        return 50.0

    tub = integrate_stock(100.0, inflow, outflow, dt=1.0, steps=8)
    print("bathtub stock (t=0..8 min):", [round(s) for s in tub])
    assert tub[0] == 100.0
    assert tub[4] == 200.0, tub[4]          # rises while inflow > outflow
    assert tub[8] == 100.0, tub[8]          # falls while outflow > inflow
    # conservation check: final = initial + sum(in - out)
    assert abs(tub[-1] - (100 + sum(inflow(t) - outflow(t)
                          for t in range(8)))) < 1e-9

    # --- 2. Balancing loop converges to the goal
    goal_seeking = balancing_loop(goal=100.0, initial=0.0, gain=0.2,
                                  dt=1.0, steps=50)
    print("balancing loop final stock:", round(goal_seeking[-1], 3))
    assert abs(goal_seeking[-1] - 100.0) < 0.01
    assert all(goal_seeking[i] <= goal_seeking[i + 1]
               for i in range(len(goal_seeking) - 1))  # monotonic approach

    # --- 3. Reinforcing loop grows exponentially
    growth = reinforcing_loop(initial=10.0, rate=0.1, dt=1.0, steps=20)
    print("reinforcing loop final stock:", round(growth[-1], 1))
    assert growth[-1] > 60.0                     # ~10 * e^2 = 73.9
    assert abs(growth[-1] - 10.0 * (1.1 ** 20)) < 0.01

    # --- 4. Delay turns goal-seeking into oscillation
    no_delay = balancing_loop(goal=100.0, initial=0.0, gain=0.2,
                              dt=1.0, steps=60)
    delayed = delayed_balancing_loop(goal=100.0, initial=0.0, gain=0.2,
                                     delay_steps=4, dt=1.0, steps=60)
    overshoot_free = max(no_delay)
    overshoot_delayed = max(delayed)
    print("no-delay max:", round(overshoot_free, 2),
          "| delayed max:", round(overshoot_delayed, 2))
    assert overshoot_free <= 100.0 + 1e-9        # never overshoots the goal
    assert overshoot_delayed > 100.0             # delay causes overshoot
    # the delayed loop also oscillates: it must cross the goal repeatedly
    crossings = sum(1 for a, b in zip(delayed, delayed[1:])
                    if (a - 100.0) * (b - 100.0) < 0)
    assert crossings >= 3, crossings

    # --- 5. GM leasing bathtub: short terms leave a bigger glut
    stocks = leasing_bathtub()
    peak_short = max(stocks[24])
    peak_long = max(stocks[48])
    end_short = stocks[24][-1]
    end_long = stocks[48][-1]
    print("leasing bathtub peak stock: 24-mo term =", round(peak_short, 1),
          "| 48-mo term =", round(peak_long, 1))
    print("leasing bathtub final stock: 24-mo term =", round(end_short, 1),
          "| 48-mo term =", round(end_long, 1))
    assert peak_short > peak_long   # short terms flood the market sooner
    assert end_short > end_long     # and leave a larger glut in recession

    print("checks passed")


if __name__ == "__main__":
    main()
