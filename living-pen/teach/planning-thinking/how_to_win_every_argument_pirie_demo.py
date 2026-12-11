#!/usr/bin/env python3
"""How to Win Every Argument — Madsen Pirie (lesson demo).

Three tools, standard library only:
  1. classify(text)        — heuristic fallacy classifier (Arabic + English)
  2. check_conditional()   — modus ponens / tollens vs. affirming the
                             consequent / denying the antecedent
  3. check_syllogism()     — distribution checks on a 3-line syllogism
  4. run_drills()          — 10 debate drills with answer key

Run:  python3 how_to_win_every_argument_pirie_demo.py
Exit 0 when every internal check passes.
"""

from __future__ import annotations

import sys

# ---------------------------------------------------------------------------
# 1. Fallacy knowledge base: id, Arabic name, English/Latin name, family,
#    keyword markers (lower-cased substrings), and the one-line reply.
# ---------------------------------------------------------------------------
FALLACIES = [
    ("abusive_analogy", "التشبيه المُهين", "Abusive analogy", "افتراض",
     ["like a", "just like a", "كأنه", "مثل", "يشبه"],
     "التشبيه ظريف لكنه لا يمس الدليل؛ ما الدليل على الادعاء نفسه؟"),
    ("ad_baculum", "الاحتجاج بالقوة", "Ad baculum", "إقحام",
     ["or else", "otherwise", "وإلا", "سوف تندم", "هدد", "تهديد"],
     "هذا تهديد لا حجة؛ لنناقش الادعاء نفسه."),
    ("ad_hominem", "الهجوم على الشخص", "Ad hominem", "إقحام",
     ["you are", "you're a", "أنت", "شخصك", "أنت نفسك"],
     "حتى لو صح ما قيل عني، فالحجة تبقى كما هي؛ رد على الحجة."),
    ("ad_ignorantiam", "الاحتجاج بالجهل", "Ad ignorantiam", "إغفال",
     ["no one has proved", "nobody proved", "لم يثبت أحد", "لم يستطع أحد",
      "prove it isn't", "أثبت أنه ليس"],
     "الادعاء لك والدليل عليك؛ عدم الدحض ليس إثباتًا."),
    ("ad_populum", "الاحتجاج بالجمهور", "Ad populum", "إقحام",
     ["everybody", "everyone knows", "الجميع يعرف", "كل الناس", "الملايين"],
     "العدد لا يصوت على الحقيقة؛ ما الدليل؟"),
    ("ad_verecundiam", "السلطة الزائفة", "Ad verecundiam", "إقحام",
     ["famous actor", "celebrity", "نجم", "مشهور", "قال الخبير"],
     "احترامه في مجاله لا ينقل خبرته إلى هذا المجال."),
    ("affirming_consequent", "إثبات التالي", "Affirming the consequent", "صورية",
     ["if he were guilty he would", "he did it, so he must"],
     "للنتيجة الواحدة أسباب كثيرة؛ وجودها يرجح السبب ولا يثبته."),
    ("analogical", "التشبيه الخادع", "Analogical fallacy", "افتراض",
     ["just as", "in the same way", "كما أن", "تمامًا كما"],
     "التشابه يتوقف هنا؛ ما وجه الشبه المثبت؟"),
    ("antiquitam", "الاحتجاج بالقدم", "Ad antiquitam", "افتراض",
     ["always been done", "هكذا دائمًا", "منذ القدم", "تقليدي"],
     "العمر وصف لا حجة؛ ما الدليل على الفكرة نفسها؟"),
    ("bifurcation", "الثنائية الزائفة", "Bifurcation", "افتراض",
     ["either you are with us or", "معنا أو ضدنا", "خياران فقط", "إما هذا أو ذاك"],
     "هل هذان هما الخياران الوحيدان فعلًا؟ أرني الثالث المخفي."),
    ("complex_question", "السؤال المركب", "Complex question", "افتراض",
     ["have you stopped", "هل توقفت عن", "متى ستتوقف"],
     "سؤالك يفترض أمرًا لم يثبت؛ لنثبته أولًا."),
    ("cum_hoc", "التزامن ليس سببية", "Cum hoc / Post hoc", "افتراض",
     ["after that", "بعد ذلك", "منذ أن", "since then", "correlated"],
     "المصاحبة في الزمان ليست سببية؛ أين الآلية والانتظام؟"),
    ("equivocation", "الالتباس اللفظي", "Equivocation", "لغوية",
     ["depends what you mean", "ماذا تقصد بـ"],
     "أي معنى تقصد بهذه الكلمة هنا؟ حددها قبل أن نبني عليها."),
    ("false_precision", "الدقة الزائفة", "False precision", "إغفال",
     ["63 per cent", "per cent more", "بالمئة", "%", "أظهرت الدراسات أن 43"],
     "الرقم دقيق لكن القياس غير دقيق؛ أرني الأداة وهامش الخطأ."),
    ("gambler", "مغالطة المقامر", "Gambler's fallacy", "افتراض",
     ["due for", "we are due", "حان دوره", "لا بد أن يأتي", "third time lucky"],
     "الحدث المستقل لا يتذكر الماضي؛ احتمال التالي كما كان."),
    ("genetic", "المغالطة الجينية", "Genetic fallacy", "إقحام",
     ["came from", "invented by", "من اختراع", "مصدرها"],
     "لنفترض أن أسوأ الناس قالها؛ هل الادعاء صحيح أم خطأ؟"),
    ("loaded_words", "الكلمات المحمّلة", "Loaded words", "إقحام",
     ["regime", "نظام قمعي", "عصابة", "الخونة"],
     "استبدل اللفظ المحمل بمرادف محايد؛ هل بقيت الحجة قائمة؟"),
    ("misericordiam", "الاحتجاج بالشفقة", "Ad misericordiam", "إقحام",
     ["think of his children", "فكر في أطفاله", "المسكين", "poor man"],
     "الشفقة مفهومة لكنها لا تجيب: هل الادعاء صحيح؟"),
    ("non_anticipation", "عدم التوقع", "Non-anticipation", "افتراض",
     ["why wasn't it done before", "لماذا لم يفعله أحد من قبل", "لو كان جيدًا"],
     "الجيد قد يتأخر اكتشافه؛ ما الدليل على الفكرة نفسها؟"),
    ("novitam", "الاحتجاج بالجدة", "Ad novitam", "افتراض",
     ["brand new", "جديد كليًا", "أحدث صيحة", "the latest"],
     "الجدة وصف لا حجة؛ ما الدليل على الفكرة نفسها؟"),
    ("petitio", "المصادرة على المطلوب", "Petitio principii", "افتراض",
     ["because it is right", "لأنه صحيح", "because justice requires"],
     "هذا إعادة صياغة للنتيجة لا دليل عليها؛ ما الدليل المستقل؟"),
    ("poisoning_well", "تسميم البئر", "Poisoning the well", "إقحام",
     ["only an idiot", "لا يقول ذلك إلا جاهل", "everyone except a fool"],
     "الإهانة المسبقة لا تغني عن الدليل؛ ما الدليل؟"),
    ("red_herring", "الرنجة الحمراء", "Red herring", "إقحام",
     ["but what about", "لكن ماذا عن", "let's talk about"],
     "هذا ممتع لكن السؤال الأصلي كان كذا؛ ما جوابه؟"),
    ("slippery_slope", "المنحدر الزلق", "Slippery slope", "إقحام",
     ["will lead to", "سيؤدي إلى", "before we know it", "ثم", "next thing"],
     "أرني الآلية التي تجعل الخطوة التالية حتمية."),
    ("straw_man", "رجل القش", "Straw man", "إغفال",
     ["so you want", "إذن أنت تريد", "أنتم تريدون إلغاء كل شيء"],
     "هذا ليس موقفي؛ أعد صياغته بأمانة ثم رد عليه."),
    ("tu_quoque", "أنت أيضًا", "Tu quoque", "إقحام",
     ["you do it too", "أنت تفعل ذلك أيضًا", "وأنت أيضًا"],
     "حتى لو فعلت ذلك، فهذا لا يجيب عن الاتهام؛ رد على الادعاء."),
    ("wishful", "التفكير بالتمني", "Wishful thinking", "إقحام",
     ["it must be true", "لا بد أن ينجح", "must succeed"],
     "الرغبة لا تغير الواقع؛ ما الدليل؟"),
]


