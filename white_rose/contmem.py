"""بوابة ذاكرة استمرارية الإنتاج (film.contmem).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``contmem`` في القلم الحي (run153): مراجع
شخصيات بخصائص مؤكدة يجب أن تبقى ثابتة، وقواعد
استمرارية (موضوع، خاصية، قيمة متوقعة، مصدر مرجع أو
تصحيح، وترتيب اللقطة التي تنشط منه) تُطبَّق على
مطالبات اللقطات التالية، ومراقب يفحص خصائص كل لقطة
المرصودة ضد كل قاعدة نشطة ويجمّع درجة مطابقة لكل
لقطة ولكل موضوع، وتصحيح المبدع يصبح قاعدة قابلة
لإعادة الاستخدام محفوظة في ذاكرة الإنتاج — تصحيح
بلا قاعدة مطابقة أو قاعدة تصحيح لا تُطبَّق لاحقًا
يحظران قبل الشحن. نموذج Scripty (مشرف سيناريو
ذكاء اصطناعي، Devpost software/scripty-qx2b4h نُشر
2026-10-17) مدروس منها (رخصة UNVERIFIED، قيادة
سجلية فقط كما دوّن القلم؛ نمط البيت يبقي المضيف
وذكاءه خارجًا) — عقد فقط، لا مضيف ولا كود ولا نص
مضمّن، ولا يُدّعى أن رؤية حاسوبية استُنتجت ولا أن
ملف مضيف كُتب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث contmem/continuity-memory/production memory لم
يجد مكافئًا): ``film.slatelog`` سجل كلاكيت ولقطات
مخططة، و``film.scriptbreak`` تفكيك سيناريو قبل
التصوير، و``direct.continuity_check`` فحص انحراف
قائمة لقطات، وبوابة project-bible في gates_story
مسائل مفتوحة مثبتة على لقطاتها، و``film.undostack``
تراجع تحرير؛ لا شيء قبلها جمّع مراجع مؤكدة وقواعد
تنشط من ترتيب لقطة ومراقبة خصائص مرصودة وحلقة
تصحيح-إلى-قاعدة قابلة للتدقيق في ذاكرة واحدة.

- :func:`contmem_compile` تجميع ذاكرة الاستمرارية.
- :func:`contmem_at` صف لقطة أو ملخص الذاكرة.
- :func:`contmem_rules_json_text` قواعد JSON.
- :func:`contmem_rules_csv_text` قواعد CSV.
- :func:`contmem_png_bytes` ورقة لقطات PNG.
- :func:`contmem_svg_text` كتل لقطات SVG.
- :func:`contmem_chapters_text` فصول اللقطات.
- :func:`contmem_manifest_text` بيان الذاكرة.
- البوابة ``contmem_plan/check/report/text/
  coverage`` تحكم على الحزمة {memory, licence,
  title, references, rules, shots, corrections,
  duration_s, captions, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Scripty وذكاؤه (رخصة UNVERIFIED،
قيادة سجلية فقط، عقد فقط بنمط البيت) واستنتاج
الرؤية وكتابة ملفات المضيف يبقون خارجًا؛ البوابة
تجمّع وتقيس وتحكم هنا محليًا.
"""

import csv
import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text
from .gate_report import \
    gate_apply_accepted as _gate_apply_accepted
from .gate_report import \
    gate_evaluate as _gate_evaluate
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "film.contmem"

CONTMEM_GUARANTEES = (
    ("declared", "production memory named and licence "
     "contract-only (Scripty AI script supervisor, "
     "Devpost software/scripty-qx2b4h published "
     "2026-10-17, licence UNVERIFIED; the house "
     "pattern keeps the host and its AI outside, no "
     "code or text copied, and a claimed "
     "non-contract licence blocks)"),
    ("references", "every character reference declares "
     "an id, label, subject and confirmed attributes "
     "that must stay consistent; a reference "
     "attribute with no rule only warns"),
    ("rules", "continuity rules declare subject, "
     "attribute, expected value, source reference or "
     "correction and the shot order they become "
     "active from; an active rule missing from a "
     "shot prompt blocks, because a rule nobody "
     "applies cannot hold the next shot"),
    ("monitor", "each shot's observed attributes are "
     "checked against every active rule for that "
     "subject; a violation blocks and the per-shot "
     "match score is compiled"),
    ("corrections", "a creator correction becomes a "
     "reusable rule saved to production memory: a "
     "correction with no rule, or a rule that does "
     "not match its subject, attribute and expected "
     "value, is unclosed and blocks"),
    ("memory", "the correction loop is auditable: "
     "unknown shots, rules and subjects, duplicate "
     "ids and shot orders, unused references and "
     "rules never checked are measured, never "
     "guessed"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; "
     "sheet, SVG, chapters, manifest and rules "
     "JSON/CSV are compiled deterministically and "
     "hashed"),
)
CONTMEM_STATUSES = ("completed", "failed")
CONTMEM_MAX_ITEMS = 65536
CONTMEM_SOURCES = ("reference", "correction")


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _text(item, *keys):
    for key in keys:
        if key in item:
            return str(item.get(key) or "").strip()
    return ""


