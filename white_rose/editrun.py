"""بوابة عقد جولة التحرير المرحلية (film.editrun).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``editrun`` في القلم الحي: مهارات تحرير تقود
محررًا — استقبال يُسأل مرة واحدة بمسار ووصفة
معلنين، وإعادة سؤال حقل محسوم تحظر وحقل مطلوب
بلا جواب يحظر التطبيق/التصدير؛ قائمة مراحل مرتبة
بنوع وحالة، والمنجزة تحتاج دليلًا (وسم وبصمة)،
ومرحلة لاحقة منجزة فوق مطلوبة معلّقة تحظر،
والمتخطاة تحتاج سببًا، ونسبة الإنجاز محسوبة؛
خطة تُفحص بلا تحرير قبل تطبيقها، والتطبيق بلا
فحص نظيف سابق يحظر، ويلتحم تعديلًا واحدًا قابلًا
للتراجع يشمل تعليقات (غيابها يحظر) وعناوين
وخفض موسيقى (غيابهما يحذّر)، وعدّا المكالمات
المجمّعة والفردية مقاسان؛ تدقيقا مسح لقطات وناقد
مسودة بأحكام ونتائج، والفاشل أو المعلّق يحظر
التصدير والنتيجة الحرجة المفتوحة تحظر؛ بوابات
مستخدم قبل مرحلة مسماة، والتجاوز فوق معلّقة أو
مرفوضة يحظر؛ مجسّات {stage_id, expect_status}
تُتحقق، وحالة أي مرحلة حتمية ومُجزّأة، وتغطية
التعليقات وسرعتها تُقاسان. نموذج
dongnguyenvie/bashcut-agent-kit مدروس منها (MIT،
6 نجوم كما دوّن القلم؛ عقد فقط، المضيف خارجًا) —
لا مضيف ولا كود ولا نص مضمّن، ولا يُدّعى أن محرر
المضيف أو مهاراته أو كتابة ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث editrun وbashcut في white_rose لم يجد شيئًا):
``film.cutlist`` قائمة القص غير المدمّرة نفسها،
و``film.tackdiff`` فرق تعديلات وكيل،
و``film.threegate`` بوابات مخرج؛ لا شيء قبلها
جمّع عقد الجولة المرحلية كاملًا: استقبال يُسأل
مرة وقائمة مدعومة بالأدلة وخطة فحص-ثم-تطبيق
وتدقيقان وبوابات مستخدم في عقد واحد.

- :func:`editrun_compile` تجميع العقد.
- :func:`editrun_at` حالة التجميع عند مرحلة.
- :func:`editrun_export_json_text` تصدير JSON.
- :func:`editrun_export_csv_text` تصدير CSV.
- :func:`editrun_png_bytes` ورقة جولة PNG.
- :func:`editrun_svg_text` أشرطة مراحل SVG.
- :func:`editrun_chapters_text` فصول المراحل.
- :func:`editrun_manifest_text` بيان الجولة.
- البوابة ``editrun_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, intake, stages, duration_s, fps, plan,
  audits, user_gates, probes, captions, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف dongnguyenvie/bashcut-agent-kit
(MIT، عقد فقط) ومحرره ومهاراته وكتابة ملفات
المضيف يبقون خارجًا؛ البوابة تجمّع وتقيّم وتحكم
هنا محليًا.
"""

import hashlib
import json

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

CAPABILITY = "film.editrun"

EDITRUN_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(dongnguyenvie/bashcut-agent-kit, MIT, 6 stars; "
     "editing skills that drive an editor through a "
     "staged run -- house pattern contract-only, host "
     "outside, no code or text copied, and a claimed "
     "non-contract licence blocks)"),
    ("intake", "intake declares route and recipe and "
     "asks each question exactly once; re-asking a "
     "settled field blocks and an unanswered required "
     "field blocks apply/export"),
    ("stages", "the checklist is ordered with kind and "
     "status per stage, done needs evidence label and "
     "hash, a later done over a pending required "
     "stage blocks, skipped needs a reason, completion "
     "is computed; probes {stage_id, expect_status} "
     "verify, editrun_at is deterministic and hashed"),
    ("plan", "the plan is checked without editing "
     "before apply, applying unchecked or dirty "
     "blocks, and apply lands as one undoable edit "
     "with captions (titles/ducking warn if missing); "
     "batched versus individual calls are measured"),
    ("audits", "survey and critic audits carry "
     "pass/fail/pending verdicts; a fail or pending "
     "audit blocks export and an open critical "
     "finding blocks"),
    ("gates", "user gates sit before a named stage "
     "with approved/pending/rejected status; "
     "proceeding past a pending or rejected gate "
     "blocks"),
    ("totals", "totals are measured: stages, checklist "
     "percent, plan cuts, call saving, caption "
     "coverage under half blocks and over 4 words/s "
     "warns; report, sheet, SVG, chapters, manifest "
     "and export JSON/CSV are hashed"),
)
EDITRUN_STATUSES = ("completed", "failed")
EDITRUN_MAX_ITEMS = 65536
EDITRUN_STAGE_KINDS = ("survey", "plan", "draft",
                       "audit", "apply", "caption",
                       "mix", "colour", "export",
                       "other")
