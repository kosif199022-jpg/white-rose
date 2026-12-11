#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for the lesson on the Rehman review of Taleb's book.
Source read in full: Muhammad Rehman, review of the book,
SBP Research Bulletin, Vol. 10, No. 1, 2014, Scribd doc 732171025,
extracted text lines 0-316 (review body pp. 76-77 + 10 FAQs).
The lesson teaches the REVIEW, not the book itself.
Draws 5 figures from numbers in the review:
  - lucky fools among 10,000 coin-flip traders over 10 years
  - Russian roulette: 1 bullet in 6 chambers, survival (5/6)^n
  - ergodicity: skilled trader vs lucky fool over the long run
  - noise vs signal in daily market moves
  - stationarity / induction: a "never down 20% in 3 months" claim
    that is testable but not verifiable (Monte Carlo histories)
Run: python3 fooled_by_randomness_review_taleb.py -> exit 0, writes 5 PNGs.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(11)
HERE = os.path.dirname(os.path.abspath(__file__))

FIG1 = os.path.join(HERE, "fooled_by_randomness_review_taleb_fig1_lucky_fools.png")
FIG2 = os.path.join(HERE, "fooled_by_randomness_review_taleb_fig2_roulette.png")
FIG3 = os.path.join(HERE, "fooled_by_randomness_review_taleb_fig3_ergodicity.png")
FIG4 = os.path.join(HERE, "fooled_by_randomness_review_taleb_fig4_noise_signal.png")
FIG5 = os.path.join(HERE, "fooled_by_randomness_review_taleb_fig5_stationarity.png")
FIGS = [FIG1, FIG2, FIG3, FIG4, FIG5]

N_TRADERS = 10000
N_YEARS = 10


def fig1_lucky_fools():
    """Many traders, pure chance: some win 10 years in a row."""
    wins = rng.integers(0, 2, size=(N_TRADERS, N_YEARS))
    streaks = wins.sum(axis=1)
    counts = np.bincount(streaks, minlength=N_YEARS + 1)
    expected_all = N_TRADERS * (0.5 ** N_YEARS)
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    axes[0].bar(range(N_YEARS + 1), counts, color="#1f77b4")
    axes[0].set_xlabel("winning years out of 10 (pure chance)")
    axes[0].set_ylabel("traders out of 10,000")
    axes[0].set_title("Win counts are binomial, not skill")
    axes[1].bar(["expected\n10/10 by chance", "simulated\n10/10 by chance"],
                [expected_all, counts[N_YEARS]], color=["#888888", "#d62728"])
    axes[1].set_ylabel("traders winning all 10 years")
    axes[1].set_title("Lucky fools exist by arithmetic alone")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG1, dpi=120)
    plt.close(fig)
    return int(counts[N_YEARS]), float(expected_all)


def fig2_roulette():
    """Russian roulette: 1 bullet in 6 chambers; survival (5/6)^n."""
    n = np.arange(1, 21)
    surv = (5.0 / 6.0) ** n
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    axes[0].plot(n, surv, marker="o", ms=4, color="#d62728")
    axes[0].axhline(0.5, color="gray", ls="--", lw=1)
    axes[0].set_xlabel("number of plays")
    axes[0].set_ylabel("probability of surviving all plays")
    axes[0].set_title("Survival falls as (5/6)^n; at n=10 it is 0.16")
    axes[1].bar(["survive\n(5 chambers)", "fatal\n(1 chamber)"], [5, 1],
                color=["#2ca02c", "#d62728"])
    axes[1].set_ylabel("chambers out of 6")
    axes[1].set_title("One play hides five unobservable histories")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG2, dpi=120)
    plt.close(fig)
    return float((5.0 / 6.0) ** 10)


def fig3_ergodicity():
    """Long run: the skilled rise, the lucky fall back."""
    periods = 200
    paths = 60
    # Skilled: small positive edge, low volatility.
    skilled = np.cumprod(1 + rng.normal(0.004, 0.02, size=(paths, periods)), axis=1)
    # Lucky fool: no edge, high volatility, same starting wealth.
    lucky = np.cumprod(1 + rng.normal(0.0, 0.09, size=(paths, periods)), axis=1)
    t = np.arange(periods)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(t, np.median(skilled, axis=0), color="#2ca02c", lw=2,
            label="skilled trader (median path, small edge)")
    ax.plot(t, np.median(lucky, axis=0), color="#d62728", lw=2,
            label="lucky fool (median path, no edge, high risk)")
    ax.plot(t, np.mean(lucky, axis=0), color="#d62728", lw=1, ls="--",
            label="lucky fool (ensemble mean: pulled up by rare winners)")
    ax.set_xlabel("periods")
    ax.set_ylabel("wealth (start = 1)")
    ax.set_title("Ergodicity: time average, not ensemble average, is your fate")
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG3, dpi=120)
    plt.close(fig)
    return float(np.median(skilled[:, -1])), float(np.median(lucky[:, -1]))


