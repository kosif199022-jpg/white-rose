#!/usr/bin/env python3
"""Fallacy detector — rebuilt from the logic of
"Critical Thinking & Logic Mastery" (Thinknetic / Shaiel Ben-Ephraim).

Two engines:
  1. FORMAL: parses "If P then Q" / "P or Q" / "Not both P and Q" /
     "All A are B" arguments and classifies them as VALID (modus ponens,
     modus tollens, disjunctive syllogism, conjunctive argument) or as one
     of the book's five formal fallacies:
       - affirming the consequent
       - denying the antecedent
       - affirming a disjunct
       - denying a conjunct
       - undistributed middle
  2. INFORMAL: heuristic pattern detectors for the book's 17 informal
     fallacies. These are heuristics, not proofs: they flag suspicious
     surface patterns and explain WHY the pattern is suspect, so a human
     can judge. A flag is a question, not a verdict.

Usage:
    python3 critical_thinking_logic_mastery.py            # runs built-in tests
    python3 critical_thinking_logic_mastery.py "text..."  # analyses the text
"""

import re
import sys
from dataclasses import dataclass, field


# ---------------------------------------------------------------- formal ---
@dataclass
class FormalResult:
    verdict: str          # "valid" | "fallacy" | "unknown"
    name: str             # e.g. "modus ponens" / "affirming the consequent"
    explanation: str


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower().rstrip("."))


def _split_conditional(text: str):
    """Return (antecedent, consequent) for 'if P then Q' / 'if P, Q'."""
    m = re.search(r"\bif\s+(.+?)\s*,?\s*then\s+(.+)", text, re.I)
    if m:
        return _norm(m.group(1)), _norm(m.group(2))
    m = re.search(r"\bif\s+(.+?),\s*(.+)", text, re.I)
    if m:
        return _norm(m.group(1)), _norm(m.group(2))
    return None, None


_STOP = {"the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
         "can", "could", "will", "would", "shall", "should", "may", "might",
         "do", "does", "did", "he", "she", "it", "they", "we", "you", "i",
         "his", "her", "their", "my", "your", "our", "this", "that",
         "him", "them", "us", "to", "of", "in", "on", "for", "with", "by",
         "at", "from", "as", "and", "or"}


def _canon(s: str):
    """Canonical form of a proposition: (negated?, frozenset of content words).

    Handles 'does not rain' vs 'rains', 'cannot' vs 'not', plurals, and
    different subjects ('Sally can play the piano' vs 'she plays the piano').
    """
    s = s.lower()
    s = s.replace("cannot", " not ").replace("can't", " not ").replace("n't", " not ")
    neg = bool(re.search(r"\b(not|never|no)\b", s))
    s = re.sub(r"\b(not|never|no)\b", " ", s)
    words = set()
    for w in re.findall(r"[a-z]+", s):
        if w in _STOP:
            continue
        # crude stemming so "attracts" == "attracted" == "attract"
        if len(w) > 5 and w.endswith("ing"):
            w = w[:-3]
        elif len(w) > 4 and w.endswith("ed"):
            w = w[:-2]
        elif len(w) > 3 and w.endswith("s"):
            w = w[:-1]
        words.add(w)
    return neg, frozenset(words)


def _same(a: str, b: str) -> bool:
    """Same proposition (same polarity, overlapping content words)."""
    na, wa = _canon(a)
    nb, wb = _canon(b)
    if na != nb or not wa or not wb:
        return False
    return wa == wb or wa <= wb or wb <= wa or len(wa & wb) / len(wa | wb) >= 0.5


def _is_negation(a: str, b: str) -> bool:
    """True if b is the negation of a (opposite polarity, same content)."""
    na, wa = _canon(a)
    nb, wb = _canon(b)
    if na == nb or not wa or not wb:
        return False
    return wa == wb or wa <= wb or wb <= wa or len(wa & wb) / len(wa | wb) >= 0.5