def classify(text):
    """Return a ranked list of (fallacy_id, name_ar, name_en, family, reply).

    Markers are weighted by length, so a long specific marker (e.g.
    «أنت تفعل ذلك أيضًا») outranks a short generic one (e.g. «أنت»).
    """
    lowered = text.lower()
    scored = []
    for fid, name_ar, name_en, family, markers, reply in FALLACIES:
        hits = [m for m in markers if m.lower() in lowered]
        if hits:
            weight = sum(len(m) for m in hits)
            scored.append((weight, len(hits), fid, name_ar, name_en,
                            family, reply, hits))
    scored.sort(key=lambda row: (-row[0], -row[1], row[2]))
    return [
        {"id": fid, "name_ar": name_ar, "name_en": name_en,
         "family": family, "reply": reply, "markers": hits}
        for _, _, fid, name_ar, name_en, family, reply, hits in scored
    ]


# ---------------------------------------------------------------------------
# 2. Conditional checker.
#    Conditional: "if A then B".  `observed` is one of:
#      "A" (antecedent affirmed), "not B" (consequent denied),
#      "B" (consequent affirmed), "not A" (antecedent denied).
#    `claimed` is what the arguer concludes: "B", "not A", "A", "not B".
# ---------------------------------------------------------------------------
def check_conditional(observed, claimed):
    valid = {("A", "B"): "modus ponens (صحيح)",
             ("not B", "not A"): "modus tollens (صحيح)"}
    fallacy = {("B", "A"): "إثبات التالي — fallacy",
               ("not A", "not B"): "إنكار المقدَّم — fallacy"}
    key = (observed, claimed)
    if key in valid:
        return {"valid": True, "form": valid[key]}
    if key in fallacy:
        return {"valid": False, "form": fallacy[key]}
    return {"valid": False, "form": "لا يلزم شيء من هذا — no conclusion follows"}


