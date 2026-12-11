#!/usr/bin/env python3
"""
four_ps_audit.py — The Four Ps of Innovation, as a runnable audit.

EPSM Unit 3: innovation can be viewed through four lenses —
  Product   — what is offered (basic / expected / augmented / potential)
  Process   — how it is made and delivered (quality, cost, speed)
  Position  — how the organisation is perceived (customers, reputation,
              media, social/environmental footprint)
  Paradigm  — the underlying model of how things are done (e.g. retail
              distribution -> online-only; branch banking -> fintech)

Score each P 0-5 with evidence, and the audit flags the weakest lens and
suggests where the next innovation effort should go. The washing-machine
example from the unit is built in as the worked case.

Run:  python3 four_ps_audit.py
"""

PS = ("Product", "Process", "Position", "Paradigm")

# Worked case from the unit: the washing machine, 1937 -> today.
WASHING_MACHINE = {
    "Product": (4, "Basic->expected->augmented->potential: plug fitted, "
                   "free delivery, microprocessor programmes, guarantees"),
    "Process": (4, "CAD, just-in-time logistics, robotics, delivery "
                   "tracking, better back-office systems"),
    "Position": (3, "Trusted household brand, but environmental footprint "
                    "and labour standards now scrutinised"),
    "Paradigm": (2, "Still sold mainly through retail channels; "
                    "online-only / service-model shift not yet made"),
}


def audit(scores):
    """scores: {P: (0-5, evidence)}. Returns a report dict."""
    assert set(scores) == set(PS), "need all four Ps"
    for p, (s, _) in scores.items():
        assert 0 <= s <= 5, f"{p} score out of range"
    total = sum(s for s, _ in scores.values())
    weakest = min(scores, key=lambda p: scores[p][0])
    strongest = max(scores, key=lambda p: scores[p][0])
    verdict = ("Balanced innovator" if min(s for s, _ in scores.values()) >= 3
               else "Lopsided — innovation is concentrated, not spread")
    return {"total": total, "max": 20, "weakest": weakest,
            "strongest": strongest, "verdict": verdict}


def render(name, scores):
    rep = audit(scores)
    lines = [f"4Ps Innovation Audit — {name}",
             f"Total: {rep['total']}/{rep['max']}  |  {rep['verdict']}"]
    for p in PS:
        s, ev = scores[p]
        lines.append(f"  {p:<9} {'#' * s}{'.' * (5 - s)} {s}/5 — {ev}")
    lines.append(f"-> Strongest lens: {rep['strongest']}. "
                 f"Weakest lens: {rep['weakest']} — "
                 f"put the next innovation effort there.")
    return "\n".join(lines)


if __name__ == "__main__":
    print(render("Washing machine (unit's worked example)",
                 WASHING_MACHINE))
    print()
    # Self-check: audit math on an extreme case
    rep = audit({p: (5 if p == "Product" else 0, "x") for p in PS})
    assert rep["total"] == 5 and rep["weakest"] in ("Process", "Position",
                                                    "Paradigm")
    print("Self-check on an all-Product / nothing-else firm: total 5/20, "
          "verdict =", rep["verdict"], " PASS")