def check_conditional(conditional: str, premise2: str, conclusion: str) -> FormalResult:
    """Classify a conditional argument: If P then Q; <premise2>; therefore <conclusion>."""
    p, q = _split_conditional(conditional)
    if not p:
        return FormalResult("unknown", "not a conditional",
                            "No 'If P then Q' pattern found.")
    p2, c = premise2, conclusion
    # Modus ponens: P; therefore Q
    if _same(p2, p) and _same(c, q):
        return FormalResult("valid", "modus ponens",
                            "If P then Q; P is true; therefore Q must follow.")
    # Modus tollens: not Q; therefore not P
    if _is_negation(q, p2) and _is_negation(p, c):
        return FormalResult("valid", "modus tollens",
                            "If P then Q; Q is false; therefore P cannot be true.")
    # Affirming the consequent: Q; therefore P
    if _same(p2, q) and _same(c, p):
        return FormalResult("fallacy", "affirming the consequent",
                            "Q being true does not prove P: something else could "
                            "have caused Q. (Book example: flak over Bucharest "
                            "did not prove it was the oil-refinery target.)")
    # Denying the antecedent: not P; therefore not Q
    if _is_negation(p, p2) and _is_negation(q, c):
        return FormalResult("fallacy", "denying the antecedent",
                            "Not-P does not prove not-Q: Q could still happen "
                            "for another reason.")
    return FormalResult("unknown", "unclassified conditional",
                        "Form does not match ponens, tollens, or the two "
                        "classic conditional fallacies.")


def check_disjunction(disjunction: str, premise2: str, conclusion: str,
                      exclusive: bool = False) -> FormalResult:
    """'P or Q' arguments. Inclusive 'or' is the default (either or both)."""
    m = re.search(r"(.+?)\s+or\s+(.+)", disjunction, re.I)
    if not m:
        return FormalResult("unknown", "not a disjunction", "No 'P or Q' found.")
    a, b = _norm(m.group(1)), _norm(m.group(2))
    p2, c = premise2, conclusion
    # Disjunctive syllogism (valid): not P; therefore Q
    if _is_negation(a, p2) and _same(c, b):
        return FormalResult("valid", "disjunctive syllogism",
                            "P or Q; not P; therefore Q. Valid.")
    if _is_negation(b, p2) and _same(c, a):
        return FormalResult("valid", "disjunctive syllogism",
                            "P or Q; not Q; therefore P. Valid.")
    # Affirming a disjunct (fallacy for inclusive or): P; therefore not Q
    if _same(p2, a) and _is_negation(b, c):
        if exclusive:
            return FormalResult("valid", "exclusive disjunction",
                                "With an exclusive or, affirming one disjunct "
                                "really does deny the other.")
        return FormalResult("fallacy", "affirming a disjunct",
                            "With an inclusive or, P being true does not rule "
                            "out Q: both can be true (Celia could love both a "
                            "puppy and a kitten).")
    if _same(p2, b) and _is_negation(a, c):
        if exclusive:
            return FormalResult("valid", "exclusive disjunction",
                                "With an exclusive or, affirming one disjunct "
                                "really does deny the other.")
        return FormalResult("fallacy", "affirming a disjunct",
                            "With an inclusive or, Q being true does not rule out P.")
    return FormalResult("unknown", "unclassified disjunction",
                        "Form does not match the syllogism or the fallacy.")


def check_conjunction(statement: str, premise2: str, conclusion: str) -> FormalResult:
    """'Not both P and Q' arguments."""
    m = re.search(r"not both\s+(.+?)\s+and\s+(.+)", statement, re.I)
    if not m:
        return FormalResult("unknown", "not a conjunction", "No 'not both P and Q' found.")
    a, b = _norm(m.group(1)), _norm(m.group(2))
    p2, c = premise2, conclusion
    # Valid conjunctive argument: P; therefore not Q
    if _same(p2, a) and _is_negation(b, c):
        return FormalResult("valid", "conjunctive argument",
                            "Not both P and Q; P; therefore not Q. Valid.")
    if _same(p2, b) and _is_negation(a, c):
        return FormalResult("valid", "conjunctive argument",
                            "Not both P and Q; Q; therefore not P. Valid.")
    # Denying a conjunct (fallacy): not P; therefore Q
    if _is_negation(a, p2) and _same(c, b):
        return FormalResult("fallacy", "denying a conjunct",
                            "Not-P does not prove Q: both could be false "
                            "(Anthony could be neither Catholic nor atheist).")
    if _is_negation(b, p2) and _same(c, a):
        return FormalResult("fallacy", "denying a conjunct",
                            "Not-Q does not prove P: both could be false.")
    return FormalResult("unknown", "unclassified conjunction",
                        "Form does not match the valid form or the fallacy.")