def fig4_noise_signal():
    """Daily commentary is mostly noise; the signal is tiny."""
    days = 250
    drift = 0.0002
    vol = 0.01
    rets = rng.normal(drift, vol, size=days)
    price = 10000 * np.cumprod(1 + rets)
    signal_only = 10000 * np.cumprod(1 + np.full(days, drift))
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    axes[0].plot(price, color="#1f77b4", lw=1, label="price (signal + noise)")
    axes[0].plot(signal_only, color="#2ca02c", lw=2, label="signal alone (drift)")
    axes[0].set_xlabel("trading day")
    axes[0].set_ylabel("index level")
    axes[0].set_title("One day's move is noise; the drift is invisible in it")
    axes[0].legend(fontsize=9)
    roll = np.convolve(rets, np.ones(30) / 30, mode="valid")
    axes[1].hist(rets * 100, bins=30, color="#1f77b4", alpha=0.8)
    axes[1].axvline(drift * 100, color="#d62728", lw=2,
                    label="daily signal: 0.02%")
    axes[1].set_xlabel("daily return (%)")
    axes[1].set_ylabel("days")
    axes[1].set_title("Noise sd 1.00% dwarfs signal 0.02% (ratio 50)")
    axes[1].legend(fontsize=9)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG4, dpi=120)
    plt.close(fig)
    return float(vol / drift)


def fig5_stationarity():
    """'Never down 20% in 3 months' is testable, not verifiable."""
    days = 500
    calm = rng.normal(0.0003, 0.008, size=days)
    # Regime shift after day 500: a rare event arrives.
    shock = rng.normal(-0.03, 0.04, size=60)
    series = np.concatenate([calm, shock])
    price = 100 * np.cumprod(1 + series)
    window = 63  # about 3 months of trading days
    drops = []
    for i in range(len(price) - window):
        drops.append(price[i + window] / price[i] - 1.0)
    drops = np.array(drops)
    calm_drops = drops[: days - window]
    n_calm_bad = int((calm_drops <= -0.20).sum())
    # Monte Carlo: 200 alternative histories of the same 560 days.
    mc = 100 * np.cumprod(1 + rng.normal(0.0, 0.015, size=(200, len(series))), axis=1)
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    axes[0].plot(price, color="#1f77b4", lw=1)
    axes[0].axvline(days, color="#d62728", ls="--", lw=1,
                    label="rare event arrives (day 500)")
    axes[0].set_xlabel("day")
    axes[0].set_ylabel("price (start = 100)")
    axes[0].set_title("Past windows: no -20% drop; then one happens")
    axes[0].legend(fontsize=9)
    for j in range(200):
        axes[1].plot(mc[j], color="#1f77b4", alpha=0.08, lw=0.7)
    axes[1].plot(price, color="#d62728", lw=2, label="realised history")
    axes[1].set_xlabel("day")
    axes[1].set_ylabel("price (start = 100)")
    axes[1].set_title("Monte Carlo: the realised path is one of many")
    axes[1].legend(fontsize=9)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG5, dpi=120)
    plt.close(fig)
    return n_calm_bad, int((drops <= -0.20).sum())


def main():
    checks = []
    lucky_n, lucky_expected = fig1_lucky_fools()
    surv10 = fig2_roulette()
    skilled_med, lucky_med = fig3_ergodicity()
    noise_ratio = fig4_noise_signal()
    calm_bad, total_bad = fig5_stationarity()

    # Check 1: roulette survival after 10 plays is (5/6)^10 ~ 0.1615.
    ok1 = abs(surv10 - 0.161505) < 0.001
    checks.append(("roulette survival (5/6)^10 = %.4f (expect 0.1615)" % surv10, ok1))
    # Check 2: lucky fools exist by chance (expected ~9.8 of 10,000).
    ok2 = 3 <= lucky_n <= 20 and abs(lucky_expected - 9.77) < 0.1
    checks.append(("lucky fools winning 10/10 by chance: %d (expected %.2f)"
                   % (lucky_n, lucky_expected), ok2))
    # Check 3: ergodicity — skilled median ends above lucky median.
    ok3 = skilled_med > lucky_med
    checks.append(("ergodicity: skilled median %.2f > lucky median %.2f"
                   % (skilled_med, lucky_med), ok3))
    # Check 4: noise dwarfs signal (sd/drift = 50).
    ok4 = abs(noise_ratio - 50.0) < 0.01
    checks.append(("noise/signal ratio = %.1f (expect 50.0)" % noise_ratio, ok4))
    # Check 5: stationarity — no -20% 3-month drop in the calm stretch,
    # but at least one appears once the rare event arrives.
    ok5 = calm_bad == 0 and total_bad >= 1
    checks.append(("stationarity: -20%% drops in calm stretch: %d; after shock: %d"
                   % (calm_bad, total_bad), ok5))
    # Check 6: all 5 figures written and non-trivial in size.
    sizes = {}
    ok6 = True
    for path in FIGS:
        sz = os.path.getsize(path) if os.path.exists(path) else 0
        sizes[os.path.basename(path)] = sz
        if sz < 10000:
            ok6 = False
    checks.append(("5 figures on disk, each > 10,000 bytes", ok6))

    for name, ok in checks:
        print(("PASS" if ok else "FAIL") + ": " + name)
    for name, sz in sizes.items():
        print("  %s: %d bytes" % (name, sz))
    if all(ok for _, ok in checks):
        print("demo exit 0: 5 figures written, %d/%d checks passed"
              % (len(checks), len(checks)))
        return 0
    print("demo FAILED: some checks did not pass")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
