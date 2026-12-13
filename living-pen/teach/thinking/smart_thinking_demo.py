"""Smart Thinking demo — companion code for the Living Pen lesson on
Bryan Greetham, Smart Thinking (2016).

Original code written from scratch for this lesson. It implements three
of the book's procedures in executable form:

1. Concept analysis — the three-step technique (Ch. 5):
   examples -> common characteristics (prototype) -> testing with
   borderline / contrasting / doubtful cases.
2. Decision-making — grid analysis with weighted scores (Ch. 17) and
   paired comparison (Ch. 17).
3. Risk under uncertainty — natural frequencies instead of bare
   probabilities (Ch. 16): the book's disease-test example.

Run:  python3 smart_thinking_demo.py
"""

from dataclasses import dataclass, field


# ---------------------------------------------------------------- 1. Concepts
@dataclass
class Concept:
    """A concept as Greetham defines it (Ch. 3): a general classification
    of particular things sharing characteristics; underneath it lies a
    pattern of ideas, and at its heart a readiness to respond in certain
    ways rather than others."""
    name: str
    examples: list = field(default_factory=list)
    prototype: set = field(default_factory=set)  # core characteristics

    def analyse(self):
        """Step 2 of the three-step technique: strip away differences,
        keep what the examples share. Here each example is a set of
        characteristics; the prototype is their intersection."""
        if not self.examples:
            raise ValueError("Step 1 first: gather five or six typical examples")
        shared = set(self.examples[0])
        for ex in self.examples[1:]:
            shared &= set(ex)
        self.prototype = shared
        return sorted(shared)

    def test_case(self, case, kind):
        """Step 3: test the prototype against a new case.
        kind: 'borderline' (lacks a feature / has an extra one),
              'contrasting' (lacks a core characteristic),
              'doubtful' (unclear membership)."""
        present = set(case) & self.prototype
        missing = self.prototype - set(case)
        if kind == "contrasting" and missing:
            return ("reject", sorted(missing))
        if kind == "borderline":
            return ("borderline", sorted(missing))
        if kind == "doubtful":
            return ("doubtful", sorted(missing))
        return ("accept" if not missing else "review", sorted(missing))


# ---------------------------------------------------------------- 2. Decisions
@dataclass
class Option:
    name: str
    scores: dict  # characteristic -> score 0..10


def grid_analysis(options, weights):
    """Ch. 17 grid analysis: score each option per characteristic,
    multiply by the weighting, add up. Returns ranked list."""
    ranked = []
    for opt in options:
        total = sum(opt.scores[c] * w for c, w in weights.items())
        ranked.append((total, opt.name))
    ranked.sort(reverse=True)
    return ranked


def paired_comparison(options, wins):
    """Ch. 17 paired comparison: wins[(a, b)] = points a scores over b.
    Totals decide when weightings are unclear."""
    totals = {o: 0 for o in options}
    for (a, b), pts in wins.items():
        totals[a] += pts
        totals[b] -= pts
    return sorted(totals.items(), key=lambda kv: -kv[1])


# ---------------------------------------------------------------- 3. Risk
def natural_frequencies(base_rate_per_100, true_positive_pct, false_positive_pct):
    """Ch. 16: convert a Bayesian problem into frequencies out of 100.
    Book's disease example: 1 in 100 has the disease; test is right for
    90% of the diseased and wrongly positive for 20% of the healthy.
    Returns (diseased & positive, healthy & positive, P(disease|positive))."""
    diseased = base_rate_per_100
    healthy = 100 - base_rate_per_100
    tp = diseased * true_positive_pct / 100.0
    fp = healthy * false_positive_pct / 100.0
    return tp, fp, tp / (tp + fp)


def main():
    # --- 1. Concept: 'tragedy' (the book's worked example, Ch. 5) ---
    tragedy = Concept("tragedy", examples=[
        {"death", "injury or destruction", "self-defeating", "irreplaceable loss",
         "beyond our control", "acting without full facts"},   # Oedipus
        {"death", "injury or destruction", "self-defeating", "irreplaceable loss",
         "beyond our control", "acting without full facts"},   # Macbeth
        {"death", "injury or destruction", "self-defeating", "irreplaceable loss",
         "beyond our control", "acting without full facts"},   # Othello
        {"death", "injury or destruction", "self-defeating", "irreplaceable loss",
         "beyond our control"},                                 # Romeo & Juliet
    ])
    core = tragedy.analyse()
    print("tragedy prototype:", core)
    assert "death" in core and "irreplaceable loss" in core
    # A lost football match: borderline case — it lacks the core features.
    verdict, missing = tragedy.test_case(
        {"disappointment", "irreplaceable loss"}, "borderline")
    print("lost match ->", verdict, "missing:", missing)
    assert verdict == "borderline" and "death" in missing
    # A hurricane killing hundreds: contrasting case keeps the core.
    verdict2, _ = tragedy.test_case(
        {"death", "injury or destruction", "self-defeating",
         "irreplaceable loss", "beyond our control",
         "acting without full facts"}, "contrasting")
    print("hurricane ->", verdict2)
    assert verdict2 == "accept"

    # --- 2. Decision: choosing between three job offers (Ch. 17) ---
    weights = {"salary": 5, "training": 4, "travel": 2, "freedom": 4,
               "creative challenge": 5}
    offers = [
        Option("A", {"salary": 8, "training": 6, "travel": 4, "freedom": 5,
                     "creative challenge": 6}),
        Option("B", {"salary": 6, "training": 9, "travel": 7, "freedom": 8,
                     "creative challenge": 9}),
        Option("C", {"salary": 9, "training": 4, "travel": 2, "freedom": 3,
                     "creative challenge": 4}),
    ]
    ranked = grid_analysis(offers, weights)
    print("grid ranking:", ranked)
    assert ranked[0][1] == "B", ranked
    pairs = paired_comparison(["A", "B", "C"],
                              {("B", "A"): 2, ("B", "C"): 3, ("A", "C"): 1})
    print("paired comparison:", pairs)
    assert pairs[0][0] == "B"

    # --- 3. Risk: disease test in natural frequencies (Ch. 16) ---
    tp, fp, posterior = natural_frequencies(1, 90, 20)
    print(f"per 100 people: {tp:.1f} diseased+positive, {fp:.1f} healthy+positive")
    print(f"P(disease | positive) = {posterior:.3f} (about 1 in {round(1/posterior)})")
    # The book's point: a positive test still means only ~4-5% chance.
    assert 0.03 < posterior < 0.06, posterior

    print("checks passed")


if __name__ == "__main__":
    main()