def check_syllogism(premise1: str, premise2: str, conclusion: str) -> FormalResult:
    """'All A are B. All C are B. Therefore all C are A.' -> undistributed middle."""
    def all_form(s):
        m = re.match(r"all\s+(.+?)\s+(?:are|is)\s+(.+)", _norm(s))
        return (m.group(1), m.group(2)) if m else None

    def term(s):
        return _canon(s)[1]

    f1, f2, fc = all_form(premise1), all_form(premise2), all_form(conclusion)
    if not (f1 and f2 and fc):
        return FormalResult("unknown", "not a categorical syllogism",
                            "Expected 'All X are Y' premises.")
    # Valid Barbara form: All A are B; All B are C; therefore All A are C
    if term(f1[1]) == term(f2[0]) and term(fc[0]) == term(f1[0]) and term(fc[1]) == term(f2[1]):
        return FormalResult("valid", "Barbara syllogism",
                            "Middle term B is distributed in the first premise.")
    # Undistributed middle: All A are B; All C are B; therefore All C are A
    if term(f1[1]) == term(f2[1]) and term(fc[0]) == term(f2[0]) and term(fc[1]) == term(f1[0]):
        return FormalResult("fallacy", "undistributed middle",
                            f"The middle term '{f1[1]}' is never distributed: "
                            "sharing a property does not make two groups the "
                            "same (all insects are animals; all mammals are "
                            "animals; mammals are not insects).")
    return FormalResult("unknown", "unclassified syllogism",
                        "Form matches neither Barbara nor the undistributed middle.")


def affirming_consequent_exception(single_possible_cause: bool) -> FormalResult:
    """Book ch. 4: affirming the consequent stops being a fallacy when the
    consequent can have only ONE possible cause (the canary in the coal mine:
    a dead canary means toxic gas, because the miners used young healthy birds)."""
    if single_possible_cause:
        return FormalResult("valid", "affirming the consequent — single-cause exception",
                            "With only one possible cause, Q really does prove P.")
    return FormalResult("fallacy", "affirming the consequent",
                        "Q could have other causes; affirming P from Q is a fallacy.")


def denying_antecedent_exception(antecedent_necessary: bool) -> FormalResult:
    """Book ch. 4: denying the antecedent stops being a fallacy when the
    antecedent is a NECESSARY condition for the consequent (Zoe: no high-school
    diploma means no college place next year)."""
    if antecedent_necessary:
        return FormalResult("valid", "denying the antecedent — necessary-condition exception",
                            "P is a necessary condition for Q, so not-P really does imply not-Q.")
    return FormalResult("fallacy", "denying the antecedent",
                        "Not-P does not prove not-Q: Q could still happen another way.")


def classify_appeal_to_ignorance(possibilities: int, ruled_out: int,
                                 legal_presumption: bool = False,
                                 all_possibilities_disclosed: bool = True) -> FormalResult:
    """Book ch. 5: absence of proof is proof ONLY when the possibilities are
    finite and all but one are ruled out in good faith with full disclosure
    (Josie at one of two Starbucks; the island with four men, three infertile),
    or when a legal presumption (innocence) dictates the conclusion."""
    if legal_presumption:
        return FormalResult("valid", "appeal to ignorance — legal-presumption exception",
                            "The presumption of innocence decides the case when evidence is absent.")
    if possibilities > 0 and ruled_out >= possibilities - 1 and all_possibilities_disclosed:
        return FormalResult("valid", "appeal to ignorance — exhausted-possibilities exception",
                            "Every alternative but one is ruled out, so the last one must hold.")
    return FormalResult("fallacy", "appeal to ignorance",
                        "Absence of proof proves nothing while other possibilities remain open.")


