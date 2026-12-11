#!/usr/bin/env python3
"""Creative-thinking toolbox — runnable tools rebuilt from
'Techniques for Creative Thinking' (Robert Harris / Charles Cave compilation,
Scribd doc 406637852).

Tools (each is one technique from the lesson):
  random-input   de Bono random-word / von Oech oracle / trigger concept
  five-whys      Chic Thompson's 5-Whys root-cause drill
  scamper        Osborn's checklist rearranged as SCAMPER (Eberle/Michalko)
  six-hats       de Bono Six Thinking Hats session plan
  morphological  morphological analysis / forced connections combinator
  reversal       problem-reversal generator (Thompson)
  what-if        Harris what-iffing consequence tracer
  uses-for       block-busting 'uses for' drill (functional fixation breaker)

Usage: python3 techniques_for_creative_thinking_harris.py <tool> [options]
Run with no arguments for a full demo of every tool.
Deterministic when --seed is given (default seed 7).
"""
import argparse
import itertools
import random
import sys

# ---------------------------------------------------------------- random input
RANDOM_WORDS = [
    "banana", "egg", "bridge", "candle", "mirror", "river", "hammer",
    "cloud", "ladder", "key", "garden", "storm", "feather", "anchor",
    "lantern", "sponge", "compass", "harvest", "puzzle", "volcano",
    "bicycle", "umbrella", "telescope", "popcorn", "waterfall", "magnet",
    "pyramid", "whistle", "orchard", "glacier", "kite", "lantern",
]

# Associations for a few words, to show the "list attributes, then apply" step.
ASSOCIATIONS = {
    "banana": ["peel (protective skin)", "curved shape", "grows in bunches",
               "yellow = ripe signal", "soft inside, firm outside", "potassium"],
    "egg": ["shell protects fragile inside", "hatches into something new",
            "oval, no corners", "breakfast staple", "fragile yet strong arch"],
    "bridge": ["spans a gap", "carries weight while empty underneath",
               "two ends must meet", "toll / gatekeeper", "arched strength"],
    "candle": ["burns slowly, gives light", "melts as it works",
               "needs a wick (a small start)", "flickers, fragile flame"],
    "mirror": ["reflects exactly what is there", "reverses left and right",
               "shows flaws you cannot see directly"],
    "river": ["always moving, never the same water", "finds a way around obstacles",
              "carves stone slowly", "many tributaries feed it"],
}

TRIGGER_QUESTIONS = [
    "How is the problem like the trigger concept?",
    "Does the problem have the trigger concept in it?",
    "What does the concept do?",
    "What is the concept like?",
    "What is it not like?",
    "What does the concept suggest?",
]


def cmd_random_input(args):
    rng = random.Random(args.seed)
    word = rng.choice(RANDOM_WORDS)
    print(f"Problem: {args.problem}")
    print(f"Random word (first word you get — use it, do not redraw): {word.upper()}")
    print("Associations of the word — apply EACH one to the problem:")
    for a in ASSOCIATIONS.get(word, ["(list the word's attributes yourself: "
                                     "shape, function, parts, behaviour)"]):
        print(f"  - {a}")
    print("Oracle method (von Oech): 1) ask the question  2) take the random input")
    print("  3) interpret it as the answer, with an open, receptive mind.")
    print("Trigger-concept questions to force the connection:")
    for q in TRIGGER_QUESTIONS:
        print(f"  - {q}")
    return 0


# ------------------------------------------------------------------- five whys
def five_whys(problem, answers):
    """answers: list of up-to-5 'why' answers (strings). Returns the chain."""
    chain = [("Problem", problem)]
    for i, a in enumerate(answers[:5], 1):
        chain.append((f"Why {i}?", a))
    return chain


def cmd_five_whys(args):
    answers = args.answer or [
        "A fuse blew because of an overload",
        "There was not enough lubrication for the bearings",
        "The pump was not pumping enough",
        "The pump shaft was vibrating as a result of abrasion",
        "There was no filter, allowing chips of material into the pump",
    ]
    print(f"Problem: {args.problem}")
    print("Ask 'Why?' five times — each answer becomes the next question.")
    for label, text in five_whys(args.problem, answers):
        print(f"  {label}: {text}")
    print(f"Root cause (after 5 whys): {answers[min(4, len(answers) - 1)]}")
    print("Fix the root cause, not the symptom.")
    print("(Book's example: the root cause was a missing filter — installing one solved it.)")
    return 0


