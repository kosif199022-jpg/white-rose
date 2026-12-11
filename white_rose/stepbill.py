"""بوابة فاتورة خطوات الإنتاج (film.stepbill).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``stepbill`` في القلم الحي (run154): دفتر
إنتاج معلن بمراحل خط أنابيب (سيناريو، شخصية،
مشهد، إطار، مقطع، مونتاج، تصدير) لكل منها ترتيب
فريد وسقف تكلفة، وخطوات إنتاج تُحاسَب محاولات ×
تكلفة وحدة فلا تكون الإعادات مجانية ولا مخفية،
وهدر إعادات مقاس لكل خطوة ومرحلة، وميزانية
معلنة يُفحص ضدها المجموع المجمَّع والباقي،
ومسودة قابلة للتحرير بمساراتها وخطوات كل مسار
للتسليم — تجاوز الميزانية أو سقف مرحلة أو خطوة
فاشلة في المسودة يحظرون قبل الشحن، والميزانية
الضيقة تحذّر فقط. نموذج ArcReel/ArcReel (مساحة
عمل سيناريو-إلى-فيلم) مدروس منها (AGPL-3.0 حسب
القائمة، copyleft، قيادة سجلية فقط كما دوّن
القلم؛ نمط البيت يبقي المضيف خارجًا) — عقد فقط،
لا مضيف ولا كود ولا نص مضمّن، ولا يُدّعى أن
خلفيات توليد شُغّلت ولا أن ملف مضيف كُتب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث stepbill/production ledger/per-step cost لم
يجد مكافئًا): ``film.contmem`` ذاكرة استمرارية
إنتاج، و``film.slatelog`` سجل كلاكيت ولقطات،
و``film.scriptbreak`` تفكيك سيناريو قبل التصوير،
و``film.shootcal`` تقويم تصوير؛ لا شيء قبلها
جمّع ما كلّفته كل خطوة إنتاج بسقوف مراحل
ومحاولات × تكلفة وحدة وهدر إعادات وباقي
ميزانية ومسارات مسودة قابلة للتحرير في دفتر
واحد قابل للتدقيق.

- :func:`stepbill_compile` تجميع دفتر الإنتاج.
- :func:`stepbill_at` صف مرحلة أو ملخص الدفتر.
- :func:`stepbill_ledger_json_text` دفتر JSON.
- :func:`stepbill_ledger_csv_text` دفتر CSV.
- :func:`stepbill_png_bytes` ورقة مراحل PNG.
- :func:`stepbill_svg_text` كتل مراحل SVG.
- :func:`stepbill_chapters_text` فصول المراحل.
- :func:`stepbill_manifest_text` بيان الدفتر.
- البوابة ``stepbill_plan/check/report/text/
  coverage`` تحكم على الحزمة {ledger, licence,
  title, stages, steps, tracks, duration_s, budget,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف ArcReel (AGPL-3.0 حسب القائمة،
copyleft، عقد فقط بنمط البيت) وخلفيات التوليد
وكتابة ملفات المضيف يبقون خارجًا؛ البوابة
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

CAPABILITY = "film.stepbill"

STEPBILL_GUARANTEES = (
    ("declared", "production ledger named and licence "
     "contract-only (ArcReel/ArcReel script-to-film "
     "workspace, AGPL-3.0 per listing; copyleft, so "
     "the house pattern keeps the host outside, no "
     "code or text copied, and a claimed "
     "non-contract licence blocks)"),
    ("stages", "every pipeline stage declares an id, "
     "label, kind script|character|scene|frame|clip|"
     "edit|export, a unique order and a cost cap; a "
     "stage over its cap blocks"),
    ("steps", "every production step declares its "
     "stage, asset, attempts and unit cost; the bill "
     "for a step is attempts x unit cost, so retries "
     "are never free and never hidden"),
    ("budget", "the compiled total is checked "
     "against the declared budget: over budget "
     "blocks, a budget over ninety percent spent "
     "only warns, and the remainder is compiled"),
    ("retries", "retry waste is measured per step "
     "and per stage; a failed step that was still "
     "charged warns, and a failed step shipped in "
     "the editable draft blocks"),
    ("draft", "the editable draft declares its "
     "tracks and the steps on each track; unknown "
     "steps, unknown stages and a non-editable "
     "track block, so the hand-off stays editable"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; "
     "sheet, SVG, chapters, manifest and ledger "
     "JSON/CSV are compiled deterministically and "
     "hashed"),
)
STEPBILL_STATUSES = ("completed", "failed")
STEPBILL_MAX_ITEMS = 65536
STEPBILL_KINDS = ("script", "character", "scene",
                  "frame", "clip", "edit", "export")
STEPBILL_STEP_STATUSES = ("completed", "failed",
                          "skipped")
STEPBILL_TRACK_KINDS = ("video", "audio", "caption")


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


def stepbill_compile(title, stages, steps, tracks,
                     duration_s, captions=None,
                     budget=None):
    """Compile a declared per-step production bill.

    Searched first: contmem holds production memory
    and slatelog the lined script, but nothing
    compiled what each production step cost: stages
    with caps, steps billed attempts x unit cost,
    retry waste, a budget remainder and the editable
    draft tracks that hand the film over. This gate
    does that deterministically. Structural problems
    raise; contract violations are measured. Over
    budget, a stage over cap and a failed step in
    the draft block; a tight budget only warns."""
    import hashlib as _hashlib
    if not isinstance(title, str) or not title.strip():
        raise ValueError("stepbill title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    budget_value = None
    if budget is not None:
        budget_value = _num(budget, "budget")
        if budget_value <= 0:
            raise ValueError("budget must be positive")
    for name, value in (("stages", stages),
                        ("steps", steps),
                        ("tracks", tracks),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > STEPBILL_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    def _ids(value):
        if value is None:
            return []
        if isinstance(value, str):
            return [value.strip()] if value.strip() else []
        if isinstance(value, (list, tuple)):
            return [str(v).strip() for v in value
                    if str(v).strip()]
        return [str(value).strip()]

    stage_rows, bad_stages = [], []
    for item in stages or []:
        if not isinstance(item, dict):
            raise ValueError("stage must be a dict")
        sid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        kind = str(item.get("kind") or "").strip().lower()
        order_raw = item.get("order")
        order = (_num(order_raw, "stage order")
                 if order_raw is not None else None)
        cap_raw = item.get("cap")
        cap = (_num(cap_raw, "stage cap")
               if cap_raw is not None else None)
        bad = False
        if kind not in STEPBILL_KINDS:
            bad = True
        if order is None or order < 1 or \
                order != int(order):
            bad = True
            order = order or 0
        if cap is None or cap <= 0:
            bad = True
            cap = cap or 0
        if not sid:
            bad = True
        if bad:
            bad_stages.append(sid or "?")
        stage_rows.append({
            "id": sid, "label": label, "kind": kind,
            "order": int(order), "cap": round(cap, 6),
            "steps": [], "cost": 0.0, "attempts": 0,
            "retry_cost": 0.0, "failed": 0})
    stage_by_id = {}
    for row in stage_rows:
        if row["id"] and row["id"] not in stage_by_id:
            stage_by_id[row["id"]] = row
    orders = {}
    for row in stage_rows:
        orders.setdefault(row["order"], []).append(row["id"])
    duplicate_orders = sorted(
        str(k) for k, ids in orders.items() if len(ids) > 1)

    step_rows, bad_steps = [], []
    unknown_stages = []
    for item in steps or []:
        if not isinstance(item, dict):
            raise ValueError("step must be a dict")
        sid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        stage = str(item.get(
            "stage", item.get("stage_id")) or "").strip()
        asset = str(item.get("asset") or "").strip()
        status = str(item.get("status") or "completed"
                     ).strip().lower()
        attempts_raw = item.get("attempts", 1)
        attempts = (_num(attempts_raw,
                                  "step attempts")
                    if attempts_raw is not None else None)
        unit_raw = item.get("unit_cost")
        unit = (_num(unit_raw, "step unit_cost")
                if unit_raw is not None else None)
        bad = False
        if status not in STEPBILL_STEP_STATUSES:
            bad = True
        if attempts is None or attempts < 0 or \
                attempts != int(attempts):
            bad = True
            attempts = attempts or 0
        if unit is None or unit < 0:
            bad = True
            unit = unit or 0
        if status == "completed" and attempts < 1:
            bad = True
        if not sid or not stage or not asset:
            bad = True
        if bad:
            bad_steps.append(sid or "?")
        attempts = int(attempts)
        cost = round(attempts * unit, 6)
        retry = round(max(0, attempts - 1) * unit, 6)
        if stage and stage not in stage_by_id:
            unknown_stages.append(
                "%s:%s" % (sid or "?", stage))
        row = {"id": sid, "label": label, "stage": stage,
               "asset": asset, "status": status,
               "attempts": attempts,
               "unit_cost": round(unit, 6),
               "cost": cost, "retry_cost": retry,
               "tracks": []}
        step_rows.append(row)
        owner = stage_by_id.get(stage)
        if owner is not None:
            owner["steps"].append(sid)
            owner["cost"] = round(owner["cost"] + cost, 6)
            owner["attempts"] += attempts
            owner["retry_cost"] = round(
                owner["retry_cost"] + retry, 6)
            if status == "failed":
                owner["failed"] += 1
    step_by_id = {}
    for row in step_rows:
        if row["id"] and row["id"] not in step_by_id:
            step_by_id[row["id"]] = row
    for row in stage_rows:
        row["cap_use"] = round(
            row["cost"] / row["cap"], 6) if row["cap"] else 0.0
        row["over_cap"] = row["cost"] > row["cap"] + 1e-9

    track_rows, bad_tracks = [], []
    unknown_steps, failed_in_draft = [], []
    not_editable = []
    for item in tracks or []:
        if not isinstance(item, dict):
            raise ValueError("track must be a dict")
        tid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        kind = str(item.get("kind") or "").strip().lower()
        editable = item.get("editable", True)
        clips = _ids(item.get(
            "steps", item.get("clips")))
        bad = False
        if kind not in STEPBILL_TRACK_KINDS:
            bad = True
        if not isinstance(editable, bool):
            bad = True
            editable = bool(editable)
        if not tid or not clips:
            bad = True
        if bad:
            bad_tracks.append(tid or "?")
        if not editable:
            not_editable.append(tid or "?")
        for step_id in clips:
            step = step_by_id.get(step_id)
            if step is None:
                unknown_steps.append(
                    "%s:%s" % (tid or "?", step_id))
            else:
                if tid not in step["tracks"]:
                    step["tracks"].append(tid)
                if step["status"] == "failed":
                    failed_in_draft.append(
                        "%s:%s" % (tid or "?", step_id))
        track_rows.append({
            "id": tid, "label": label, "kind": kind,
            "editable": editable, "steps": clips,
            "cost": round(sum(
                step_by_id[s]["cost"] for s in clips
                if s in step_by_id), 6)})

    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                              "caption start_s")
        end = _num(item.get("end_s"),
                            "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(item.get("text") or "").strip()
        if start < 0 or end > duration + 1e-9:
            timeline_outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        cspans.append((start, end))
        if wps > 4.0:
            fast_captions.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(cspans):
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

    def _dups(values):
        seen = {}
        for value in values:
            if value:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    labels = {}
    for row in stage_rows + step_rows + track_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])

    def _mix(rows, key):
        out = {}
        for row in rows:
            if row[key]:
                out[row[key]] = out.get(row[key], 0) + 1
        return dict(sorted(out.items()))

    total_cost = round(sum(s["cost"] for s in step_rows), 6)
    retry_cost = round(
        sum(s["retry_cost"] for s in step_rows), 6)
    failed_charged = [
        s["id"] for s in step_rows
        if s["status"] == "failed" and s["cost"] > 0]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "budget": (round(budget_value, 6)
                   if budget_value is not None else None),
        "stages": stage_rows,
        "steps": step_rows,
        "tracks": track_rows,
        "captions": caption_rows,
        "stats": {
            "stages": len(stage_rows),
            "steps": len(step_rows),
            "tracks": len(track_rows),
            "kind_mix": _mix(stage_rows, "kind"),
            "status_mix": _mix(step_rows, "status"),
            "track_mix": _mix(track_rows, "kind"),
            "attempts": sum(s["attempts"]
                            for s in step_rows),
            "total_cost": total_cost,
            "retry_cost": retry_cost,
            "retry_share": round(
                retry_cost / total_cost, 6)
            if total_cost else 0.0,
            "budget_remaining": (
                round(budget_value - total_cost, 6)
                if budget_value is not None else None),
            "budget_use": (
                round(total_cost / budget_value, 6)
                if budget_value else None),
            "over_budget": bool(
                budget_value is not None
                and total_cost > budget_value + 1e-9),
            "no_budget": budget_value is None,
            "stages_over_cap": [
                r["id"] for r in stage_rows
                if r["over_cap"]],
            "empty_stages": [
                r["id"] for r in stage_rows
                if not r["steps"]],
            "no_export_stage": not any(
                r["kind"] == "export" for r in stage_rows),
            "failed_steps": [
                s["id"] for s in step_rows
                if s["status"] == "failed"],
            "failed_charged": failed_charged,
            "failed_in_draft": sorted(set(failed_in_draft)),
            "not_editable": sorted(set(not_editable)),
            "high_retries": [
                s["id"] for s in step_rows
                if s["attempts"] > 3],
            "zero_cost_completed": [
                s["id"] for s in step_rows
                if s["status"] == "completed"
                and s["cost"] == 0],
            "duplicate_orders": duplicate_orders,
            "unknown_stages": sorted(set(unknown_stages)),
            "unknown_steps": sorted(set(unknown_steps)),
            "bad_stages": sorted(set(bad_stages)),
            "bad_steps": sorted(set(bad_steps)),
            "bad_tracks": sorted(set(bad_tracks)),
            "duplicate_stages": _dups(
                [r["id"] for r in stage_rows]),
            "duplicate_steps": _dups(
                [r["id"] for r in step_rows]),
            "duplicate_tracks": _dups(
                [r["id"] for r in track_rows]),
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in
                           stage_rows + step_rows
                           + track_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "no_stages": not stage_rows,
            "no_steps": not step_rows,
            "no_tracks": not track_rows}}
    import json as _json
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def stepbill_at(title, stages, steps, tracks,
                duration_s, stage_id, **kwargs):
    """Bill row for one stage (or the ledger summary);
    unknown stage refused."""
    req = stepbill_compile(
        title, stages, steps, tracks, duration_s, **kwargs)
    wanted = str(stage_id or "").strip()
    if wanted.lower() == "ledger":
        st = req["stats"]
        return {"ledger": {
            "total_cost": st["total_cost"],
            "retry_cost": st["retry_cost"],
            "budget_remaining": st["budget_remaining"],
            "budget_use": st["budget_use"],
            "over_budget": st["over_budget"],
            "stages_over_cap": st["stages_over_cap"],
            "failed_in_draft": st["failed_in_draft"],
            "unknown_stages": st["unknown_stages"],
            "unknown_steps": st["unknown_steps"]},
            "stage_count": st["stages"],
            "step_count": st["steps"]}
    for row in req["stages"]:
        if row["id"] == wanted:
            return {"stage": dict(row),
                    "steps": [dict(s) for s in req["steps"]
                              if s["stage"] == wanted]}
    raise ValueError("unknown stage %r" % (stage_id,))


def stepbill_ledger_json_text(
        title, stages, steps, tracks, duration_s,
        **kwargs):
    """Production bill as JSON text, one row per step
    with its stage and draft-track lanes."""
    import json as _json
    req = stepbill_compile(
        title, stages, steps, tracks, duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "budget": req["budget"],
               "stages": req["stats"]["stages"],
               "steps": req["stats"]["steps"],
               "tracks": req["stats"]["tracks"],
               "total_cost": req["stats"]["total_cost"],
               "retry_cost": req["stats"]["retry_cost"],
               "budget_remaining":
                   req["stats"]["budget_remaining"],
               "sha256": req["sha256"],
               "stage_rows": req["stages"],
               "step_rows": req["steps"],
               "track_rows": req["tracks"]}
    return _json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def stepbill_ledger_csv_text(
        title, stages, steps, tracks, duration_s,
        **kwargs):
    """One row per production step as CSV, plus a
    totals row."""
    import csv as _csv
    import io as _io
    import json as _json
    payload = _json.loads(stepbill_ledger_json_text(
        title, stages, steps, tracks, duration_s,
        **kwargs))
    buffer = _io.StringIO()
    writer = _csv.writer(buffer, lineterminator="\n")
    writer.writerow(["step", "stage", "asset", "status",
                     "attempts", "unit_cost", "cost",
                     "retry_cost", "tracks"])
    for row in payload["step_rows"]:
        writer.writerow(
            [row["id"], row["stage"], row["asset"],
             row["status"], row["attempts"],
             row["unit_cost"], row["cost"],
             row["retry_cost"],
             ",".join(row["tracks"])])
    writer.writerow(
        ["total", payload["stages"], payload["steps"],
         payload["tracks"], "", "",
         payload["total_cost"], payload["retry_cost"],
         payload["budget_remaining"]])
    return buffer.getvalue()


def stepbill_chapters_text(
        title, stages, steps, tracks, duration_s,
        **kwargs):
    """One chapter line per stage + totals line."""
    req = stepbill_compile(
        title, stages, steps, tracks, duration_s, **kwargs)
    rows = []
    for row in req["stages"]:
        rows.append(
            "stage %s order %d %s steps %d cost %.2f "
            "cap %.2f use %.0f%% retry %.2f %s"
            % (row["id"], row["order"], row["kind"],
               len(row["steps"]), row["cost"],
               row["cap"], 100 * row["cap_use"],
               row["retry_cost"], row["label"]))
    st = req["stats"]
    rows.append(
        "stages %d steps %d tracks %d total %.2f "
        "retry %.2f remaining %s captions %.0f%%"
        % (st["stages"], st["steps"], st["tracks"],
           st["total_cost"], st["retry_cost"],
           st["budget_remaining"],
           100 * st["caption_coverage"]))
    return "\n".join(rows) + "\n"


def stepbill_manifest_text(
        title, stages, steps, tracks, duration_s,
        **kwargs):
    """Production-bill manifest with the auditable
    per-step ledger."""
    req = stepbill_compile(
        title, stages, steps, tracks, duration_s, **kwargs)
    st = req["stats"]
    rows = ["# stepbill %s %.3fs %d stages "
            "%d steps %d tracks total %.2f "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["stages"], st["steps"], st["tracks"],
               st["total_cost"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["stages"]:
        rows.append(
            "stage %s %s order %d cap %.2f cost %.2f "
            "steps %s %s"
            % (row["id"], row["kind"], row["order"],
               row["cap"], row["cost"],
               ",".join(row["steps"]) or "none",
               row["label"]))
    for row in req["steps"]:
        rows.append(
            "step %s stage %s asset %s %s attempts %d "
            "unit %.2f cost %.2f retry %.2f tracks %s %s"
            % (row["id"], row["stage"], row["asset"],
               row["status"], row["attempts"],
               row["unit_cost"], row["cost"],
               row["retry_cost"],
               ",".join(row["tracks"]) or "none",
               row["label"]))
    for row in req["tracks"]:
        rows.append(
            "track %s %s editable %s steps %s cost %.2f %s"
            % (row["id"], row["kind"], row["editable"],
               ",".join(row["steps"]), row["cost"],
               row["label"]))
    rows.append(
        "ledger over-budget %s over-cap %s "
        "failed-in-draft %s unknown-stages %s "
        "unknown-steps %s"
        % (st["over_budget"],
           st["stages_over_cap"] or "none",
           st["failed_in_draft"] or "none",
           st["unknown_stages"] or "none",
           st["unknown_steps"] or "none"))
    return "\n".join(rows) + "\n"


def stepbill_png_bytes(
        title, stages, steps, tracks, duration_s,
        **kwargs):
    """Stage columns + step cost lanes."""
    import io as _io
    from PIL import Image, ImageDraw
    req = stepbill_compile(
        title, stages, steps, tracks, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "stepbill %s: %d stages %d steps "
              "%d tracks total %.2f retry %.2f"
              % (req["title"], st["stages"],
                 st["steps"], st["tracks"],
                 st["total_cost"], st["retry_cost"]),
              fill=(240, 240, 245))
    rows = req["stages"][:7]
    col_w = 1000 // max(1, len(rows))
    palette = [(43, 76, 155), (46, 127, 168),
               (53, 165, 140), (127, 176, 105),
               (233, 196, 106), (190, 90, 70),
               (130, 90, 170)]
    peak = max([r["cap"] for r in rows] + [1])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        draw.rectangle([x, 60, x + col_w - 12, 330],
                       outline=(240, 240, 245), width=1)
        bar_h = int(90 * row["cost"] / peak)
        draw.rectangle(
            [x + 8, 260 - bar_h, x + col_w - 20, 260],
            fill=palette[index % len(palette)])
        draw.text((x + 8, 70),
                  "%s #%d" % (row["id"], row["order"]),
                  fill=(240, 240, 245))
        draw.text((x + 8, 90), row["kind"][:16],
                  fill=(200, 200, 215))
        draw.text((x + 8, 110),
                  "cost %.0f" % row["cost"],
                  fill=(200, 200, 215))
        draw.text((x + 8, 130),
                  "cap %.0f%%" % (100 * row["cap_use"]),
                  fill=(200, 200, 215))
        draw.text((x + 8, 268),
                  "retry %.0f" % row["retry_cost"],
                  fill=(160, 160, 175))
        draw.text((x + 8, 286), row["label"][:16],
                  fill=(160, 160, 175))
    y = 356
    lane_rows = req["stages"][:8]
    lane_w = 860 // max(1, len(lane_rows))
    for step in req["steps"][:5]:
        draw.text((50, y), "step %s" % step["id"],
                  fill=(240, 240, 245))
        for index, stage in enumerate(lane_rows):
            x = 190 + index * lane_w
            if step["stage"] == stage["id"]:
                fill = (190, 90, 70) if \
                    step["status"] == "failed" \
                    else (53, 165, 140)
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    fill=fill)
            else:
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    outline=(90, 90, 105), width=1)
        y += 22
    notes = [
        "over-budget %s over-cap %s captions %.0f%%"
        % (st["over_budget"],
           st["stages_over_cap"] or "none",
           100 * st["caption_coverage"]),
        "stepbill sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def stepbill_svg_text(
        title, stages, steps, tracks, duration_s,
        **kwargs):
    """Stage blocks + costs as SVG."""
    req = stepbill_compile(
        title, stages, steps, tracks, duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    rows = req["stages"][:7]
    col_w = 1000 // max(1, len(rows))
    peak = max([r["cap"] for r in rows] + [1])
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        bar_h = int(140 * row["cost"] / peak)
        out.append(
            '<rect id="stage-%s" x="%d" y="%d" '
            'width="%d" height="%d" fill="#2e7fa8"/>'
            % (row["id"], x, 220 - bar_h,
               col_w - 12, bar_h))
        out.append(
            '<text x="%d" y="244" fill="#f0f0f5" '
            'font-size="12">%s #%d %.0f cost</text>'
            % (x + 4, row["id"], row["order"],
               row["cost"]))
        out.append(
            '<text x="%d" y="262" fill="#a0a0af" '
            'font-size="11">%s cap %.0f%%</text>'
            % (x + 4, row["kind"],
               100 * row["cap_use"]))
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">stepbill %s: %d stages, '
        '%d steps, %d tracks, total %.2f</text>'
        % (req["title"], req["stats"]["stages"],
           req["stats"]["steps"],
           req["stats"]["tracks"],
           req["stats"]["total_cost"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "budget": d.get("budget")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    ledger = d.get("ledger") if isinstance(d, dict) \
        else None
    if not isinstance(ledger, dict) \
            or not str(ledger.get("name") or "").strip():
        add("stepbill-ledger-undeclared", "error",
            "production ledger name not declared",
            "declare ledger {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("stepbill-licence", "error",
            "licence %r is not contract-only "
            "(ArcReel/ArcReel, AGPL-3.0 per listing, "
            "copyleft record-only lead; house "
            "pattern keeps the host outside, no "
            "code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = stepbill_compile(
            d.get("title"), d.get("stages"),
            d.get("steps"), d.get("tracks"),
            d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("stepbill-invalid-input", "error",
            str(exc),
            "declare stages/steps/tracks the "
            "compiler can hold",
            "stages")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"stages": st["stages"],
                 "steps": st["steps"],
                 "tracks": st["tracks"],
                 "total_cost": st["total_cost"],
                 "budget_remaining":
                     st["budget_remaining"],
                 "sha256": proof["sha256"]}
        if st["no_stages"] or st["no_steps"] \
                or st["no_tracks"]:
            add("stepbill-empty", "error",
                "no stages, steps or tracks declared",
                "declare stages, steps and tracks",
                "stages")
        dup = (st["duplicate_stages"]
               + st["duplicate_steps"]
               + st["duplicate_tracks"])
        if dup:
            add("stepbill-duplicate-id", "error",
                "duplicate id(s) %s" % (dup,),
                "one id per stage/step/track", "stages")
        if st["bad_stages"] or st["bad_steps"] \
                or st["bad_tracks"]:
            add("stepbill-bad-input", "error",
                "bad stage/step/track %s %s %s"
                % (st["bad_stages"], st["bad_steps"],
                   st["bad_tracks"]),
                "ids, kinds, order and cap, attempts "
                "and unit cost, editable tracks",
                "stages")
        if st["unknown_stages"]:
            add("stepbill-unknown-stage", "error",
                "step on unknown stage(s) %s"
                % (st["unknown_stages"],),
                "bill declared stages only", "steps")
        if st["unknown_steps"]:
            add("stepbill-unknown-step", "error",
                "track on unknown step(s) %s"
                % (st["unknown_steps"],),
                "ship declared steps only", "tracks")
        if st["over_budget"] or st["no_budget"]:
            add("stepbill-over-budget", "error",
                "total %.2f against budget %s"
                % (st["total_cost"], proof["budget"]),
                "declare a budget and stay inside it",
                "budget")
        if st["stages_over_cap"]:
            add("stepbill-stage-over-cap", "error",
                "stage(s) over cap %s"
                % (st["stages_over_cap"],),
                "raise the cap openly or cut the "
                "stage's steps", "stages")
        if st["failed_in_draft"] or st["not_editable"]:
            add("stepbill-draft-blocked", "error",
                "failed step(s) in draft %s, "
                "non-editable track(s) %s"
                % (st["failed_in_draft"],
                   st["not_editable"]),
                "ship only completed steps on "
                "editable tracks", "draft")
        if st["duplicate_orders"]:
            add("stepbill-duplicate-order", "error",
                "stage order(s) reused %s"
                % (st["duplicate_orders"],),
                "one stage per order", "stages")
        if st["timeline_outside"]:
            add("stepbill-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the duration",
                "captioned")
        if st["caption_coverage"] < 0.5:
            add("stepbill-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("stepbill-unlabelled", "warning",
                "unlabelled id(s) %s"
                % (st["unlabelled"],),
                "label every stage/step/track", "stages")
        if st["empty_stages"]:
            add("stepbill-empty-stage", "warning",
                "stage(s) with no steps %s"
                % (st["empty_stages"],),
                "run a step in it or drop it", "stages")
        if st["high_retries"] or st["retry_share"] > 0.5:
            add("stepbill-high-retries", "warning",
                "retry-heavy step(s) %s, retry "
                "share %.0f%%"
                % (st["high_retries"],
                   100 * st["retry_share"]),
                "fix the step instead of re-billing "
                "it", "retries")
        if st["failed_charged"]:
            add("stepbill-failed-charged", "warning",
                "failed step(s) still charged %s"
                % (st["failed_charged"],),
                "name the wasted bill openly",
                "retries")
        if st["budget_use"] is not None \
                and 0.9 < st["budget_use"] <= 1.0:
            add("stepbill-budget-tight", "warning",
                "budget %.0f%% spent"
                % (100 * st["budget_use"]),
                "leave headroom for one more retry",
                "budget")
        if st["no_export_stage"] \
                or st["zero_cost_completed"]:
            add("stepbill-ledger-gap", "warning",
                "no export stage %s, zero-cost "
                "completed step(s) %s"
                % (st["no_export_stage"],
                   st["zero_cost_completed"]),
                "declare the export and bill every "
                "completed step", "draft")
        if st["duplicate_labels"]:
            add("stepbill-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per ledger row",
                "stages")
        if st["fast_captions"]:
            add("stepbill-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("stepbill-rendered-mismatch", "error",
                    "rendered stepbill compile differs "
                    "from stepbill_compile output",
                    "ship stepbill_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in STEPBILL_STATUSES:
        add("stepbill-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("stepbill-output-failed", "error",
            "stepbill marked failed",
            "recompile the ledger; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'stepbill', raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'stepbill',
        ('ledger', 'licence', 'title', 'stages',
         'steps', 'tracks', 'duration_s', 'budget'),
        _compile_kwargs)


def stepbill_plan(d):
    """Plan the stepbill gate. ``d`` is
    {"ledger": {"name"}, "licence":
    "contract-only", "title", "stages",
    "steps", "tracks", "duration_s", "budget",
    "captions", "rendered": <stepbill_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("stepbill",
                      _normalise,
                      _evaluate, d)


def stepbill_check(plan):
    """Validate a :func:`stepbill_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("stepbill", "a",
                       _evaluate,
                       stepbill_coverage, plan)


def stepbill_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(stepbill_check,
                        stepbill_text, plan)


def stepbill_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("stepbill",
                      stepbill_check, plan)


def stepbill_coverage():
    """The seven stepbill guarantees, all enforced,
    plus honest pipeline coverage: White Rose compiles
    the declared production bill itself (stage caps,
    per-step attempts x unit cost, retry waste,
    budget remainder, editable draft tracks, ledger
    JSON/CSV, caption coverage); the ArcReel host
    (AGPL-3.0 per listing, contract only by house
    pattern), generation backends and host file
    write stay outside."""
    return _gate_coverage(
        STEPBILL_GUARANTEES,
        [('declared', 'covered',
          'production ledger, contract-only licence'),
         ('stages', 'covered',
          'kinds, orders, caps'),
         ('steps', 'covered',
          'attempts x unit cost per step'),
         ('budget', 'covered',
          'total, remainder, over-budget block'),
         ('retries', 'covered',
          'retry waste, failed-but-charged'),
         ('draft', 'covered',
          'editable tracks, failed step blocks'),
         ('captioned', 'covered',
          'coverage, reading speed, renders')])


def _handler(payload):
    """حزمة كاملة، أو {ledger, licence, title,
    stages, steps, tracks, duration_s, budget}
    فيُجمَّع هنا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "stepbill needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("stages") is None \
                or bundle.get("steps") is None \
                or bundle.get("tracks") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "stepbill needs rendered, or "
                "title+stages+steps+tracks+"
                "duration_s")
        bundle["rendered"] = stepbill_compile(
            bundle["title"], bundle["stages"],
            bundle["steps"], bundle["tracks"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = stepbill_report(stepbill_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة فاتورة خطوات الإنتاج: مراحل خط "
        "أنابيب بسقوف تكلفة وترتيب فريد وخطوات "
        "تُحاسَب محاولات في تكلفة وحدة وهدر "
        "إعادات مقاس وميزانية بباقٍ مجمَّع "
        "ومسودة قابلة للتحرير بمساراتها، وتجاوز "
        "الميزانية أو سقف مرحلة أو خطوة فاشلة "
        "في المسودة يحظرون، وورقة مراحل PNG "
        "ومخطط SVG وفصول وبيان ودفتر JSON وCSV "
        "قبل الشحن (stepbill production ledger "
        "stage cap step attempts unit cost retry "
        "waste budget remainder editable draft "
        "track auditable)",
        "ledger{name}, licence, title, stages, "
        "steps, tracks, duration_s, budget?, "
        "captions?, rendered? | title+stages+"
        "steps+tracks+duration_s, accepted?"),
}