def _id_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value
                if str(v).strip()]
    return [str(value).strip()]


def _attrs(value):
    if not isinstance(value, dict):
        return None
    return {str(k).strip(): str(v).strip()
            for k, v in value.items()
            if str(k).strip() and str(v).strip()}


def _first_by_id(rows):
    out = {}
    for row in rows:
        if row["id"] and row["id"] not in out:
            out[row["id"]] = row
    return out


def _duplicates(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _mix(rows, key):
    out = {}
    for row in rows:
        if row[key]:
            out[row[key]] = out.get(row[key], 0) + 1
    return dict(sorted(out.items()))


def _caption_stats(captions, duration):
    rows, spans, fast, outside = [], [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(item.get("text") or "").strip()
        if start < 0 or end > duration + 1e-9:
            outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6),
                     "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((start, end))
        if wps > 4.0:
            fast.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        start, end = max(0.0, start), min(duration, end)
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]
    return rows, round(covered / duration, 6), \
        fast, sorted(set(outside))


def _order(value, what):
    """(int order, bad?) — missing/non-integer/<1 bad."""
    if value is None:
        return 0, True
    number = _num(value, what)
    if number < 1 or number != int(number):
        return int(number or 0), True
    return int(number), False


def contmem_compile(title, references, rules, shots,
                    corrections, duration_s,
                    captions=None):
    """تجميع عقد ذاكرة استمرارية معلن.

    مراجع بخصائص مؤكدة، قواعد تنشط من ترتيب لقطة،
    مراقب يفحص الخصائص المرصودة لكل لقطة ضد
    القواعد النشطة، وتصحيح يصبح قاعدة قابلة لإعادة
    الاستخدام تُطبَّق على مطالبات اللقطات التالية —
    حتميًا. المشاكل البنيوية تُرفع؛ مخالفات العقد
    تُقاس. انتهاك وتصحيح غير مغلق وقاعدة نشطة غائبة
    من مطالبة لقطة يحظرون؛ مرجع غير مستخدم يحذّر
    فقط."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("contmem title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("references", references),
                        ("rules", rules),
                        ("shots", shots),
                        ("corrections", corrections),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > CONTMEM_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    ref_rows, bad_refs = [], []
    for item in references or []:
        if not isinstance(item, dict):
            raise ValueError("reference must be a dict")
        attrs = _attrs(item.get("attributes"))
        row = {"id": _text(item, "id"),
               "label": _text(item, "label"),
               "subject": _text(item, "subject"),
               "attributes": dict(sorted(
                   (attrs or {}).items())),
               "rule_ids": [], "observed_in": []}
        if not attrs or not row["id"] \
                or not row["subject"]:
            bad_refs.append(row["id"] or "?")
        ref_rows.append(row)
    subjects = {r["subject"] for r in ref_rows
                if r["subject"]}

    rule_rows, bad_rules = [], []
    unknown_subjects = []
    for item in rules or []:
        if not isinstance(item, dict):
            raise ValueError("rule must be a dict")
        from_order, bad_order = _order(
            item.get("from_order", 1), "rule from_order")
        row = {"id": _text(item, "id"),
               "label": _text(item, "label"),
               "subject": _text(item, "subject"),
               "attribute": _text(item, "attribute"),
               "expected": _text(item, "expected"),
               "source": _text(item, "source").lower(),
               "from_order": from_order,
               "checked": 0, "passed": 0,
               "violations": 0, "applied_in": []}
        if bad_order \
                or row["source"] not in CONTMEM_SOURCES \
                or not row["id"] or not row["subject"] \
                or not row["attribute"] \
                or not row["expected"]:
            bad_rules.append(row["id"] or "?")
        if row["subject"] \
                and row["subject"] not in subjects:
            unknown_subjects.append(
                "%s:%s" % (row["id"] or "?",
                           row["subject"]))
        rule_rows.append(row)
    rule_by_id = _first_by_id(rule_rows)
    for ref in ref_rows:
        ref["rule_ids"] = [r["id"] for r in rule_rows
                           if r["subject"]
                           == ref["subject"]]

    shot_rows, bad_shots = [], []
    unknown_rules, violations, missing_prompt = [], [], []
    for item in shots or []:
        if not isinstance(item, dict):
            raise ValueError("shot must be a dict")
        order, bad_order = _order(item.get("order"),
                                  "shot order")
        obs_raw = item.get("observations") or {}
        observations, bad_obs = {}, False
        if not isinstance(obs_raw, dict):
            bad_obs = True
        else:
            for subj, attrs in obs_raw.items():
                cleaned = _attrs(attrs)
                if cleaned is None:
                    bad_obs = True
                    cleaned = {}
                observations[str(subj).strip()] = dict(
                    sorted(cleaned.items()))
        row = {"id": _text(item, "id"),
               "label": _text(item, "label"),
               "order": order,
               "scene": _text(item, "scene", "scene_id"),
               "observations": observations,
               "prompt_rules": _id_list(
                   item.get("prompt_rules"))}
        if bad_order or bad_obs or not row["id"] \
                or not row["scene"]:
            bad_shots.append(row["id"] or "?")
        sid = row["id"]
        for subj in observations:
            if subj not in subjects:
                unknown_subjects.append(
                    "%s:%s" % (sid or "?", subj))
            for ref in ref_rows:
                if ref["subject"] == subj and \
                        sid not in ref["observed_in"]:
                    ref["observed_in"].append(sid)
        for rule_id in row["prompt_rules"]:
            rule = rule_by_id.get(rule_id)
            if rule is None:
                unknown_rules.append(
                    "%s:%s" % (sid or "?", rule_id))
            elif sid not in rule["applied_in"]:
                rule["applied_in"].append(sid)
        checks, shot_violations = [], []
        active = [r for r in rule_rows
                  if order >= r["from_order"] >= 1]
        for rule in active:
            if rule["id"] not in row["prompt_rules"]:
                missing_prompt.append(
                    "%s:%s" % (sid or "?", rule["id"]))
            observed = observations.get(
                rule["subject"], {}).get(
                    rule["attribute"])
            if observed is None:
                continue
            ok = observed == rule["expected"]
            rule["checked"] += 1
            if ok:
                rule["passed"] += 1
            else:
                rule["violations"] += 1
                shot_violations.append(rule["id"])
                violations.append(
                    "%s:%s:%s=%s!=%s"
                    % (sid or "?", rule["id"],
                       rule["attribute"], observed,
                       rule["expected"]))
            checks.append({
                "rule": rule["id"],
                "subject": rule["subject"],
                "attribute": rule["attribute"],
                "expected": rule["expected"],
                "observed": observed, "ok": ok})
        passed = sum(1 for c in checks if c["ok"])
        row.update({
            "active_rules": [r["id"] for r in active],
            "checks": checks, "checked": len(checks),
            "passed": passed,
            "violations": shot_violations,
            "match_score": round(
                passed / len(checks), 6)
            if checks else 1.0})
        shot_rows.append(row)
    shot_by_id = _first_by_id(shot_rows)
    orders = {}
    for row in shot_rows:
        orders.setdefault(row["order"], []).append(
            row["id"])
    duplicate_orders = sorted(
        str(k) for k, ids in orders.items()
        if len(ids) > 1)

    corr_rows, bad_corrs = [], []
    unknown_shots, unclosed = [], []
    for item in corrections or []:
        if not isinstance(item, dict):
            raise ValueError(
                "correction must be a dict")
        row = {"id": _text(item, "id"),
               "label": _text(item, "label"),
               "shot": _text(item, "shot", "shot_id"),
               "subject": _text(item, "subject"),
               "attribute": _text(item, "attribute"),
               "observed": _text(item, "observed"),
               "expected": _text(item, "expected"),
               "rule_id": _text(item, "rule_id") or None}
        if not row["id"] or not row["shot"] \
                or not row["subject"] \
                or not row["attribute"] \
                or not row["expected"]:
            bad_corrs.append(row["id"] or "?")
        if row["shot"] and row["shot"] not in shot_by_id:
            unknown_shots.append(
                "%s:%s" % (row["id"] or "?", row["shot"]))
        if row["subject"] \
                and row["subject"] not in subjects:
            unknown_subjects.append(
                "%s:%s" % (row["id"] or "?",
                           row["subject"]))
        rule = rule_by_id.get(row["rule_id"]) \
            if row["rule_id"] else None
        if row["rule_id"] and rule is None:
            unknown_rules.append(
                "%s:%s" % (row["id"] or "?",
                           row["rule_id"]))
        row["closed"] = bool(rule) and \
            rule["subject"] == row["subject"] and \
            rule["attribute"] == row["attribute"] and \
            rule["expected"] == row["expected"] and \
            rule["source"] == "correction"
        if not row["closed"]:
            unclosed.append(row["id"] or "?")
        corr_rows.append(row)
    rule_not_applied = []
    for rule in rule_rows:
        if rule["source"] != "correction":
            continue
        later = [s for s in shot_rows
                 if s["order"] >= rule["from_order"] >= 1]
        if not any(rule["id"] in s["prompt_rules"]
                   for s in later):
            rule_not_applied.append(rule["id"])

    caption_rows, coverage, fast_captions, \
        timeline_outside = _caption_stats(
            captions, duration)

    labels = {}
    for row in ref_rows + rule_rows + shot_rows \
            + corr_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(
                    row["id"])

    subject_rows = []
    for subject in sorted(subjects):
        s_rules = [r for r in rule_rows
                   if r["subject"] == subject]
        checked = sum(r["checked"] for r in s_rules)
        passed = sum(r["passed"] for r in s_rules)
        subject_rows.append({
            "subject": subject,
            "references": [r["id"] for r in ref_rows
                           if r["subject"] == subject],
            "rules": [r["id"] for r in s_rules],
            "checked": checked, "passed": passed,
            "violations": sum(
                r["violations"] for r in s_rules),
            "match_score": round(
                passed / checked, 6)
            if checked else 1.0})
    ruled_attrs = {(r["subject"], r["attribute"])
                   for r in rule_rows}
    no_rule = sorted(
        "%s:%s" % (ref["subject"], attr)
        for ref in ref_rows for attr in ref["attributes"]
        if (ref["subject"], attr) not in ruled_attrs)
    total_checked = sum(s["checked"] for s in shot_rows)
    total_passed = sum(s["passed"] for s in shot_rows)
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "references": ref_rows,
        "rules": rule_rows,
        "shots": shot_rows,
        "corrections": corr_rows,
        "subjects": subject_rows,
        "captions": caption_rows,
        "stats": {
            "references": len(ref_rows),
            "rules": len(rule_rows),
            "shots": len(shot_rows),
            "corrections": len(corr_rows),
            "subjects": len(subject_rows),
            "source_mix": _mix(rule_rows, "source"),
            "scene_mix": _mix(shot_rows, "scene"),
            "checks": total_checked,
            "passed": total_passed,
            "violations": sorted(set(violations)),
            "violation_count": len(violations),
            "match_score": round(
                total_passed / total_checked, 6)
            if total_checked else 1.0,
            "missing_prompt_rules": sorted(
                set(missing_prompt)),
            "unclosed_corrections": sorted(set(unclosed)),
            "closed_corrections": sum(
                1 for c in corr_rows if c["closed"]),
            "rule_not_applied_later": sorted(
                set(rule_not_applied)),
            "duplicate_orders": duplicate_orders,
            "unknown_shots": sorted(set(unknown_shots)),
            "unknown_rules": sorted(set(unknown_rules)),
            "unknown_subjects": sorted(
                set(unknown_subjects)),
            "unused_references": [
                r["id"] for r in ref_rows
                if not r["rule_ids"]
                and not r["observed_in"]],
            "rules_never_checked": [
                r["id"] for r in rule_rows
                if not r["checked"]],
            "reference_no_rule": no_rule,
            "bad_references": sorted(set(bad_refs)),
            "bad_rules": sorted(set(bad_rules)),
            "bad_shots": sorted(set(bad_shots)),
            "bad_corrections": sorted(set(bad_corrs)),
            "duplicate_references": _duplicates(
                [r["id"] for r in ref_rows]),
            "duplicate_rules": _duplicates(
                [r["id"] for r in rule_rows]),
            "duplicate_shots": _duplicates(
                [r["id"] for r in shot_rows]),
            "duplicate_corrections": _duplicates(
                [r["id"] for r in corr_rows]),
            "timeline_outside": timeline_outside,
            "unlabelled": [r["id"] for r in
                           ref_rows + rule_rows
                           + shot_rows + corr_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": coverage,
            "fast_captions": fast_captions,
            "no_references": not ref_rows,
            "no_rules": not rule_rows,
            "no_shots": not shot_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def contmem_at(title, references, rules, shots,
               corrections, duration_s, shot_id,
               **kwargs):
    """Continuity row for one shot (or the production
    memory summary); unknown shot refused."""
    req = contmem_compile(
        title, references, rules, shots, corrections,
        duration_s, **kwargs)
    wanted = str(shot_id or "").strip()
    if wanted.lower() == "memory":
        st = req["stats"]
        return {"memory": {
            "violations": st["violations"],
            "missing_prompt_rules":
                st["missing_prompt_rules"],
            "unclosed_corrections":
                st["unclosed_corrections"],
            "rule_not_applied_later":
                st["rule_not_applied_later"],
            "duplicate_orders": st["duplicate_orders"],
            "unknown_shots": st["unknown_shots"],
            "unknown_rules": st["unknown_rules"],
            "unknown_subjects": st["unknown_subjects"],
            "match_score": st["match_score"]},
            "shot_count": st["shots"],
            "rule_count": st["rules"]}
    for row in req["shots"]:
        if row["id"] == wanted:
            return {"shot": dict(row),
                    "corrections": [dict(c) for c in
                                    req["corrections"]
                                    if c["shot"]
                                    == wanted]}
    raise ValueError("unknown shot %r" % (shot_id,))


def contmem_rules_json_text(
        title, references, rules, shots, corrections,
        duration_s, **kwargs):
    """Production memory as JSON text, one row per
    rule with its check and application lanes."""
    req = contmem_compile(
        title, references, rules, shots, corrections,
        duration_s, **kwargs)
    st = req["stats"]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "references": st["references"],
               "rules": st["rules"],
               "shots": st["shots"],
               "corrections": st["corrections"],
               "checks": st["checks"],
               "match_score": st["match_score"],
               "violations": st["violations"],
               "unclosed_corrections":
                   st["unclosed_corrections"],
               "sha256": req["sha256"],
               "reference_rows": req["references"],
               "rule_rows": req["rules"],
               "shot_rows": req["shots"],
               "correction_rows": req["corrections"],
               "subject_rows": req["subjects"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def contmem_rules_csv_text(
        title, references, rules, shots, corrections,
        duration_s, **kwargs):
    """One row per continuity rule as CSV, plus a
    totals row."""
    payload = json.loads(contmem_rules_json_text(
        title, references, rules, shots, corrections,
        duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["rule", "subject", "attribute",
                     "expected", "source", "from_order",
                     "checked", "passed", "violations",
                     "applied_in"])
    for row in payload["rule_rows"]:
        writer.writerow(
            [row["id"], row["subject"], row["attribute"],
             row["expected"], row["source"],
             row["from_order"], row["checked"],
             row["passed"], row["violations"],
             ",".join(row["applied_in"])])
    writer.writerow(
        ["total", payload["references"],
         payload["rules"], payload["shots"],
         payload["corrections"], "", payload["checks"],
         "", len(payload["violations"]), ""])
    return buffer.getvalue()


def contmem_chapters_text(
        title, references, rules, shots, corrections,
        duration_s, **kwargs):
    """One chapter line per shot + totals line."""
    req = contmem_compile(
        title, references, rules, shots, corrections,
        duration_s, **kwargs)
    rows = []
    for row in req["shots"]:
        rows.append(
            "shot %s order %d %s checks %d passed %d "
            "match %.2f violations %s prompt %s %s"
            % (row["id"], row["order"], row["scene"],
               row["checked"], row["passed"],
               row["match_score"],
               ",".join(row["violations"]) or "none",
               ",".join(row["prompt_rules"]) or "none",
               row["label"]))
    st = req["stats"]
    rows.append(
        "references %d rules %d shots %d corrections "
        "%d checks %d match %.2f unclosed %s "
        "captions %.0f%%"
        % (st["references"], st["rules"], st["shots"],
           st["corrections"], st["checks"],
           st["match_score"],
           st["unclosed_corrections"] or "none",
           100 * st["caption_coverage"]))
    return "\n".join(rows) + "\n"


def contmem_manifest_text(
        title, references, rules, shots, corrections,
        duration_s, **kwargs):
    """Continuity-memory manifest with the auditable
    correction loop."""
    req = contmem_compile(
        title, references, rules, shots, corrections,
        duration_s, **kwargs)
    st = req["stats"]
    rows = ["# contmem %s %.3fs %d references "
            "%d rules %d shots %d corrections "
            "match %.2f captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["references"], st["rules"],
               st["shots"], st["corrections"],
               st["match_score"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["references"]:
        rows.append(
            "reference %s %s attributes %s rules %s %s"
            % (row["id"], row["subject"],
               row["attributes"],
               ",".join(row["rule_ids"]) or "none",
               row["label"]))
    for row in req["rules"]:
        rows.append(
            "rule %s %s.%s=%s %s from %d checked %d "
            "passed %d applied %s %s"
            % (row["id"], row["subject"],
               row["attribute"], row["expected"],
               row["source"], row["from_order"],
               row["checked"], row["passed"],
               ",".join(row["applied_in"]) or "none",
               row["label"]))
    for row in req["corrections"]:
        rows.append(
            "correction %s shot %s %s.%s %s->%s "
            "rule %s closed %s %s"
            % (row["id"], row["shot"], row["subject"],
               row["attribute"], row["observed"],
               row["expected"], row["rule_id"],
               row["closed"], row["label"]))
    rows.append(
        "memory violations %s missing-prompt %s "
        "unclosed %s not-applied-later %s "
        "duplicate-orders %s"
        % (st["violations"] or "none",
           st["missing_prompt_rules"] or "none",
           st["unclosed_corrections"] or "none",
           st["rule_not_applied_later"] or "none",
           st["duplicate_orders"] or "none"))
    return "\n".join(rows) + "\n"


def contmem_png_bytes(
        title, references, rules, shots, corrections,
        duration_s, **kwargs):
    """Shot columns + rule application lanes."""
    from PIL import Image, ImageDraw
    req = contmem_compile(
        title, references, rules, shots, corrections,
        duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "contmem %s: %d references %d rules "
              "%d shots %d corrections match %.2f"
              % (req["title"], st["references"],
                 st["rules"], st["shots"],
                 st["corrections"], st["match_score"]),
              fill=(240, 240, 245))
    rows = req["shots"][:7]
    col_w = 1000 // max(1, len(rows))
    palette = [(43, 76, 155), (46, 127, 168),
               (53, 165, 140), (127, 176, 105),
               (233, 196, 106), (190, 90, 70),
               (130, 90, 170)]
    peak = max([r["checked"] for r in rows] + [1])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        draw.rectangle([x, 60, x + col_w - 12, 330],
                       outline=(240, 240, 245), width=1)
        bar_h = int(90 * row["passed"] / peak)
        draw.rectangle(
            [x + 8, 260 - bar_h, x + col_w - 20, 260],
            fill=palette[index % len(palette)])
        draw.text((x + 8, 70),
                  "%s #%d" % (row["id"], row["order"]),
                  fill=(240, 240, 245))
        draw.text((x + 8, 90), row["scene"][:16],
                  fill=(200, 200, 215))
        draw.text((x + 8, 110),
                  "checks %d" % row["checked"],
                  fill=(200, 200, 215))
        draw.text((x + 8, 130),
                  "match %.2f" % row["match_score"],
                  fill=(200, 200, 215))
        draw.text((x + 8, 268),
                  "viol %s" % (
                      ",".join(row["violations"])[:14]
                      or "none"),
                  fill=(160, 160, 175))
        draw.text((x + 8, 286), row["label"][:16],
                  fill=(160, 160, 175))
    y = 356
    lane_rows = req["shots"][:8]
    lane_w = 860 // max(1, len(lane_rows))
    for rule in req["rules"][:5]:
        draw.text((50, y), "rule %s" % rule["id"],
                  fill=(240, 240, 245))
        for index, shot in enumerate(lane_rows):
            x = 190 + index * lane_w
            if rule["id"] in shot["prompt_rules"]:
                fill = (233, 196, 106) if \
                    rule["source"] == "correction" \
                    else (53, 165, 140)
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    fill=fill)
            elif rule["id"] in shot["active_rules"]:
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    fill=(190, 90, 70))
            else:
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    outline=(90, 90, 105), width=1)
        y += 22
    notes = [
        "violations %s unclosed %s captions %.0f%%"
        % (st["violations"] or "none",
           st["unclosed_corrections"] or "none",
           100 * st["caption_coverage"]),
        "contmem sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def contmem_svg_text(
        title, references, rules, shots, corrections,
        duration_s, **kwargs):
    """Shot blocks + match scores as SVG."""
    req = contmem_compile(
        title, references, rules, shots, corrections,
        duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    rows = req["shots"][:7]
    col_w = 1000 // max(1, len(rows))
    peak = max([r["checked"] for r in rows] + [1])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        bar_h = int(140 * row["passed"] / peak)
        out.append(
            '<rect id="shot-%s" x="%d" y="%d" '
            'width="%d" height="%d" fill="#2e7fa8"/>'
            % (row["id"], x, 220 - bar_h,
               col_w - 12, bar_h))
        out.append(
            '<text x="%d" y="244" fill="#f0f0f5" '
            'font-size="12">%s #%d %d checks</text>'
            % (x + 4, row["id"], row["order"],
               row["checked"]))
        out.append(
            '<text x="%d" y="262" fill="#a0a0af" '
            'font-size="11">%s match %.2f</text>'
            % (x + 4, row["scene"], row["match_score"]))
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">contmem %s: %d references, '
        '%d rules, %d shots, match %.2f</text>'
        % (req["title"], req["stats"]["references"],
           req["stats"]["rules"],
           req["stats"]["shots"],
           req["stats"]["match_score"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions")}


# (code, severity, stats key, message, hint, guarantee,
#  slice-to-8?)
_FINDING_RULES = (
    ("contmem-unknown-shot", "error", "unknown_shots",
     "correction on unknown shot(s) %s",
     "correct declared shots", "corrections", False),
    ("contmem-unknown-rule", "error", "unknown_rules",
     "unknown rule(s) %s",
     "apply declared rules only", "rules", False),
    ("contmem-unknown-subject", "error",
     "unknown_subjects",
     "unknown subject(s) %s",
     "declare a reference per subject",
     "references", False),
    ("contmem-violation", "error", "violations",
     "continuity violation(s) %s",
     "fix the shot or correct it into a "
     "rule before the next shot", "monitor", True),
    ("contmem-unclosed-correction", "error",
     "unclosed_corrections",
     "correction(s) not saved as a matching "
     "rule %s",
     "save every correction as a reusable "
     "rule in production memory",
     "corrections", False),
)


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    memory = d.get("memory") if isinstance(d, dict) \
        else None
    if not isinstance(memory, dict) \
            or not str(memory.get("name") or "").strip():
        add("contmem-memory-undeclared", "error",
            "production memory name not declared",
            "declare memory {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("contmem-licence", "error",
            "licence %r is not contract-only "
            "(Scripty AI script supervisor, licence "
            "UNVERIFIED, record-only lead; house "
            "pattern keeps the host and its AI "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = contmem_compile(
            d.get("title"), d.get("references"),
            d.get("rules"), d.get("shots"),
            d.get("corrections"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("contmem-invalid-input", "error",
            str(exc),
            "declare references/rules/shots/"
            "corrections the compiler can hold",
            "references")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"references": st["references"],
                 "rules": st["rules"],
                 "shots": st["shots"],
                 "corrections": st["corrections"],
                 "match_score": st["match_score"],
                 "sha256": proof["sha256"]}
        if st["no_references"] or st["no_rules"] \
                or st["no_shots"]:
            add("contmem-empty", "error",
                "no references, rules or shots declared",
                "declare references, rules and shots",
                "references")
        dup = (st["duplicate_references"]
               + st["duplicate_rules"]
               + st["duplicate_shots"]
               + st["duplicate_corrections"])
        if dup:
            add("contmem-duplicate-id", "error",
                "duplicate id(s) %s" % (dup,),
                "one id per reference/rule/shot/"
                "correction", "references")
        if st["bad_references"] or st["bad_rules"] \
                or st["bad_shots"] \
                or st["bad_corrections"]:
            add("contmem-bad-input", "error",
                "bad reference/rule/shot/correction "
                "%s %s %s %s"
                % (st["bad_references"], st["bad_rules"],
                   st["bad_shots"],
                   st["bad_corrections"]),
                "ids, subjects, attributes, expected "
                "values, source reference|correction, "
                "from_order and shot order >= 1",
                "references")
        for code, severity, key, message, hint, \
                guarantee, sliced in _FINDING_RULES:
            value = st[key]
            if value:
                add(code, severity,
                    message % (value[:8] if sliced
                               else value,),
                    hint, guarantee)
        if st["missing_prompt_rules"] \
                or st["rule_not_applied_later"]:
            add("contmem-rule-not-applied", "error",
                "active rule(s) missing from shot "
                "prompts %s, correction rule(s) never "
                "applied later %s"
                % (st["missing_prompt_rules"][:8],
                   st["rule_not_applied_later"]),
                "apply every active rule to the next "
                "shot prompts", "rules")
        if st["duplicate_orders"]:
            add("contmem-duplicate-order", "error",
                "shot order(s) reused %s"
                % (st["duplicate_orders"],),
                "one shot per order", "memory")
        if st["timeline_outside"]:
            add("contmem-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the duration",
                "captioned")
        if st["caption_coverage"] < 0.5:
            add("contmem-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        for code, key, message, hint, guarantee in (
                ("contmem-unlabelled", "unlabelled",
                 "unlabelled id(s) %s",
                 "label every reference/rule/shot/"
                 "correction", "references"),
                ("contmem-unused-reference",
                 "unused_references",
                 "reference(s) with no rule and never "
                 "observed %s",
                 "rule it, observe it or drop it",
                 "references"),
                ("contmem-rule-never-checked",
                 "rules_never_checked",
                 "rule(s) never checked %s",
                 "observe the attribute or drop the "
                 "rule", "monitor"),
                ("contmem-no-rule-for-reference",
                 "reference_no_rule",
                 "reference attribute(s) with no "
                 "rule %s",
                 "confirm every reference attribute "
                 "with a rule", "references"),
                ("contmem-duplicate-label",
                 "duplicate_labels",
                 "label(s) shared: %s",
                 "one label per memory row",
                 "references"),
                ("contmem-fast-caption", "fast_captions",
                 "caption(s) over 4 words/s: %s",
                 "slow captions to reading speed",
                 "captioned")):
            value = st[key]
            if value:
                add(code, "warning", message % (value,),
                    hint, guarantee)
        if complete:
            if rendered != proof:
                add("contmem-rendered-mismatch",
                    "error",
                    "rendered contmem compile differs "
                    "from contmem_compile output",
                    "ship contmem_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CONTMEM_STATUSES:
        add("contmem-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("contmem-output-failed", "error",
            "contmem marked failed",
            "recompile the memory; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "contmem", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "contmem",
        ("memory", "licence", "title", "references",
         "rules", "shots", "corrections",
         "duration_s"),
        _compile_kwargs)


def contmem_plan(d):
    """Plan the contmem gate. ``d`` is
    {"memory": {"name"}, "licence":
    "contract-only", "title", "references",
    "rules", "shots", "corrections",
    "duration_s", "captions",
    "rendered": <contmem_compile output>,
    "status", "accepted": [...]}. Ready needs
    zero errors AND completeness AND
    verification."""
    return _gate_plan("contmem", _normalise,
                      _evaluate, d)


def contmem_check(plan):
    """Validate a :func:`contmem_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("contmem", "a",
                       _evaluate,
                       contmem_coverage, plan)


def contmem_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(contmem_check,
                        contmem_text, plan)


def contmem_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("contmem",
                      contmem_check, plan)


def contmem_coverage():
    """The seven contmem guarantees, all enforced,
    plus honest pipeline coverage: the Pen compiles
    the declared production memory itself (character
    references, continuity rules, per-shot monitor
    checks, correction-to-rule loop, rules JSON/CSV,
    caption coverage); the Scripty host and its AI
    (licence UNVERIFIED, contract only by house
    pattern), vision inference and host file write
    stay outside."""
    return _gate_coverage(
        CONTMEM_GUARANTEES, [
            ("declared", "covered",
             "production memory, contract-only licence"),
            ("references", "covered",
             "subjects, confirmed attributes"),
            ("rules", "covered",
             "source, from-order, prompt application"),
            ("monitor", "covered",
             "per-shot checks, match score"),
            ("corrections", "covered",
             "correction becomes a reusable rule"),
            ("memory", "covered",
             "auditable loop, unknown/duplicate refs"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {memory, licence, title,
    references, rules, shots, corrections,
    duration_s} فيُجمَّع هنا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "contmem needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("references") is None \
                or bundle.get("rules") is None \
                or bundle.get("shots") is None \
                or bundle.get("corrections") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "contmem needs rendered, or "
                "title+references+rules+shots+"
                "corrections+duration_s")
        bundle["rendered"] = contmem_compile(
            bundle["title"], bundle["references"],
            bundle["rules"], bundle["shots"],
            bundle["corrections"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = contmem_report(contmem_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة ذاكرة استمرارية الإنتاج: مراجع شخصيات "
        "بخصائص مؤكدة وقواعد استمرارية تنشط من ترتيب "
        "لقطة وتُطبَّق على مطالبات اللقطات التالية "
        "ومراقب يفحص الخصائص المرصودة لكل لقطة ضد "
        "القواعد النشطة ودرجة مطابقة لكل لقطة وموضوع "
        "وتصحيح مبدع يصبح قاعدة قابلة لإعادة "
        "الاستخدام في ذاكرة الإنتاج، وانتهاك وتصحيح "
        "غير مغلق وقاعدة نشطة غائبة من مطالبة يحظرون، "
        "وورقة لقطات PNG ومخطط SVG وفصول وبيان "
        "وقواعد JSON وCSV قبل الشحن "
        "(contmem continuity memory production "
        "reference confirmed attributes rule "
        "from-order prompt monitor match score "
        "correction reusable auditable)",
        "memory{name}, licence, title, references, "
        "rules, shots, corrections, duration_s, "
        "captions?, rendered? | title+references+"
        "rules+shots+corrections+duration_s, "
        "accepted?"),
}
