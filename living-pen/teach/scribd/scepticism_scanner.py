#!/usr/bin/env python3
"""
scepticism_scanner.py — Professional scepticism, as a runnable checklist.

EPSM Unit 3: scepticism is a positive professional quality — the habit
of not taking claims at face value, judging the right level of trust,
and seeking evidence. The unit's examples: the "$500,000 inheritance"
email (too good to be true, stranger, urgency, bank details requested)
and Anne's last-day-of-audit cash payment (material, no recipient,
handwritten scrap invoice, pressure to sign off, partner's familiarity
threat).

This scanner scores a claim/message against the unit's red flags and
places it on the unit's scepticism continuum:
  complete trust -> neutral -> healthy scepticism -> complete doubt.
It does NOT decide truth — it tells you how much verification is owed.

Run:  python3 scepticism_scanner.py
"""

RED_FLAGS = [
    ("stranger_offer", "A complete stranger offers something for nothing",
     3),
    ("too_good", "Too good to be true (large gain for no effort)", 3),
    ("urgency", "Artificial urgency / time pressure to decide now", 2),
    ("bank_details", "Asks for bank details, passwords or money upfront",
     3),
    ("no_verification", "No verifiable identity, registration or "
     "independent proof offered", 2),
    ("poor_language", "Poor wording, grammar or spelling in a supposedly "
     "professional message", 1),
    ("familiarity_pressure", "Pressure from a trusted relationship "
     "('old friend', 'longstanding client') to skip checks", 2),
    ("material_unexplained", "Material item with no recipient, no proper "
     "documentation, or nobody can explain it", 3),
]


def scan(text, flags_present):
    """flags_present: iterable of flag ids found in the message.
    Returns (score, max_score, position_on_continuum, advice)."""
    score = sum(w for fid, _, w in RED_FLAGS if fid in flags_present)
    max_score = sum(w for _, _, w in RED_FLAGS)
    ratio = score / max_score
    if ratio == 0:
        position = "Complete trust (no red flags — still verify material claims)"
    elif ratio < 0.34:
        position = "Neutral — verify before acting"
    elif ratio < 0.67:
        position = "Healthy scepticism — do not act without evidence"
    else:
        position = "Complete doubt — treat as untrustworthy until proven otherwise"
    advice = ("Seek independent evidence; separate verifiable fact from "
              "opinion; if your own knowledge is insufficient, ask an "
              "expert. Never let time pressure or familiarity override "
              "objectivity and integrity.")
    return score, max_score, position, advice


def report(title, text, flags):
    score, max_score, position, advice = scan(text, flags)
    hit = [d for fid, d, _ in RED_FLAGS if fid in flags]
    lines = [f"Claim: {title}",
             f"Red flags ({len(hit)}):"]
    lines += [f"  - {d}" for d in hit] or ["  (none)"]
    lines += [f"Score: {score}/{max_score} -> {position}",
              f"Advice: {advice}"]
    return "\n".join(lines)


if __name__ == "__main__":
    # Case 1 — the unit's scam email
    print(report(
        "Email: stranger offers a share of $500,000 to move urgently",
        "inheritance email",
        ["stranger_offer", "too_good", "urgency", "bank_details",
         "no_verification", "poor_language"]))
    print()
    # Case 2 — Anne's last-day-of-audit cash payment
    print(report(
        "Audit: material cash payment, no recipient, scrap-paper invoice",
        "audit irregularity",
        ["material_unexplained", "urgency", "familiarity_pressure",
         "no_verification"]))
    print()
    # Case 3 — clean claim, no flags
    print(report("Supplier invoice: named recipient, PO matched, "
                 "registered company", "clean invoice", []))
    print()
    # Self-checks
    assert scan("", [])[0] == 0
    assert scan("", [f for f, _, _ in RED_FLAGS])[2].startswith(
        "Complete doubt")
    print("Self-checks PASS: empty claim scores 0; all flags -> complete doubt.")