# -------------------------------------------------------------- informal ---
@dataclass
class InformalHit:
    fallacy: str
    confidence: str       # "high" | "medium" | "low"
    why: str
    fix: str


# Each entry: (fallacy, regexes, why, fix). Patterns are deliberately
# conservative: a hit means "look closer", never "this IS a fallacy".
_PATTERNS = [
    ("hasty generalization", [r"\ball\b\s+\w+\s+are\b.*\b(because|after|since)\b.*\b(i (met|saw|heard)|my (friend|neighbour|neighbor)|once|one time)\b",
                               r"\b(always|never)\b.*\b(all|every|each)\b.*\b(because|i (saw|met|heard))\b",
                               r"\b(all|every)\s+\w+\s+(are|is)\s+\w+\b.*\b(i know (one|two|a few)|i met)\b",
                               r"\b(my (uncle|aunt|friend|grandfather|grandmother|cousin|neighbour|neighbor|dad|mom|father|mother|brother|sister)|one (person|example|case))\b.*\b(so|therefore|that('s| is) why)\b.*\b(is|are)\s+(safe|good|bad|true|false|fine|ok|okay|healthy|dangerous)\b"],
     "A whole group is judged from one or a few cases — a biased or tiny sample.",
     "Ask: how big was the sample, and was it representative of the whole group?"),
    ("appeal to ignorance", [r"\b(no (one|body) has .* (proved|proven|shown|disproved)|no evidence|never been (proved|proven|disproved|shown)|nobody (has|could) prove)\b.*\b(therefore|so|must (be|not be)|is(n't| not) (true|false|real))\b",
                              r"\b(therefore|so)\b.*\b(must be true|false|does(n't| not) exist|is(n't| not) real)\b.*\b(because (there is )?no (proof|evidence))\b"],
     "Absence of proof is treated as proof of absence — but an untested claim is undecided, not false.",
     "Ask: have all alternatives really been ruled out, or is the evidence simply missing?"),
    ("appeal to authority (false)", [r"\b(because|since|as)\s+([A-Z][a-z]+ )?(said so|says so|said it|told me)\b",
                                      r"\b(famous|celebrity|actor|star|influencer)\b.*\b(said|recommends|uses|endorses)\b.*\b(therefore|so|must)\b",
                                      r"\b(according to|as .* said)\b.*\b(therefore|so it must|so you should)\b"],
     "Truth is outsourced to a person whose expertise does not cover the claim.",
     "Ask: is this authority a real expert on THIS topic, and what do other experts say?"),
    ("appeal to emotion", [r"\b(please|i beg you|have pity|feel sorry|think of the (children|poor|families))\b.*\b(therefore|so|must|should)\b",
                            r"\b(if you (don't|do not)|or (else|else you'll|you will))\b.*\b(you('ll| will) (regret|suffer|be sorry|die|lose))\b",
                            r"\b(heartbreaking|disgusting|outrageous|shameful)\b.*\b(therefore|so|clearly|obviously)\b"],
     "Feelings are doing the work that evidence should do.",
     "Ask: strip the emotion out — what evidence remains for the claim?"),
    ("black-or-white fallacy", [r"\b(either|only two (choices|options)|you('re| are) (either|with us or)|no middle ground)\b.*\b(or)\b",
                                 r"\b(you must choose|it's either|either you|two options only)\b"],
     "Only two extremes are offered while real alternatives exist in between.",
     "Ask: list a third option. If one exists easily, the dilemma was fake."),
    ("middle ground fallacy", [r"\b(the )?truth (is|lies) (in the middle|somewhere in (the middle|between)|halfway)\b",
                                r"\b(let's (just )?compromise|meet (in the middle|halfway))\b.*\b(therefore|so|best)\b"],
     "The middle is picked because it is the middle, not because it is best on the merits.",
     "Ask: judge each option on its own merits — sometimes one extreme IS right."),
    ("false cause (post hoc)", [r"\b(after|since|whenever)\b.*\b(happened|occurred|came)\b.*\b(therefore|so|that('s| is) why|because of that)\b",
                                 r"\b(after .* therefore .* caused|caused .* because .* happened (first|after|before))\b",
                                 r"\b(every time .* (then|after that)|whenever .* (then|afterwards))\b.*\b(therefore|so)\b"],
     "Sequence is confused with causation: 'after this' is not 'because of this'.",
     "Ask: could a third factor cause both, or is it coincidence? Test with a control."),
    ("red herring", [r"\b(but )?what about\b",
                     r"\b(that('s| is) irrelevant|changing the subject|anyway,)\b.*\b(let's talk about|what about)\b"],
     "An irrelevant issue is thrown in to distract from the claim at hand.",
     "Ask: does this new point bear on the original claim at all? If not, set it aside."),
    ("slippery slope", [r"\b(first|once you|if we allow|if you (let|allow|start))\b.*\b(then|next|soon|eventually|before long)\b.*\b(then|will|inevitabl|slippery)\b",
                         r"\b(gateway|slippery slope|one step (away|from)|it('ll| will) lead to)\b"],
     "One small step is claimed to force a whole chain of disasters, with no evidence for the links.",
     "Ask: is each step actually forced, or can the chain stop? Demand evidence per link."),
    ("false analogy", [r"\b(just like|same as|exactly like|no different (from|than))\b.*\b(therefore|so|must|should)\b",
                        r"\b(is like|are like)\b.*\b(so|therefore|that('s| is) why)\b"],
     "Two things alike in one respect are treated as alike in every respect that matters.",
     "Ask: is the shared feature the one the conclusion actually depends on?"),
    ("sunk cost fallacy", [r"\b(already (spent|invested|paid|put in)|spent (so much|a lot|years))\b.*\b(so|therefore|must|can't|cannot|have to)\b.*\b(continue|keep (going|on)|stay|finish)\b",
                            r"\b(get (my|our) money('s| s) worth|after all (i|we) (spent|invested|gave))\b"],
     "Past, unrecoverable investment is used to justify continuing a bad course.",
     "Ask: ignoring what is already spent, would you start this again today? Set a cut-loss limit in advance."),
    ("appeal to the people (bandwagon)", [r"\b(everyone|everybody|most people|all the cool|millions of)\b.*\b(does|do|uses|use|believes|believe|agrees)\b.*\b(therefore|so|must|should)\b",
                                           r"\b(best-?selling|most popular|everyone('s| is) (doing|buying|using))\b.*\b(so|therefore|you should)\b"],
     "Popularity is substituted for evidence.",
     "Ask: would the claim be true if nobody believed it? Judge the reasons, not the crowd."),
    ("straw man", [r"\bso (you('re| are)|you think|you('re| are) saying)\b.*\b(all|every|always|never|nobody|everyone)\b",
                    r"\b(you (just )?want|you (just )?say)\b.*\b(to (destroy|ban|kill|end|abolish) (all|every|everything))\b"],
     "The opponent's position is replaced with a weaker, exaggerated version and attacked instead.",
     "Ask: would the opponent recognise this as their own view? Steel-man it first."),
    ("appeal to force", [r"\b(or else|if you don'?t\b.*\b(i('ll| will)|you('ll| will) (regret|pay|suffer|lose)))\b",
                         r"\b(do (it|this)|agree)\b.*\b(or (i('ll| will)|you('ll| will)))\b"],
     "A threat replaces a reason — coercion, not argument.",
     "Ask: does the threatened consequence have any logical link to the claim?"),
    ("fallacy fallacy", [r"\b(your argument .* (fallacy|fallacious|invalid)|that('s| is) a fallacy)\b.*\b(therefore|so)\b.*\b(you('re| are) wrong|(your|the) claim is (false|wrong)|it('s| is) (false|wrong))\b",
                         r"\b(because .* fallacy\b.*\btherefore .* (false|wrong|untrue))\b"],
     "A badly argued claim is declared false — but a true claim can be argued badly.",
     "Ask: fix the argument; the claim may still stand on better reasons."),
    ("begging the question", [r"\b(because|since)\b.*\b(is (popular|good|true|right|best))\b.*\b(because .* (popular|good|true|right|best))\b"],
     "The premise restates the conclusion instead of supporting it.",
     "Ask: does the premise give a reason that comes BEFORE the conclusion, or just repeat it?"),
]


