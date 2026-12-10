"""أدوات تفكير حسابية: مصفوفة الفرضيات المتنافسة (ACH)، تحديث بايز بنسب
الأرجحية، تشريح قبل الفشل، والمسار الحرج بتقدير PERT.

إعادة تنفيذ مستقلة لطرق معروفة (Heuer: Analysis of Competing Hypotheses،
Klein: premortem، PERT/CPM) من غير نصوص كتب أو كود منقول.
الحدود: الدرجات والأوزان من المدخل؛ مفيش تحقق من صحة الأدلة ولا قرار تلقائي.
"""
import math

_CODES = {"CC": 2, "C": 1, "N": 0, "I": -1, "II": -2,
          "++": 2, "+": 1, "0": 0, "-": -1, "--": -2}


def _list(payload, key, maximum, minimum=1):
    value = payload.get(key)
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        raise ValueError(f"{key} must be a list of {minimum}-{maximum} items")
    return value


def _str(value, field, maximum=500):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError(f"{field} must be text up to {maximum} characters")
    return value.strip()


def _num(value, field, low, high):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{field} must be a number from {low} to {high}")
    return float(value)


def _ach_scores(ids, evidence):
    inconsistency = dict.fromkeys(ids, 0.0)
    support = dict.fromkeys(ids, 0.0)
    for item in evidence:
        for hid in ids:
            rating = item["ratings"].get(hid, 0)
            if rating < 0:
                inconsistency[hid] += -rating * item["weight"]
            else:
                support[hid] += rating * item["weight"]
    order = sorted(ids, key=lambda h: (inconsistency[h], -support[h], h))
    return order, inconsistency, support


def hypotheses(payload):
    rows = _list(payload, "hypotheses", 12, 2)
    ids, texts = [], {}
    for n, row in enumerate(rows, 1):
        if isinstance(row, str):
            row = {"id": f"H{n}", "text": row}
        if not isinstance(row, dict):
            raise ValueError("each hypothesis must be text or an object")
        hid = _str(row.get("id"), "hypothesis id", 40)
        if hid in texts:
            raise ValueError("hypothesis ids must be unique")
        ids.append(hid)
        texts[hid] = _str(row.get("text", hid), "hypothesis text")
    evidence = []
    for n, row in enumerate(_list(payload, "evidence", 200), 1):
        if not isinstance(row, dict) or not isinstance(row.get("ratings"), dict):
            raise ValueError("each evidence item needs a ratings object")
        ratings = {}
        for hid, code in row["ratings"].items():
            if hid not in texts or not isinstance(code, str) or code not in _CODES:
                raise ValueError("ratings keys are hypothesis ids; values CC,C,N,I,II (or ++,+,0,-,--)")
            ratings[hid] = _CODES[code]
        evidence.append({"id": _str(row.get("id", f"E{n}"), "evidence id", 40),
                         "weight": _num(row.get("weight", 1), "weight", 0.1, 5), "ratings": ratings})
    if len({e["id"] for e in evidence}) != len(evidence):
        raise ValueError("evidence ids must be unique")
    order, inconsistency, support = _ach_scores(ids, evidence)
    spread = {e["id"]: (max(e["ratings"].get(h, 0) for h in ids)
                        - min(e["ratings"].get(h, 0) for h in ids)) * e["weight"] for e in evidence}
    margin = inconsistency[order[1]] - inconsistency[order[0]]
    # دليل محور: لو شيلته، المتصدر مايبقاش متقدّم لوحده (التعادل = مايبقاش متقدّم).
    linchpins = []
    if margin > 0:
        for item in evidence:
            other, against, _ = _ach_scores(ids, [e for e in evidence if e is not item])
            if other[0] != order[0] or against[other[1]] - against[other[0]] <= 0:
                linchpins.append(item["id"])
    return {"type": "ach_matrix",
            "ranking": [{"id": h, "text": texts[h], "inconsistency": round(inconsistency[h], 3),
                         "support": round(support[h], 3)} for h in order],
            "leader": order[0] if margin > 0 else None,
            "robust": margin > 0 and not linchpins,
            "linchpin_evidence": linchpins,
            "most_diagnostic": sorted((e for e in spread if spread[e] > 0), key=lambda e: (-spread[e], e))[:5],
            "non_diagnostic": [e for e in spread if spread[e] == 0],
            "next": ("دوّر على دليل يفرّق بين " + order[0] + " و" + order[1]) if margin < 1 else
                    "حاول تكذّب الفرضية المتصدرة وراجع أدلة المحور قبل الحكم.",
            "limits": "الترتيب بأقل تعارض مع الأدلة المدخلة؛ مش إثبات."}


def bayes(payload):
    prior = _num(payload.get("prior"), "prior", 1e-9, 1 - 1e-9)
    ratios = _list(payload, "likelihood_ratios", 100)
    # جمع لوغاريتم الأرجحية من غير قص، فترتيب الأدلة مايغيّرش النتيجة.
    log_odds = math.log(prior / (1 - prior))
    trace = []
    for ratio in ratios:
        value = _num(ratio, "likelihood ratio", 1e-9, 1e9)
        log_odds += math.log(value)
        probability = 1 / (1 + math.exp(-min(700.0, max(-700.0, log_odds))))
        trace.append({"likelihood_ratio": value, "probability": round(probability, 6)})
    return {"type": "bayes_update", "prior": prior, "posterior": trace[-1]["probability"], "trace": trace,
            "limits": "بيفترض إن الأدلة مستقلة؛ لو مرتبطة الاحتمال هيطلع أوثق من الحقيقة."}