# ---------------------------------------------------------------------- scamper
SCAMPER = {
    "S — Substitute": ["Who else instead?", "What else instead?",
                       "Other ingredient? Other material? Other process?",
                       "Other power? Other place? Other approach?"],
    "C — Combine": ["How about a blend, an alloy, an assortment, an ensemble?",
                    "Combine units? Combine purposes? Combine appeals?",
                    "Combine ideas?"],
    "A — Adapt": ["What else is like this?", "What other idea does this suggest?",
                  "Does the past offer a parallel? What could I copy?",
                  "Whom could I emulate?"],
    "M — Modify": ["New twist? Change meaning, color, motion, sound, odor, form, shape?",
                   "Other shapes? Other changes?"],
    "P — Put to other uses": ["New ways to use as is? Other uses if modified?"],
    "E — Eliminate (Minify)": ["What to subtract? Smaller? Condensed? Miniature?",
                               "Lower? Shorter? Lighter? Omit? Streamline? Split up?",
                               "Understate?"],
    "R — Reverse / Rearrange": ["Interchange components? Other pattern? Other layout?",
                               "Other sequence? Transpose cause and effect?",
                               "Change pace? Change schedule? Turn it backward?",
                               "Turn it upside down? Reverse roles? Change shoes?",
                               "Turn tables? Turn other cheek?"],
}
MAGNIFY = ["What to add? More time? Greater frequency? Stronger? Higher?",
           "Longer? Thicker? Extra value? Plus ingredient? Duplicate?",
           "Multiply? Exaggerate?"]


def cmd_scamper(args):
    print(f"Idea / object to transform: {args.subject}")
    print("Osborn's checklist, rearranged as SCAMPER (Eberle, in Michalko's Thinkertoys):")
    for letter, qs in SCAMPER.items():
        print(f"  {letter}")
        for q in qs:
            print(f"      {q}")
    print("  (Magnify — folded into M above):")
    for q in MAGNIFY:
        print(f"      {q}")
    print("Rule: run EVERY letter, even the ones that look useless —")
    print("one odd prompt is often the stepping stone to the real idea.")
    return 0


# -------------------------------------------------------------------- six hats
HATS = [
    ("WHITE", "facts, figures, information needs and gaps",
     "What do we know? What do we need to find out?"),
    ("RED", "intuition, feelings, emotions — no justification needed",
     "What is my gut feeling about this, right now?"),
    ("BLACK", "judgment and caution — why it will NOT work (must be logical)",
     "What are the risks, flaws, mismatches with facts or policy?"),
    ("YELLOW", "logical positive — why it WILL work, its benefits and value",
     "What is the value here, even in what already happened?"),
    ("GREEN", "creativity — alternatives, proposals, provocations, changes",
     "What are the alternatives? What if we provoke the idea further?"),
    ("BLUE", "overview / process control — thinking about the thinking",
     "Which hat should we wear next? What have we decided so far?"),
]


def cmd_six_hats(args):
    print(f"Topic: {args.topic}")
    print("Rule: everybody wears the SAME hat at the same time.")
    print("A hat is a direction to think, never a label for a person.")
    order = ["BLUE", "WHITE", "GREEN", "YELLOW", "BLACK", "RED", "BLUE"]
    for i, name in enumerate(order, 1):
        mode, question = next((m, q) for n, m, q in HATS if n == name)
        print(f"  {i}. {name} hat — {mode}")
        print(f"     Ask: {question}")
    print("Why it works: parallel thinking, full-spectrum thinking,")
    print("and ego separated from performance (de Bono).")
    return 0


# --------------------------------------------------------------- morphological
def cmd_morphological(args):
    columns = {
        "Material": ["plastic", "metal", "glass", "wood", "paper", "cloth"],
        "Shape": ["cylindrical", "square", "faceted", "sculptured", "flat"],
        "Attachment": ["cap", "no cap", "retracts", "clips on", "magnetic"],
        "Ink source": ["cartridge", "permanent", "refillable", "made of ink"],
    }
    rng = random.Random(args.seed)
    total = 1
    for v in columns.values():
        total *= len(v)
    print(f"Subject: {args.subject}")
    print("Morphological analysis (Zwicky / Koberg & Bagnall):")
    print("  1) list attributes  2) list alternates under each")
    print("  3) run random combinations — inventions are new combinations of old parts.")
    for k, v in columns.items():
        print(f"  {k}: {', '.join(v)}")
    print(f"  Total combinations: {total}")
    print("  Random runs:")
    for i in range(5):
        combo = {k: rng.choice(v) for k, v in columns.items()}
        print(f"    {i + 1}. " + " + ".join(combo.values()))
    print("  Book's example: a cube pen — one corner writes, six faces for ads.")
    return 0


# --------------------------------------------------------------------- reversal
REVERSALS = [
    "Make the statement negative",
    "Do what everybody else does NOT do",
    "Apply the What-If Compass (stretch/shrink, freeze/melt, personalise/de-personalise...)",
    "Change the direction or location of your perspective",
    "Flip-flop the result (if you want more sales, think about fewer)",
    "Turn defeat into victory — or victory into defeat",
]