def detect_informal(text: str):
    """Return a list of InformalHit for heuristic pattern matches."""
    hits = []
    low = text.lower()
    for fallacy, patterns, why, fix in _PATTERNS:
        for pat in patterns:
            if re.search(pat, low):
                conf = "high" if len(pat) > 60 else "medium"
                hits.append(InformalHit(fallacy, conf, why, fix))
                break
    return hits


def analyse(text: str) -> str:
    """Full analysis of a free-text argument: informal scan + formal check if structured."""
    out = [f"INPUT: {text}", ""]
    hits = detect_informal(text)
    if hits:
        out.append("INFORMAL FLAGS (heuristics — investigate, do not take as verdict):")
        for h in hits:
            out.append(f"  - {h.fallacy} [{h.confidence}]: {h.why}")
            out.append(f"    Counter-move: {h.fix}")
    else:
        out.append("INFORMAL FLAGS: none — no suspicious surface pattern found.")
    out.append("")
    # If the text contains an explicit conditional, try the formal engine.
    p, q = _split_conditional(text)
    if p:
        out.append(f"FORMAL: conditional detected — If '{p}' then '{q}'.")
        out.append("  Give premise 2 and a conclusion to classify it "
                  "(modus ponens / tollens / affirming the consequent / "
                  "denying the antecedent).")
    return "\n".join(out)