def premortem(payload):
    threshold = payload.get("threshold", 12)
    if type(threshold) is not int or not 1 <= threshold <= 25:
        raise ValueError("threshold must be an integer 1-25")
    rows = []
    for row in _list(payload, "risks", 100):
        if not isinstance(row, dict):
            raise ValueError("each risk must be an object")
        scores = []
        for key in ("impact", "likelihood"):
            value = row.get(key)
            if type(value) is not int or not 1 <= value <= 5:
                raise ValueError(f"{key} must be an integer 1-5")
            scores.append(value)
        item = {"cause": _str(row.get("cause"), "cause"), "score": scores[0] * scores[1]}
        for key in ("check", "mitigation"):
            item[key] = _str(row[key], key) if row.get(key) else ""
        item["open"] = item["score"] >= threshold and not (item["check"] or item["mitigation"])
        rows.append(item)
    rows.sort(key=lambda r: -r["score"])
    opened = [r["cause"] for r in rows if r["open"]]
    return {"type": "premortem", "risks": rows, "unclosed": opened, "ready": not opened,
            "question": "تخيّل إن التسليم رجع مرفوض: إيه أرجح سبب لسه ملوش خطوة أو فحص؟"}


def critical_path(payload):
    tasks = {}
    for row in _list(payload, "tasks", 300):
        if not isinstance(row, dict):
            raise ValueError("each task must be an object")
        key = _str(row.get("id"), "task id", 60)
        if key in tasks:
            raise ValueError("task ids must be unique")
        if "minutes" in row:
            expected, variance = _num(row["minutes"], "minutes", 0, 1e6), 0.0
        else:
            o, m, p = (_num(row.get(k), k, 0, 1e6) for k in ("optimistic", "likely", "pessimistic"))
            if not o <= m <= p:
                raise ValueError("optimistic <= likely <= pessimistic")
            expected, variance = (o + 4 * m + p) / 6, ((p - o) / 6) ** 2
        after = row.get("after", [])
        if not isinstance(after, list) or any(not isinstance(a, str) for a in after):
            raise ValueError("after must be a list of task ids")
        tasks[key] = {"expected": expected, "variance": variance, "after": list(dict.fromkeys(after))}
    for key, task in tasks.items():
        if any(a not in tasks or a == key for a in task["after"]):
            raise ValueError(f"task {key} depends on an unknown task or itself")
    pending = {k: len(t["after"]) for k, t in tasks.items()}
    children = {k: [c for c, t in tasks.items() if k in t["after"]] for k in tasks}
    order, ready = [], [k for k, n in pending.items() if n == 0]
    while ready:
        key = ready.pop(0)
        order.append(key)
        for child in children[key]:
            pending[child] -= 1
            if pending[child] == 0:
                ready.append(child)
    if len(order) != len(tasks):
        raise ValueError("dependency cycle among: " + ", ".join(sorted(set(tasks) - set(order))))
    start, finish, wave = {}, {}, {}
    for key in order:
        start[key] = max((finish[a] for a in tasks[key]["after"]), default=0.0)
        finish[key] = start[key] + tasks[key]["expected"]
        wave[key] = max((wave[a] + 1 for a in tasks[key]["after"]), default=0)
    total = max(finish.values())
    late = {}
    for key in reversed(order):
        late[key] = min((late[c] - tasks[c]["expected"] for c in children[key]), default=total)
    slack = {k: round(late[k] - finish[k], 6) for k in tasks}
    path, node = [], max((k for k in order if not children[k]), key=lambda k: finish[k])
    while node:
        path.append(node)
        node = next((a for a in tasks[node]["after"] if abs(finish[a] - start[node]) < 1e-6), None)
    path.reverse()
    waves = {}
    for key in order:
        waves.setdefault(wave[key], []).append(key)
    return {"type": "critical_path", "order": order, "critical_path": path,
            "expected_minutes": round(total, 2),
            "std_dev_minutes": round(math.sqrt(sum(tasks[k]["variance"] for k in path)), 2),
            "slack_minutes": slack, "parallel_waves": [waves[i] for i in sorted(waves)],
            "limits": "أزمنة تقديرية من المدخل؛ مش قياس."}


HANDLERS = {"think.hypotheses": hypotheses, "think.bayes": bayes,
            "think.premortem": premortem, "think.critical_path": critical_path}
INFO = {
    "think.hypotheses": ("مصفوفة فرضيات متنافسة ترتّب بأقل تعارض وتكشف أدلة المحور", "hypotheses[], evidence[{id,weight?,ratings{H:CC|C|N|I|II}}]"),
    "think.bayes": ("تحديث احتمال بنسب الأرجحية خطوة خطوة", "prior, likelihood_ratios[]"),
    "think.premortem": ("تشريح قبل الفشل وترتيب المخاطر اللي لسه من غير فحص", "risks[{cause,impact,likelihood,check?,mitigation?}], threshold?"),
    "think.critical_path": ("المسار الحرج والمهام اللي تتعمل بالتوازي وتقدير PERT", "tasks[{id,minutes|optimistic,likely,pessimistic,after[]?}]"),
}
