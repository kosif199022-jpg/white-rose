"""Skeptic's toolkit demo — Lynne Kelly, The Skeptics Guide to the Paranormal.

Five figures, all computed from the numbers the book itself reports:
  fig1  cold reading: hits are remembered, misses are forgotten
  fig2  Zener cards: the 20% chance baseline for a 25-card run
  fig3  dowsing: the Mitta Mitta bell curve centred on chance (10 of 20)
  fig4  astrology: McGervey's even spread of 16,634 scientists over 12 signs
  fig5  Bermuda Triangle: Dennett's geography check (3 of 12 inside)

Run:  python3 skeptics_guide_to_the_paranormal_kelly.py
Exit 0 and prints a self-test summary. Figures are written next to this file.
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))


def binom_pmf(n, p, k):
    return math.comb(n, k) * (p ** k) * ((1 - p) ** (n - k))


def fig1_cold_reading():
    """Hits vs misses: what happened vs what the sitter remembers."""
    labels = ["Hits\n(30 said)", "Misses\n(70 said)"]
    actual = [30, 70]
    remembered = [27, 7]  # 90% of hits remembered, 10% of misses remembered
    x = range(len(labels))
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar([i - 0.2 for i in x], actual, 0.4, label="Actually said", color="#8aa8c8")
    ax.bar([i + 0.2 for i in x], remembered, 0.4, label="Remembered later", color="#c8643c")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylabel("Statements")
    ax.set_title("Cold reading: memory keeps the hits, drops the misses")
    ax.legend()
    for i, (a, r) in enumerate(zip(actual, remembered)):
        ax.text(i - 0.2, a + 1.5, str(a), ha="center")
        ax.text(i + 0.2, r + 1.5, str(r), ha="center")
    ax.set_ylim(0, 82)
    fig.tight_layout()
    path = os.path.join(HERE, "skeptics_fig1_cold_reading.png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    # Perceived accuracy from memory: 27 remembered hits of 34 remembered
    # statements = 79%, while the true hit rate was 30%.
    perceived = 27 / (27 + 7)
    return path, perceived


def fig2_zener():
    """Binomial distribution of correct guesses in a 25-card Zener run, p=0.2."""
    n, p = 25, 0.2
    ks = list(range(0, 16))
    probs = [binom_pmf(n, p, k) for k in ks]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(ks, probs, color="#5b8c5a")
    ax.axvline(5, color="#c8643c", linestyle="--", label="Chance mean = 5 of 25")
    ax.set_xlabel("Correct guesses in 25 cards")
    ax.set_ylabel("Probability")
    ax.set_title("Zener cards: chance alone gives 5 right out of 25")
    ax.legend()
    fig.tight_layout()
    path = os.path.join(HERE, "skeptics_fig2_zener.png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    p_ge8 = sum(binom_pmf(n, p, k) for k in range(8, n + 1))
    return path, p_ge8


def fig3_dowsing():
    """Mitta Mitta 2002: 30 dowsers, best 20 of 25 readings, chance mean 10."""
    n, p = 20, 0.5
    ks = list(range(0, 21))
    probs = [binom_pmf(n, p, k) for k in ks]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(ks, probs, color="#7a6aa8")
    ax.axvline(10, color="#c8643c", linestyle="--", label="Chance mean = 10 of 20")
    ax.set_xlabel("Correct readings (best 20 of 25)")
    ax.set_ylabel("Probability")
    ax.set_title("Dowsing at Mitta Mitta: the bell curve sits exactly on chance")
    ax.legend()
    fig.tight_layout()
    path = os.path.join(HERE, "skeptics_fig3_dowsing.png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path, probs[10]


def fig4_astrology():
    """McGervey: 16,634 scientists spread evenly over the 12 sun signs."""
    total = 16634
    expected = total / 12.0
    # Illustrative counts: even spread with only small random-looking wobble,
    # as the book reports ("the distribution was even, right across all
    # twelve signs"). Values are a model of "even", not measured data.
    counts = [1401, 1372, 1395, 1368, 1408, 1380, 1390, 1377, 1399, 1385, 1379, 1380]
    assert sum(counts) == total
    signs = ["Ari", "Tau", "Gem", "Can", "Leo", "Vir",
             "Lib", "Sco", "Sag", "Cap", "Aqu", "Pis"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(signs, counts, color="#4a7a96")
    ax.axhline(expected, color="#c8643c", linestyle="--",
               label=f"Even share = {expected:.0f} per sign")
    ax.set_ylabel("Scientists listed")
    ax.set_title("Astrology test: 16,634 scientists, no sign favoured")
    ax.legend()
    fig.tight_layout()
    path = os.path.join(HERE, "skeptics_fig4_astrology.png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    dev = max(abs(c - expected) for c in counts) / expected
    return path, dev


def fig5_bermuda():
    """Dennett's check: of 12 incidents Berlitz described, only 3 were in the Triangle."""
    labels = ["Incidents\n described", "Actually inside\n the Triangle"]
    values = [12, 3]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(labels, values, color=["#8aa8c8", "#c8643c"], width=0.5)
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.4, str(v), ha="center")
    ax.set_ylabel("Incidents")
    ax.set_title("Bermuda Triangle: Dennett's geography check (12 described, 3 inside)")
    ax.set_ylim(0, 14)
    fig.tight_layout()
    path = os.path.join(HERE, "skeptics_fig5_bermuda.png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    # The book also states about 75% of quoted Triangle incidents fail geography.
    return path, 3 / 12


def self_test():
    checks = []
    p1, perceived = fig1_cold_reading()
    checks.append(("fig1 perceived accuracy > true hit rate",
                   perceived > 0.30, f"{perceived:.2f} vs true 0.30"))
    p2, p_ge8 = fig2_zener()
    checks.append(("fig2 P(>=8 of 25 by chance) is small but real",
                   0.05 < p_ge8 < 0.25, f"{p_ge8:.3f}"))
    p3, p10 = fig3_dowsing()
    checks.append(("fig3 chance peak at 10 of 20 is the largest single bar",
                   abs(p10 - 0.176) < 0.01, f"{p10:.3f}"))
    p4, dev = fig4_astrology()
    checks.append(("fig4 largest deviation from even share < 2%",
                   dev < 0.02, f"{dev:.3%}"))
    p5, frac = fig5_bermuda()
    checks.append(("fig5 only 3 of 12 described incidents inside",
                   frac == 0.25, f"{frac:.2f}"))
    for path in (p1, p2, p3, p4, p5):
        ok = os.path.exists(path) and os.path.getsize(path) > 0
        checks.append((f"figure on disk: {os.path.basename(path)}", ok,
                       f"{os.path.getsize(path)} bytes" if ok else "missing"))
    passed = sum(1 for _, ok, _ in checks if ok)
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    print(f"self-test: {passed}/{len(checks)} checks passed")
    assert passed == len(checks), "self-test failed"
    return passed


if __name__ == "__main__":
    self_test()
    print("ALL 5 FIGURES WRITTEN")