# ---------------------------------------------------------------------------
# 3. Syllogism checker.
#    A statement is (quantifier, subject, predicate, polarity) where
#    quantifier in {"all", "some", "no", "some-not"} and polarity is
#    True for affirmative, False for negative (derived from quantifier).
#    Distribution rule: universals ("all"/"no") distribute the subject;
#    negatives ("no"/"some-not") distribute the predicate.
# ---------------------------------------------------------------------------
def _distributed(statement):
    quant, subj, pred, _ = statement
    dist = set()
    if quant in ("all", "no"):
        dist.add(subj)
    if quant in ("no", "some-not"):
        dist.add(pred)
    return dist


def check_syllogism(premises, conclusion):
    """premises: 2 statements; conclusion: 1 statement. Returns verdict dict."""
    terms = set()
    for stmt in list(premises) + [conclusion]:
        terms.add(stmt[1])
        terms.add(stmt[2])
    problems = []
    if len(terms) != 3:
        problems.append("أربعة حدود (quaternio terminorum): الحدود %d لا 3"
                        % len(terms))
    # Middle term: appears in both premises, not in conclusion.
    middle = (set([premises[0][1], premises[0][2]])
              & set([premises[1][1], premises[1][2]])
              - set([conclusion[1], conclusion[2]]))
    if middle:
        mid = next(iter(middle))
        distributed_once = any(mid in _distributed(p) for p in premises)
        if not distributed_once:
            problems.append("حد أوسط غير موزَّع (undistributed middle): %s" % mid)
    # Exclusive premises: both negative.
    if all(p[0] in ("no", "some-not") for p in premises):
        problems.append("مقدمتان سالبتان (exclusive premises): لا نتيجة منهما")
    # Positive conclusion from a negative premise.
    if any(p[0] in ("no", "some-not") for p in premises) \
            and conclusion[0] in ("all", "some"):
        problems.append("نتيجة موجبة من مقدمة سالبة")
    # Illicit process: term distributed in conclusion, not in premises.
    dist_prem = set().union(*[_distributed(p) for p in premises])
    for term in _distributed(conclusion):
        if term not in dist_prem:
            problems.append("عملية غير مشروعة (illicit process): %s موزَّع في "
                            "النتيجة دون المقدمات" % term)
    # Existential fallacy: universal premises, particular conclusion.
    if all(p[0] in ("all", "no") for p in premises) \
            and conclusion[0] in ("some", "some-not"):
        problems.append("مغالطة وجودية (existential fallacy): «بعض» من «كل»")
    return {"valid": not problems, "problems": problems,
            "terms": sorted(terms)}


# ---------------------------------------------------------------------------
# 4. Debate drills: (argument text, expected fallacy id).
# ---------------------------------------------------------------------------
DRILLS = [
    ("إما أن تكون معنا أو ضدنا، فلا موقف ثالث.", "bifurcation"),
    ("لم يستطع أحد أن يثبت أن الأشباح غير موجودة، إذن هي موجودة.", "ad_ignorantiam"),
    ("الجميع يعرف أن هذا النظام فاشل؛ كل الناس تقول ذلك.", "ad_populum"),
    ("أنت تفعل ذلك أيضًا، فلا حق لك أن تنتقدني.", "tu_quoque"),
    ("لو سمحنا بهذا التغيير الصغير فسيؤدي إلى الفوضى الكاملة قبل أن ندري.", "slippery_slope"),
    ("قال نجم سينمائي مشهور إن هذا الدواء يشفي كل شيء، فلا بد أنه صادق.", "ad_verecundiam"),
    ("هل توقفت عن الكذب على جمهورك؟ أجب بنعم أو لا.", "complex_question"),
    ("هذا المشروع جديد كليًا وأحدث صيحة، إذن لا بد أنه الأفضل.", "novitam"),
    ("فكر في أطفاله المساكين قبل أن تحكم عليه بالإدانة.", "misericordiam"),
    ("أنتم تريدون إلغاء كل شيء وتدمير المجتمع، أليس كذلك؟", "straw_man"),
]