def cmd_reversal(args):
    print(f"Problem: {args.problem}")
    print("Problem reversal (Charles Thompson, 'What a Great Idea'):")
    for i, r in enumerate(REVERSALS, 1):
        print(f"  {i}. {r}")
    print("Worked move — list how to make it WORSE, then reverse each negative:")
    bad = [("charge high prices for low quality", "charge fair prices for good quality"),
           ("dirty floors", "spotless floors"),
           ("be rude to customers", "be warm and helpful to customers"),
           ("hire careless employees", "hire careful, proud employees"),
           ("encourage shoplifting", "make honest shopping easy and pleasant"),
           ("put no prices on anything", "price everything clearly")]
    for b, good in bad:
        print(f"  - make it worse: {b}  →  reverse: {good}")
    print("Easier to think negatively first, then reverse the negatives.")
    return 0


# ---------------------------------------------------------------------- what-if
def cmd_what_if(args):
    print(f"What if: {args.scenario}")
    print("Trace the reasonable, logical consequences — good, bad and indifferent.")
    print("Do NOT stop at the first laugh; trace a full set of associated realities.")
    consequences = [
        "Immediate, direct consequence",
        "Who benefits / who is harmed",
        "What breaks that used to work",
        "What new thing becomes possible",
        "What people would do to game the new rule",
        "Second-order effect (consequence of the consequence)",
        "What it would cost, and who pays",
        "What happens on a rainy day / at the extreme",
        "What assumption of yours just got exposed",
        "A practical invention hiding inside the fantasy",
    ]
    for i, c in enumerate(consequences, 1):
        print(f"  {i}. {c}")
    print("Book's rule: the first step to implementing a new reality is to imagine it.")
    return 0


# --------------------------------------------------------------------- uses-for
def cmd_uses_for(args):
    print(f"Object: {args.object}  (target: {args.count} uses, {args.minutes} minutes)")
    print("Block-busting 'Uses For' — break functional fixation.")
    print("Forget the name and the normal use. Think of the thing itself:")
    print("  physical: colour, weight, material, speed, odour, size, structure, taste")
    print("  functional: what it DOES, not what it is FOR")
    print("  people: who is involved; misc: cost, reputation, origin, class")
    print("Seed ideas (from the book's brick list): doorstop, boat anchor,")
    print("ballast, sanding block, nut cracker, straightedge, red chalk,")
    print("heat reservoir, leaf press, paper weight, step stool, pendulum weight,")
    print("bell clapper, scale weight, distance standard, water holder (soaked).")
    print("Then ask: what can HEAVY things do? What can SHINY things do?")
    print("(attribute analysis of the object, one attribute at a time)")
    return 0


# -------------------------------------------------------------------------- main
TOOLS = {
    "random-input": cmd_random_input,
    "five-whys": cmd_five_whys,
    "scamper": cmd_scamper,
    "six-hats": cmd_six_hats,
    "morphological": cmd_morphological,
    "reversal": cmd_reversal,
    "what-if": cmd_what_if,
    "uses-for": cmd_uses_for,
}


def demo():
    """Run every tool once with the book's own examples — the verification run."""
    print("=" * 70)
    print("DEMO — every tool, using the book's own worked examples")
    print("=" * 70)
    ns = argparse.Namespace(problem="You are tired of getting unsolicited email",
                            seed=7)
    cmd_random_input(ns)
    print()
    ns = argparse.Namespace(problem="Why has the machine stopped?", answer=None)
    cmd_five_whys(ns)
    print()
    ns = argparse.Namespace(subject="a ball-point pen")
    cmd_scamper(ns)
    print()
    ns = argparse.Namespace(topic="Should we launch the new product now?")
    cmd_six_hats(ns)
    print()
    ns = argparse.Namespace(subject="Improve a ball-point pen", seed=7)
    cmd_morphological(ns)
    print()
    ns = argparse.Namespace(problem="Customer service is bad")
    cmd_reversal(ns)
    print()
    ns = argparse.Namespace(scenario="we never had to sleep")
    cmd_what_if(ns)
    print()
    ns = argparse.Namespace(object="a brick", count=25, minutes=5)
    cmd_uses_for(ns)
    print()
    print("DEMO OK — all 8 tools ran.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="tool")
    r = sub.add_parser("random-input"); r.add_argument("problem"); r.add_argument("--seed", type=int, default=7)
    f = sub.add_parser("five-whys"); f.add_argument("problem"); f.add_argument("--answer", action="append")
    s = sub.add_parser("scamper"); s.add_argument("subject")
    h = sub.add_parser("six-hats"); h.add_argument("topic")
    m = sub.add_parser("morphological"); m.add_argument("subject"); m.add_argument("--seed", type=int, default=7)
    v = sub.add_parser("reversal"); v.add_argument("problem")
    w = sub.add_parser("what-if"); w.add_argument("scenario")
    u = sub.add_parser("uses-for"); u.add_argument("object"); u.add_argument("--count", type=int, default=25); u.add_argument("--minutes", type=int, default=5)
    args = p.parse_args(argv)
    if not args.tool:
        demo()
        return 0
    return TOOLS[args.tool](args)


if __name__ == "__main__":
    sys.exit(main())