# ------------------------------------------------------------------ tests ---
def _run_tests():
    passed = failed = 0

    def check(label, got, want_verdict, want_name=None):
        nonlocal passed, failed
        ok = got.verdict == want_verdict and (want_name is None or want_name in got.name)
        print(f"  {'PASS' if ok else 'FAIL'}  {label}: {got.verdict} / {got.name}")
        if ok:
            passed += 1
        else:
            failed += 1
            print(f"        expected {want_verdict}/{want_name}; got: {got.explanation}")

    print("FORMAL — conditional (book examples, paraphrased):")
    check("modus ponens",
          check_conditional("If it rains then the ground is wet", "It rains", "The ground is wet"),
          "valid", "modus ponens")
    check("modus tollens",
          check_conditional("If it rains then the ground is wet", "The ground is not wet", "It does not rain"),
          "valid", "modus tollens")
    check("affirming the consequent (flak over Bucharest)",
          check_conditional("If we are over the target then we catch flak", "We catch flak", "We are over the target"),
          "fallacy", "affirming the consequent")
    check("denying the antecedent",
          check_conditional("If Elmer buys a new car then he attracts women", "Elmer did not buy a new car", "Women are not attracted to him"),
          "fallacy", "denying the antecedent")
    print("FORMAL — disjunction / conjunction:")
    check("affirming a disjunct (inclusive or)",
          check_disjunction("Sally can play the piano or the violin", "She plays the piano", "She cannot play the violin"),
          "fallacy", "affirming a disjunct")
    check("exclusive disjunct is valid",
          check_disjunction("Chris will play Thor or Loki", "Chris will play Thor", "Chris will not play Loki", exclusive=True),
          "valid", "exclusive")
    check("disjunctive syllogism",
          check_disjunction("Sally can play the piano or the violin", "She does not play the piano", "She plays the violin"),
          "valid", "disjunctive syllogism")
    check("denying a conjunct (Anthony)",
          check_conjunction("Anthony is not both Catholic and atheist", "Anthony is not Catholic", "He is an atheist"),
          "fallacy", "denying a conjunct")
    check("conjunctive argument (valid)",
          check_conjunction("Anthony is not both Catholic and atheist", "Anthony is Catholic", "He is not an atheist"),
          "valid", "conjunctive argument")
    print("FORMAL — syllogism:")
    check("undistributed middle (mammals/insects)",
          check_syllogism("All insects are animals", "All mammals are animals", "All mammals are insects"),
          "fallacy", "undistributed middle")
    check("Barbara (valid)",
          check_syllogism("All gold is a precious metal", "All precious metals are traded internationally", "All gold is traded internationally"),
          "valid", "Barbara")

    print("FORMAL — exceptions from the newly read chapters (book 2, ch. 4–5):")
    check("canary: single possible cause -> not a fallacy",
          affirming_consequent_exception(True), "valid", "single-cause")
    check("canary: several possible causes -> fallacy",
          affirming_consequent_exception(False), "fallacy", "affirming the consequent")
    check("Zoe: antecedent is a necessary condition -> valid",
          denying_antecedent_exception(True), "valid", "necessary-condition")
    check("Zoe: antecedent not necessary -> fallacy",
          denying_antecedent_exception(False), "fallacy", "denying the antecedent")
    check("Josie: 2 places, 1 ruled out -> valid",
          classify_appeal_to_ignorance(2, 1), "valid", "exhausted")
    check("pea shells: hidden 4th possibility -> fallacy",
          classify_appeal_to_ignorance(3, 2, all_possibilities_disclosed=False),
          "fallacy", "appeal to ignorance")
    check("presumption of innocence -> valid by convention",
          classify_appeal_to_ignorance(0, 0, legal_presumption=True),
          "valid", "legal-presumption")

    print("INFORMAL — book examples (paraphrased):")
    cases = [
        ("Everyone uses credit cards online these days, so it must be pretty safe.",
         "appeal to the people"),
        ("I have already spent three years on this degree I hate, so I must finish it.",
         "sunk cost"),
        ("No one has ever proved ghosts do not exist, therefore ghosts are real.",
         "appeal to ignorance"),
        ("If we allow this small change, next they will ban everything. It is a slippery slope.",
         "slippery slope"),
        ("After the Aztecs sacrificed people, harvests were good, therefore sacrifices caused the harvests.",
         "false cause"),
        ("So you are saying we should ban all cars? That is absurd.",
         "straw man"),
        ("Either you are with us or against us. There is no middle ground here.",
         "black-or-white"),
        ("The truth lies somewhere in the middle, so let us just compromise.",
         "middle ground"),
        ("My uncle smoked all his life and lived to 90, so smoking is safe.",
         "hasty generalization"),
        ("Do this or I will make sure you lose your job.",
         "appeal to force"),
        ("Your argument used a fallacy, therefore your claim is false.",
         "fallacy fallacy"),
    ]
    for text, want in cases:
        hits = detect_informal(text)
        names = [h.fallacy for h in hits]
        ok = any(want in n for n in names)
        print(f"  {'PASS' if ok else 'FAIL'}  {want}: flagged={names}")
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)

    print("INFORMAL — clean controls (should flag nothing):")
    controls = [
        "Water boils at 100 degrees Celsius at sea level, as measured in the lab.",
        "The study of 4,000 patients found the drug reduced symptoms by 30 percent.",
        "If the battery is dead, the car will not start; the battery is dead, so the car will not start.",
    ]
    for text in controls:
        hits = detect_informal(text)
        ok = not hits
        print(f"  {'PASS' if ok else 'FAIL'}  control flagged={ [h.fallacy for h in hits] } :: {text[:60]}...")
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)

    print(f"\nRESULT: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(analyse(" ".join(sys.argv[1:])))
    else:
        ok = _run_tests()
        sys.exit(0 if ok else 1)