def run_drills():
    """Classify each drill argument; return (correct, total, details)."""
    details = []
    correct = 0
    for text, expected in DRILLS:
        found = classify(text)
        top = found[0]["id"] if found else None
        ok = top == expected
        correct += ok
        details.append({"text": text, "expected": expected,
                        "found": top, "ok": ok})
    return correct, len(DRILLS), details


# ---------------------------------------------------------------------------
# Main demo: prints a report; exits 0 only if every internal check passes.
# ---------------------------------------------------------------------------
def main():
    failures = []

    print("== 1. مصنّف المغالطات ==")
    samples = [
        "إما أن تكون معنا أو ضدنا، فلا موقف ثالث.",
        "If he were guilty he would have fled; he did flee, so he must be guilty.",
        "لم يستطع أحد أن يثبت أن الأشباح غير موجودة، إذن هي موجودة.",
        "هذا المنتج جديد كليًا وأحدث صيحة في السوق.",
        "فكر في أطفاله المساكين قبل أن تحكم عليه.",
        "أنت تفعل ذلك أيضًا، فلا يحق لك أن تنتقدني.",
    ]
    for sample in samples:
        found = classify(sample)
        if found:
            best = found[0]
            print("- %r\n  -> %s (%s) [%s] — %s"
                  % (sample, best["name_ar"], best["name_en"],
                     best["family"], best["reply"]))
        else:
            print("- %r\n  -> لا مغالطة مرجحة" % sample)
            failures.append("no classification for %r" % sample)

    print("\n== 2. فاحص الشرطيات ==")
    conditional_cases = [
        ("A", "B", True),        # modus ponens
        ("not B", "not A", True),  # modus tollens
        ("B", "A", False),       # affirming the consequent
        ("not A", "not B", False),  # denying the antecedent
    ]
    for observed, claimed, want_valid in conditional_cases:
        verdict = check_conditional(observed, claimed)
        status = "OK" if verdict["valid"] == want_valid else "MISMATCH"
        print("- if A then B; observed %s; claimed %s -> %s [%s]"
              % (observed, claimed, verdict["form"], status))
        if status == "MISMATCH":
            failures.append("conditional %s/%s" % (observed, claimed))

    print("\n== 3. فاحص القياس الثلاثي ==")
    # Valid: All men are mortal; Socrates is a man; so Socrates is mortal.
    # (Modelled with singular terms as "all".)
    syllogisms = [
        ([("all", "men", "mortal", True), ("all", "socrates", "men", True)],
         ("all", "socrates", "mortal", True), True, "قياس سليم"),
        ([("all", "horses", "four-legged", True),
          ("all", "dogs", "four-legged", True)],
         ("all", "horses", "dogs", True), False, "حد أوسط غير موزَّع"),
        ([("no", "handymen", "bakers", True), ("no", "bakers", "fishermen", True)],
         ("no", "handymen", "fishermen", True), False, "مقدمتان سالبتان"),
    ]
    for premises, conclusion, want_valid, label in syllogisms:
        verdict = check_syllogism(premises, conclusion)
        status = "OK" if verdict["valid"] == want_valid else "MISMATCH"
        print("- %s -> valid=%s %s [%s]"
              % (label, verdict["valid"], verdict["problems"], status))
        if status == "MISMATCH":
            failures.append("syllogism %s" % label)

    print("\n== 4. تدريبات المناظرة ==")
    correct, total, details = run_drills()
    for item in details:
        mark = "✓" if item["ok"] else "✗ (found %s)" % item["found"]
        print("- %s -> %s %s" % (item["text"], item["expected"], mark))
    print("النتيجة: %d/%d" % (correct, total))
    if correct != total:
        failures.append("drills %d/%d" % (correct, total))

    if failures:
        print("\nFAILURES: %s" % "; ".join(failures))
        return 1
    print("\nALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