EDITRUN_STAGE_STATUSES = ("done", "pending",
                          "skipped", "failed")
EDITRUN_AUDIT_KINDS = ("survey", "critic", "other")
EDITRUN_AUDIT_VERDICTS = ("pass", "fail", "pending")
EDITRUN_GATE_STATUSES = ("approved", "pending",
                         "rejected")


def _editrun_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("editrun %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("editrun %s must be a number"
                         % what)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("editrun %s must be finite"
                         % what)
    return out


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _union(spans):
    total, cur = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                total += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        total += cur[1] - cur[0]
    return total


def _dups(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _editrun_state(req, index):
    """Computed run state at stage ``index``: stage,
    status, evidence, checklist progress up to it,
    audit verdicts and user gates; hashed,
    deterministic."""
    stages = req["stages"]
    row = stages[index]
    done_up_to = sum(
        1 for r in stages[:index + 1]
        if r["status"] == "done")
    caption = None
    if stages and req["duration_s"] > 0:
        t_s = req["duration_s"] * index / len(stages)
        for cap in req["captions"]:
            if cap["start_s"] <= t_s < cap["end_s"]:
                words = cap["words"]
                span = max(cap["end_s"]
                           - cap["start_s"], 1e-9)
                idx = min(int((t_s - cap["start_s"])
                              / span * len(words)),
                          len(words) - 1) if words else -1
                caption = {"word_index": idx,
                           "word": words[idx]
                           if idx >= 0 else ""}
    state = {"index": index, "stage": row["id"],
             "label": row["label"], "kind": row["kind"],
             "status": row["status"],
             "evidence_hash": row["evidence"]["hash"],
             "done_up_to": done_up_to,
             "checklist_pct_up_to": round(
                 100.0 * done_up_to / len(stages), 6)
             if stages else 0.0,
             "plan_applied": req["plan"]["applied"],
             "audits": {r["id"]: r["verdict"]
                        for r in req["audits"]},
             "user_gates": {r["id"]: r["status"]
                            for r in req["user_gates"]},
             "caption": caption}
    state["sha256"] = _digest(state)
    return state


def editrun_compile(title, intake, stages,
                    duration_s=None, fps=30, plan=None,
                    audits=None, user_gates=None,
                    probes=None, captions=None):
    """Compile a staged edit-run contract: ask-once
    intake with a declared route/recipe, an ordered
    evidence-backed stage checklist, a plan checked
    without editing then applied as one undoable edit
    (captions/titles/ducking), survey and critic
    audits, and user workflow gates. Distinct from
    cutlist, tackdiff and threegate (see the gate
    header)."""
    if not str(title or "").strip():
        raise ValueError("editrun title required")
    fps = _editrun_num(fps, "fps")
    for name, value in (("stages", stages),
                        ("audits", audits),
                        ("user_gates", user_gates),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > EDITRUN_MAX_ITEMS):
            raise ValueError("editrun %s must be a list"
                             % name)
    if not isinstance(intake, dict):
        raise ValueError("editrun intake must be a dict")
    fields = intake.get("fields") or []
    if not isinstance(fields, (list, tuple)) \
            or len(fields) > EDITRUN_MAX_ITEMS:
        raise ValueError("editrun intake fields must "
                         "be a list")
    field_rows, reasked, reasked_open = [], [], []
    unanswered_required, bad_fields = [], []
    for item in fields:
        if not isinstance(item, dict):
            raise ValueError(
                "editrun intake field must be a dict")
        name = str(item.get("field")
                   or item.get("name") or "")
        asked = int(_editrun_num(
            item.get("asked_count", 1), "asked_count"))
        answered = bool(item.get("answered")) or bool(
            str(item.get("value") or "").strip())
        settled = bool(item.get("settled", answered))
        required = bool(item.get("required", True))
        if not name or asked < 0:
            bad_fields.append(name or "?")
        if asked > 1 and settled:
            reasked.append(name or "?")
        elif asked > 1:
            reasked_open.append(name or "?")
        if required and not answered:
            unanswered_required.append(name or "?")
        field_rows.append({
            "field": name,
            "label": str(item.get("label") or ""),
            "required": required,
            "asked_count": asked,
            "answered": answered, "settled": settled})
    intake_row = {
        "route": str(intake.get("route") or ""),
        "recipe": str(intake.get("recipe") or ""),
        "fields": field_rows}
    stage_rows, bad_stages, no_evidence = [], [], []
    skipped_no_reason, failed_stages = [], []
    for item in stages or []:
        if not isinstance(item, dict):
            raise ValueError(
                "editrun stage must be a dict")
        sid = str(item.get("id") or "")
        kind = str(item.get("kind") or "") \
            .strip().lower()
        status = str(item.get("status") or "") \
            .strip().lower()
        evidence = item.get("evidence") or {}
        if isinstance(evidence, (list, tuple)):
            evidence = evidence[0] if evidence else {}
        if not isinstance(evidence, dict):
            raise ValueError(
                "editrun evidence must be a dict")
        ev = {"label": str(evidence.get("label") or ""),
              "hash": str(evidence.get("hash") or "")}
        reason = str(item.get("skip_reason")
                     or item.get("reason") or "")
        if not sid or kind not in EDITRUN_STAGE_KINDS \
                or status not in EDITRUN_STAGE_STATUSES:
            bad_stages.append(sid or "?")
        if status == "done" and not (ev["label"]
                                     and ev["hash"]):
            no_evidence.append(sid or "?")
        if status == "skipped" and not reason:
            skipped_no_reason.append(sid or "?")
        if status == "failed":
            failed_stages.append(sid or "?")
        stage_rows.append({
            "id": sid,
            "label": str(item.get("label") or ""),
            "kind": kind, "status": status,
            "required": bool(item.get("required", True)),
            "evidence": ev, "skip_reason": reason})
    order_breaks = []
    for pos, row in enumerate(stage_rows):
        if row["status"] == "done" and any(
                r["required"] and r["status"] == "pending"
                for r in stage_rows[:pos]):
            order_breaks.append(row["id"] or "?")
    done_count = sum(1 for r in stage_rows
                     if r["status"] == "done")
    skipped_count = sum(1 for r in stage_rows
                        if r["status"] == "skipped")
    checklist_pct = round(
        100.0 * done_count / len(stage_rows), 6) \
        if stage_rows else 0.0
    apply_done = any(r["kind"] == "apply"
                     and r["status"] == "done"
                     for r in stage_rows)
    export_done = any(r["kind"] == "export"
                      and r["status"] == "done"
                      for r in stage_rows)
    plan = plan or {}
    if not isinstance(plan, dict):
        raise ValueError("editrun plan must be a dict")
    includes = plan.get("includes") or {}
    if not isinstance(includes, dict):
        raise ValueError(
            "editrun plan includes must be a dict")

    def _flag(key):
        if key in includes:
            return bool(includes[key])
        return bool(plan.get("includes_" + key))

    applied = bool(plan.get("applied")) or apply_done
    plan_row = {
        "id": str(plan.get("id") or ""),
        "cut_count": int(_editrun_num(
            plan.get("cut_count",
                     plan.get("cuts", 0)), "cut_count")),
        "checked_before_apply": bool(
            plan.get("checked_before_apply",
                     plan.get("checked"))),
        "check_errors": int(_editrun_num(
            plan.get("check_errors", 0),
            "check_errors")),
        "applied": applied,
        "applied_as_one_edit": bool(
            plan.get("applied_as_one_edit",
                     plan.get("one_edit"))),
        "undoable": bool(plan.get("undoable")),
        "includes": {"captions": _flag("captions"),
                     "titles": _flag("titles"),
                     "ducking": _flag("ducking")},
        "batched_calls": int(_editrun_num(
            plan.get("batched_calls",
                     plan.get("batched_call_count", 0)),
            "batched_calls")),
        "individual_calls": int(_editrun_num(
            plan.get("individual_calls",
                     plan.get("individual_call_count",
                              0)),
            "individual_calls"))}
    bad_plan = []
    if not plan_row["id"] or plan_row["cut_count"] <= 0 \
            or plan_row["check_errors"] < 0 \
            or plan_row["batched_calls"] < 0 \
            or plan_row["individual_calls"] < 0:
        bad_plan.append(plan_row["id"] or "?")
    unchecked_apply = bool(
        applied and not plan_row["checked_before_apply"])
    dirty_check_apply = bool(
        applied and plan_row["check_errors"] > 0)
    not_one_undoable = bool(applied and not (
        plan_row["applied_as_one_edit"]
        and plan_row["undoable"]))
    missing_captions_flag = not \
        plan_row["includes"]["captions"]
    missing_titles = not plan_row["includes"]["titles"]
    missing_ducking = not plan_row["includes"]["ducking"]
    audit_rows, bad_audits = [], []
    audit_blocking, critical_open = [], []
    for item in audits or []:
        if not isinstance(item, dict):
            raise ValueError(
                "editrun audit must be a dict")
        aid = str(item.get("id") or "")
        kind = str(item.get("kind") or "") \
            .strip().lower()
        verdict = str(item.get("verdict") or "") \
            .strip().lower()
        findings = item.get("findings") or []
        if not isinstance(findings, (list, tuple)):
            raise ValueError(
                "editrun audit findings must be a list")
        finding_rows = []
        for finding in findings:
            if not isinstance(finding, dict):
                raise ValueError(
                    "editrun audit finding must be "
                    "a dict")
            severity = str(finding.get("severity")
                           or "minor").strip().lower()
            resolved = bool(finding.get("resolved"))
            fid = str(finding.get("id") or "")
            if severity == "critical" and not resolved:
                critical_open.append(
                    "%s:%s" % (aid or "?", fid or "?"))
            finding_rows.append({
                "id": fid, "severity": severity,
                "resolved": resolved,
                "label": str(finding.get("label")
                             or "")})
        if not aid or kind not in EDITRUN_AUDIT_KINDS \
                or verdict not in EDITRUN_AUDIT_VERDICTS:
            bad_audits.append(aid or "?")
        if verdict in ("fail", "pending"):
            audit_blocking.append(aid or "?")
        audit_rows.append({
            "id": aid, "kind": kind,
            "label": str(item.get("label") or ""),
            "verdict": verdict,
            "findings": finding_rows})
    audit_kinds = {r["kind"] for r in audit_rows}
    missing_audits = [k for k in ("survey", "critic")
                      if k not in audit_kinds]
    stage_index = {r["id"]: i
                   for i, r in enumerate(stage_rows)
                   if r["id"]}
    gate_rows, bad_gates, gate_breaches = [], [], []
    gate_waiting = []
    for item in user_gates or []:
        if not isinstance(item, dict):
            raise ValueError(
                "editrun user gate must be a dict")
        gid = str(item.get("id") or "")
        before = str(item.get("before_stage") or "")
        status = str(item.get("status") or "") \
            .strip().lower()
        if not gid or status not in EDITRUN_GATE_STATUSES \
                or before not in stage_index:
            bad_gates.append(gid or "?")
        proceeded = before in stage_index and any(
            r["status"] == "done"
            for r in stage_rows[stage_index[before]:])
        if status in ("pending", "rejected") \
                and proceeded:
            gate_breaches.append(gid or "?")
        elif status == "pending":
            gate_waiting.append(gid or "?")
        gate_rows.append({
            "id": gid,
            "label": str(item.get("label") or ""),
            "before_stage": before, "status": status,
            "proceeded": bool(proceeded)})
    duration = 0.0 if duration_s is None else round(
        _editrun_num(duration_s, "duration_s"), 6)
    bad_format = []
    if fps not in (24, 25, 30, 60):
        bad_format.append("fps")
    if duration <= 0:
        bad_format.append("duration_s")
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _editrun_num(scene.get("start_s"),
                             "caption start_s")
        end = _editrun_num(scene.get("end_s"),
                           "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        words = text.split()
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words": words})
        cspans.append((max(start, 0.0),
                       min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(words) / (end - start) > 4:
            fast_captions.append(text[:24])

    out = {"title": str(title), "intake": intake_row,
           "stages": stage_rows, "plan": plan_row,
           "audits": audit_rows, "user_gates": gate_rows,
           "duration_s": duration, "fps": fps,
           "frames": int(round(duration * fps)),
           "probes": [], "captions": caption_rows,
           "stats": {}}
    probe_rows, probe_mismatches = [], []
    probe_unknown = []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError(
                "editrun probe must be a dict")
        stage_id = str(probe.get("stage_id") or "")
        expect = str(probe.get("expect_status")
                     or "").strip().lower()
        row = {"stage_id": stage_id,
               "expect_status": expect,
               "passed": False, "status": None}
        if stage_id not in stage_index:
            probe_unknown.append(stage_id or "?")
        else:
            row["status"] = stage_rows[
                stage_index[stage_id]]["status"]
            row["passed"] = expect == row["status"]
            if not row["passed"]:
                probe_mismatches.append(
                    "%s:%s" % (stage_id, expect))
        probe_rows.append(row)
    out["probes"] = probe_rows
    unanswered_blocking = bool(
        unanswered_required and (applied or export_done))
    audit_blocks_export = bool(
        audit_blocking and export_done)
    out["stats"] = {
        "stages": len(stage_rows),
        "stages_done": done_count,
        "stages_skipped": skipped_count,
        "checklist_pct": checklist_pct,
        "intake_fields": len(field_rows),
        "plan_cuts": plan_row["cut_count"],
        "batched_calls": plan_row["batched_calls"],
        "individual_calls": plan_row["individual_calls"],
        "call_saving": plan_row["individual_calls"]
        - plan_row["batched_calls"],
        "audits": len(audit_rows),
        "user_gates": len(gate_rows),
        "duration_s": duration,
        "bad_format": bad_format,
        "bad_fields": sorted(set(bad_fields)),
        "route_missing": not intake_row["route"],
        "recipe_missing": not intake_row["recipe"],
        "reasked": sorted(set(reasked)),
        "reasked_open": sorted(set(reasked_open)),
        "unanswered_required": sorted(
            set(unanswered_required)),
        "unanswered_blocking": unanswered_blocking,
        "bad_stages": sorted(set(bad_stages)),
        "no_evidence": sorted(set(no_evidence)),
        "order_breaks": sorted(set(order_breaks)),
        "skipped_no_reason": sorted(
            set(skipped_no_reason)),
        "failed_stages": sorted(set(failed_stages)),
        "bad_plan": sorted(set(bad_plan)),
        "unchecked_apply": unchecked_apply,
        "dirty_check_apply": dirty_check_apply,
        "not_one_undoable": not_one_undoable,
        "missing_captions_flag": missing_captions_flag,
        "missing_titles": missing_titles,
        "missing_ducking": missing_ducking,
        "batched_over_individual": bool(
            plan_row["batched_calls"]
            > plan_row["individual_calls"] > 0),
        "bad_audits": sorted(set(bad_audits)),
        "audit_blocking": sorted(set(audit_blocking)),
        "audit_blocks_export": audit_blocks_export,
        "critical_open": sorted(set(critical_open)),
        "missing_audits": missing_audits,
        "bad_gates": sorted(set(bad_gates)),
        "gate_breaches": sorted(set(gate_breaches)),
        "gate_waiting": sorted(set(gate_waiting)),
        "duplicate_stages": _dups(
            [r["id"] for r in stage_rows]),
        "duplicate_fields": _dups(
            [r["field"] for r in field_rows]),
        "unlabelled": [r["id"] for r in stage_rows
                       if not r["label"]]
        + [r["id"] for r in gate_rows if not r["label"]],
        "probe_mismatches": probe_mismatches,
        "probe_unknown": sorted(set(probe_unknown)),
        "timeline_outside": sorted(set(timeline_outside)),
        "caption_coverage": round(
            _union(cspans) / duration, 6)
        if duration > 0 else 0.0,
        "fast_captions": fast_captions,
        "no_stages": not stage_rows,
        "no_fields": not field_rows,
        "apply_done": apply_done,
        "export_done": export_done,
        "ship_ready": bool(
            stage_rows and field_rows and not bad_format
            and not bad_fields
            and intake_row["route"]
            and intake_row["recipe"] and not reasked
            and not unanswered_required
            and not bad_stages and not no_evidence
            and not order_breaks and not failed_stages
            and not bad_plan and not unchecked_apply
            and not dirty_check_apply
            and not not_one_undoable
            and not missing_captions_flag
            and not bad_audits and not audit_blocking
            and not critical_open and not bad_gates
            and not gate_breaches
            and done_count + skipped_count
            == len(stage_rows)
            and not probe_mismatches
            and not probe_unknown
            and not timeline_outside)}
    out["sha256"] = _digest(out)
    return out


def editrun_at(title, intake, stages, stage_index,
               **kwargs):
    """Deterministic run state at a stage index (or
    stage id): status, evidence, checklist progress,
    audits, user gates and caption word, hashed;
    unknown or out-of-range refused."""
    req = editrun_compile(title, intake, stages,
                          **kwargs)
    if isinstance(stage_index, str):
        ids = [r["id"] for r in req["stages"]]
        if stage_index not in ids:
            raise ValueError(
                "editrun stage outside checklist")
        stage_index = ids.index(stage_index)
    index = int(_editrun_num(stage_index, "stage_index"))
    if index < 0 or index >= len(req["stages"]):
        raise ValueError(
            "editrun stage outside checklist")
    return _editrun_state(req, index)


def editrun_export_json_text(title, intake, stages,
                             **kwargs):
    """The compiled edit-run contract as deterministic
    JSON."""
    req = editrun_compile(title, intake, stages,
                          **kwargs)
    return json.dumps(req, sort_keys=True,
                      indent=2) + "\n"


def editrun_export_csv_text(title, intake, stages,
                            **kwargs):
    """One CSV row per checklist stage in run order."""
    req = editrun_compile(title, intake, stages,
                          **kwargs)
    lines = ["index,id,kind,status,required,"
             "evidence_label,evidence_hash"]
    for i, r in enumerate(req["stages"]):
        lines.append("%d,%s,%s,%s,%s,%s,%s" % (
            i, r["id"], r["kind"], r["status"],
            r["required"], r["evidence"]["label"],
            r["evidence"]["hash"]))
    return "\n".join(lines) + "\n"


def editrun_chapters_text(title, intake, stages,
                          **kwargs):
    """Chapter lines at each stage's slice of the
    declared duration."""
    req = editrun_compile(title, intake, stages,
                          **kwargs)
    lines = []
    total = max(len(req["stages"]), 1)
    for i, r in enumerate(req["stages"]):
        start = req["duration_s"] * i / total
        lines.append("%02d:%02d %s %s %s %s"
                     % (int(start) // 60,
                        int(start) % 60, r["id"],
                        r["label"] or r["id"], r["kind"],
                        r["status"]))
    return "\n".join(lines) + "\n"


def editrun_manifest_text(title, intake, stages,
                          **kwargs):
    """Manifest: route, checklist, plan, audits, hash."""
    req = editrun_compile(title, intake, stages,
                          **kwargs)
    st = req["stats"]
    return ("editrun %s\n"
            "route %s recipe %s duration %.1fs "
            "frames %d\n"
            "stages %d done %d checklist %.0f%% "
            "plan %s cuts %d applied %s one-edit %s "
            "undoable %s\n"
            "calls batched %d individual %d saving %d "
            "audits %s gates %s captions %.0f%%\n"
            "ship_ready %s sha256 %s\n"
            % (req["title"], req["intake"]["route"],
               req["intake"]["recipe"],
               req["duration_s"], req["frames"],
               st["stages"], st["stages_done"],
               st["checklist_pct"], req["plan"]["id"],
               st["plan_cuts"], req["plan"]["applied"],
               req["plan"]["applied_as_one_edit"],
               req["plan"]["undoable"],
               st["batched_calls"],
               st["individual_calls"], st["call_saving"],
               ",".join("%s:%s" % (r["kind"],
                                   r["verdict"])
                        for r in req["audits"]),
               ",".join("%s:%s" % (r["id"], r["status"])
                        for r in req["user_gates"]),
               100 * st["caption_coverage"],
               st["ship_ready"], req["sha256"]))


def editrun_png_bytes(title, intake, stages, **kwargs):
    """Edit-run sheet: the evidence-backed checklist
    stage by stage, plan/audit/gate state and the
    mid-checklist state."""
    import io as _io
    from PIL import Image, ImageDraw
    req = editrun_compile(title, intake, stages,
                          **kwargs)
    st = req["stats"]
    rows = max(len(req["stages"]), 1)
    img = Image.new("RGB", (1100, 250 + rows * 30),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "editrun %s: route %s checklist %.0f%% "
              "ship %s"
              % (req["title"], req["intake"]["route"],
                 st["checklist_pct"], st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "stages %d done %d plan cuts %d calls "
              "%d/%d captions %.0f%%"
              % (st["stages"], st["stages_done"],
                 st["plan_cuts"], st["batched_calls"],
                 st["individual_calls"],
                 100 * st["caption_coverage"]),
              fill=(200, 210, 230))
    colours = {"done": (53, 165, 140),
               "pending": (120, 130, 160),
               "skipped": (233, 196, 106),
               "failed": (220, 80, 80)}
    for i, r in enumerate(req["stages"]):
        y = 80 + i * 30
        draw.text((30, y + 5), "%s %s" % (
            r["id"][:10], r["kind"][:10]),
            fill=(200, 210, 230))
        draw.rectangle([230, y, 760, y + 24],
                       fill=colours.get(r["status"],
                                        (90, 90, 105)))
        draw.text((238, y + 5), "%s %s" % (
            r["status"], (r["label"] or r["id"])[:34]),
            fill=(20, 20, 28))
        draw.text((775, y + 5), "ev %s" % (
            r["evidence"]["hash"][:12] or "-"),
            fill=(200, 210, 230))
    y = 96 + rows * 30
    mid = len(req["stages"]) // 2
    state = _editrun_state(req, mid) \
        if req["stages"] else {"stage": None,
                               "status": None,
                               "checklist_pct_up_to": 0}
    draw.text((30, y),
              "stage %s %s checklist-up-to %.0f%% "
              "plan applied %s one-edit %s undoable %s"
              % (state["stage"], state["status"],
                 state["checklist_pct_up_to"],
                 req["plan"]["applied"],
                 req["plan"]["applied_as_one_edit"],
                 req["plan"]["undoable"]),
              fill=(180, 240, 200))
    draw.text((30, y + 24),
              "audits %s gates %s"
              % (",".join("%s:%s" % (r["kind"],
                                     r["verdict"])
                          for r in req["audits"]),
                 ",".join("%s:%s" % (r["id"],
                                     r["status"])
                          for r in req["user_gates"])),
              fill=(180, 240, 200))
    draw.text((30, y + 66), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def editrun_svg_text(title, intake, stages, **kwargs):
    """Checklist stage bars as SVG."""
    req = editrun_compile(title, intake, stages,
                          **kwargs)
    colours = {"done": "#35a58c", "pending": "#7882a0",
               "skipped": "#e9c46a", "failed": "#dc5050"}
    rows = max(len(req["stages"]), 1)
    height = 120 + rows * 34
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="%d">' % height,
           '<rect width="1100" height="%d" '
           'fill="#181820"/>' % height]
    for i, r in enumerate(req["stages"]):
        y = 30 + i * 34
        out.append(
            '<rect id="stage-%s" x="230" y="%d" '
            'width="530" height="26" fill="%s"/>'
            % (r["id"], y,
               colours.get(r["status"], "#5a5a69")))
        out.append('<text x="30" y="%d" fill="#c8d2e6" '
                   'font-size="12">%s %s</text>'
                   % (y + 17, r["id"], r["kind"]))
        out.append('<text x="238" y="%d" fill="#14141c" '
                   'font-size="12">%s %s</text>'
                   % (y + 17, r["status"],
                      r["label"] or r["id"]))
    out.append(
        '<text x="30" y="%d" fill="#b4f0c8" '
        'font-size="13">editrun %s: %d/%d stages done, '
        'checklist %.0f%%, plan cuts %d</text>'
        % (height - 24, req["title"],
           req["stats"]["stages_done"],
           req["stats"]["stages"],
           req["stats"]["checklist_pct"],
           req["stats"]["plan_cuts"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _editrun_kwargs(d):
    return {"duration_s": d.get("duration_s"),
            "fps": d.get("fps", 30),
            "plan": d.get("plan"),
            "audits": d.get("audits"),
            "user_gates": d.get("user_gates"),
            "probes": d.get("probes"),
            "captions": d.get("captions")}


def _editrun_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("editrun-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("editrun-licence", "error",
            "licence %r is not contract-only "
            "(dongnguyenvie/bashcut-agent-kit, MIT, "
            "staged edit-run contract; house pattern "
            "contract-only, host outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = editrun_compile(
            d.get("title"), d.get("intake"),
            d.get("stages"), **_editrun_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("editrun-invalid-input", "error", str(exc),
            "declare a run the compiler can hold",
            "storyboard")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"stages": st["stages"],
                 "stages_done": st["stages_done"],
                 "checklist_pct": st["checklist_pct"],
                 "plan_cuts": st["plan_cuts"],
                 "call_saving": st["call_saving"],
                 "frames": proof["frames"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_stages"] or st["no_fields"]:
            add("editrun-empty", "error",
                "intake fields and checklist stages "
                "must be declared",
                "declare the intake and the stages",
                "storyboard")
        if st["bad_format"]:
            add("editrun-format", "error",
                "declared format %s is not sane"
                % (st["bad_format"],),
                "fps 24|25|30|60, positive duration",
                "storyboard")
        if st["duplicate_stages"] \
                or st["duplicate_fields"]:
            add("editrun-duplicate-id", "error",
                "duplicate stage/field %s %s"
                % (st["duplicate_stages"],
                   st["duplicate_fields"]),
                "one id per row", "stages")
        if st["bad_fields"] or st["route_missing"] \
                or st["recipe_missing"] or st["reasked"] \
                or st["unanswered_blocking"]:
            add("editrun-intake", "error",
                "bad intake field %s, route/recipe "
                "undeclared, settled field re-asked %s, "
                "or required field unanswered at "
                "apply/export %s"
                % (st["bad_fields"], st["reasked"],
                   st["unanswered_required"]),
                "ask once, declare route and recipe, "
                "answer required fields", "intake")
        if st["bad_stages"] or st["no_evidence"] \
                or st["order_breaks"] \
                or st["failed_stages"]:
            add("editrun-stages", "error",
                "bad stage %s, done without evidence "
                "%s, later stage done over a pending "
                "required stage %s, or failed stage %s"
                % (st["bad_stages"], st["no_evidence"],
                   st["order_breaks"],
                   st["failed_stages"]),
                "evidence for every done stage, "
                "checklist in order", "stages")
        if st["bad_plan"] or st["unchecked_apply"] \
                or st["dirty_check_apply"]:
            add("editrun-plan-check", "error",
                "bad plan %s, applied without a prior "
                "plan check, or applied after a check "
                "with errors" % (st["bad_plan"],),
                "check the plan without editing, "
                "clean, before applying", "plan")
        if st["not_one_undoable"] \
                or st["missing_captions_flag"]:
            add("editrun-plan-apply", "error",
                "apply is not one undoable edit, or "
                "the applied edit misses captions",
                "apply once, undoable, with captions",
                "plan")
        if st["bad_audits"] or st["audit_blocks_export"] \
                or st["critical_open"]:
            add("editrun-audits", "error",
                "bad audit %s, fail/pending audit at "
                "export %s, or unresolved critical "
                "finding %s"
                % (st["bad_audits"],
                   st["audit_blocking"],
                   st["critical_open"]),
                "survey and critic pass before export",
                "audits")
        if st["bad_gates"] or st["gate_breaches"]:
            add("editrun-user-gates", "error",
                "bad user gate %s or proceeded past a "
                "pending/rejected gate %s"
                % (st["bad_gates"], st["gate_breaches"]),
                "wait for the user at their gate",
                "gates")
        if st["probe_unknown"]:
            add("editrun-unknown-probe", "error",
                "unknown probe stage %s"
                % (st["probe_unknown"],),
                "probe declared stages", "stages")
        if st["probe_mismatches"]:
            add("editrun-probe-mismatch", "error",
                "probe stage status differs: %s"
                % (st["probe_mismatches"],),
                "fix stage status or the probe; "
                "evaluation is deterministic", "stages")
        if st["timeline_outside"]:
            add("editrun-timeline-outside", "error",
                "caption outside the %.3fs run: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the run",
                "totals")
        if st["caption_coverage"] < 0.5:
            add("editrun-caption-coverage", "error",
                "captions cover only %.0f%% of the run"
                % (100 * st["caption_coverage"],),
                "caption at least half the run",
                "totals")
        if st["unanswered_required"] \
                and not st["unanswered_blocking"]:
            add("editrun-intake-unanswered", "warning",
                "required intake field(s) unanswered: "
                "%s" % (st["unanswered_required"],),
                "answer before apply/export", "intake")
        if st["reasked_open"]:
            add("editrun-intake-reasked", "warning",
                "unsettled field(s) asked again: %s"
                % (st["reasked_open"],),
                "ask each question once", "intake")
        if st["skipped_no_reason"]:
            add("editrun-skipped-no-reason", "warning",
                "skipped stage(s) without a reason: %s"
                % (st["skipped_no_reason"],),
                "name why the stage was skipped",
                "stages")
        if st["missing_titles"] or st["missing_ducking"]:
            add("editrun-plan-includes", "warning",
                "applied edit misses titles or ducking",
                "include titles and ducking in the "
                "one edit", "plan")
        if st["batched_over_individual"]:
            add("editrun-call-batching", "warning",
                "batched calls exceed individual calls",
                "batch the editor calls", "plan")
        if st["missing_audits"]:
            add("editrun-missing-audit", "warning",
                "missing audit kind(s): %s"
                % (st["missing_audits"],),
                "survey the footage and critique the "
                "draft", "audits")
        if st["audit_blocking"] \
                and not st["audit_blocks_export"]:
            add("editrun-audit-pending", "warning",
                "audit fail/pending before export: %s"
                % (st["audit_blocking"],),
                "clear the audits before export",
                "audits")
        if st["gate_waiting"]:
            add("editrun-gate-waiting", "warning",
                "user gate(s) still pending: %s"
                % (st["gate_waiting"],),
                "wait for approval at the gate",
                "gates")
        if st["unlabelled"]:
            add("editrun-unlabelled", "warning",
                "unlabelled stage/gate(s) %s"
                % (st["unlabelled"],),
                "label every stage and gate", "stages")
        if st["fast_captions"]:
            add("editrun-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "totals")
        if complete:
            if rendered != proof:
                add("editrun-rendered-mismatch", "error",
                    "rendered editrun compile differs "
                    "from editrun_compile output",
                    "ship editrun_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in EDITRUN_STATUSES:
        add("editrun-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("editrun-output-failed", "error",
            "editrun marked failed",
            "recompile the run; do not ship",
            "declared")
    return findings, complete, verified, facts


def _editrun_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'editrun', raw, accepted, errors_first=True)


def _editrun_evaluate(d):
    return _gate_evaluate(_editrun_raw_findings,
                          _editrun_apply_accepted, d)


def _editrun_normalise(d):
    return _gate_normalise(
        d, 'editrun',
        ('board', 'licence', 'title', 'intake',
         'stages'),
        _editrun_kwargs)


def editrun_plan(d):
    """Plan the editrun gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "intake", "stages", "duration_s", "fps", "plan",
    "audits", "user_gates", "probes", "captions",
    "rendered": <editrun_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("editrun", _editrun_normalise,
                      _editrun_evaluate, d)


def editrun_check(plan):
    """Validate a :func:`editrun_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("editrun", "an",
                       _editrun_evaluate,
                       editrun_coverage, plan)


def editrun_report(plan):
    """Gate result + per-code counts for one film."""
    return _gate_report(editrun_check, editrun_text,
                        plan)


def editrun_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("editrun", editrun_check, plan)


def editrun_coverage():
    """The seven editrun guarantees, all enforced,
    plus honest pipeline coverage: White Rose compiles
    and evaluates the declared staged edit-run
    contract itself (ask-once intake, evidence-backed
    checklist, check-then-apply plan, audits, user
    gates); the dongnguyenvie/bashcut-agent-kit host editor
    (MIT, contract only), its skills and host file
    write stay outside."""
    return _gate_coverage(
        EDITRUN_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('intake', 'covered',
          'ask once, route and recipe'),
         ('stages', 'covered',
          'evidence-backed checklist, in order'),
         ('plan', 'covered',
          'checked clean, one undoable edit'),
         ('audits', 'covered',
          'survey and critic before export'),
         ('gates', 'covered',
          'user gates hold the run'),
         ('totals', 'covered',
          'measured totals, captions')])


def _handler(payload):
    """حكم film.editrun على حزمة معلنة.

    بحمولة فيها title وintake وstages بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("editrun needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("intake") is None \
                or bundle.get("stages") is None:
            raise ValueError(
                "editrun needs rendered, or "
                "title+intake+stages")
        bundle["rendered"] = editrun_compile(
            bundle["title"], bundle["intake"],
            bundle["stages"], **_editrun_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = editrun_report(editrun_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد جولة التحرير المرحلية: استقبال "
        "يُسأل مرة واحدة بمسار ووصفة، وقائمة مراحل "
        "مرتبة مدعومة بدليل وسم وبصمة ونسبة إنجاز "
        "محسوبة، وخطة تُفحص بلا تحرير ثم تُطبق "
        "تعديلًا واحدًا قابلًا للتراجع بتعليقات "
        "وعناوين وخفض موسيقى وعدّ مكالمات مقاس، "
        "وتدقيقا مسح وناقد بأحكام تحظر التصدير، "
        "وبوابات مستخدم قبل مراحل مسماة لا تُتجاوز "
        "معلّقة أو مرفوضة، ومجسّات حالة مرحلة "
        "تُتحقق ضد المحسوب، وورقة PNG وأشرطة SVG "
        "وفصول وبيان وتصدير JSON وCSV قبل الشحن "
        "(editrun staged run intake checklist "
        "evidence plan check apply undoable audits "
        "user gates ship auditable)",
        "board{name}, licence, title, intake, "
        "stages, duration_s?, fps?, plan?, audits?, "
        "user_gates?, probes?, captions?, rendered? "
        "| title+intake+stages, accepted?"),
}
