"""بوابة قصص الخوارزميات المصوّرة (film.algostory).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``algostory`` في القلم الحي: لوحة قصصية
لخوارزمية (مقارنة/تبديل/كتابة/تعليم/ملاحظة على
مصفوفة) تُعاد خطواتها هنا على المصفوفة الحقيقية
نفسها، فلا يدّعي إطار حالة لم تصلها الخوارزمية
أبدًا؛ تُقاس الانقلابات والخلايا المتغيرة وتغطية
السرد وسرعة قراءته إطارًا إطارًا، ويُرسم شريط
الأعمدة من إعادة التشغيل ذاتها.
فكرة مضيف أطلس سير عمل مدروسة منها (رخصة المصدر
MIT كما دوّنها القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط، لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.flowdesc`` تقرأ سير عمل راجعًا كمنطق مرقّم،
و``film.shot_board``/``film.storyboard``-أشباهها
تحكم على لقطات؛ لا شيء قبلها أعاد تشغيل خطوات
خوارزمية على مصفوفتها وسمّى خطواتها العاطلة.

- :func:`algostory_compile` إعادة تشغيل الخطوات.
- :func:`algostory_svg_text` شريط أعمدة الإطارات.
- :func:`algostory_png_bytes` ورقة الشريط PNG.
- البوابة ``algostory_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, title, initial,
  steps, expect_sorted, rendered, status, accepted}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف الأطلس يبقى خارجًا؛ البوابة تحكم
على الخطوات المعلنة هنا وتعيد تشغيلها محليًا.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.algostory"

ALGOSTORY_GUARANTEES = (
    ("declared", "film declared; licence MIT "
     "(host stays outside, no code copied)"),
    ("replayed", "every step replayed on the real "
     "array; frames show only states actually reached"),
    ("honest", "no-op swaps/writes and unchanged "
     "frames named, never hidden"),
    ("finished", "expected-sorted stories must end "
     "sorted; inversions measured first to last"),
    ("narrated", "narration coverage and reading speed "
     "measured per frame"),
    ("rendered", "bar strip compiled deterministically "
     "and hashed; tampered output blocks"),
)
ALGOSTORY_STATUSES = ("completed", "failed")
ALGOSTORY_OPS = ("compare", "swap", "write", "mark",
                 "note")
ALGOSTORY_MAX_CELLS = 64
ALGOSTORY_MAX_STEPS = 512
ALGOSTORY_MAX_CHARS_PER_S = 18.0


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


def _inversions(state):
    return sum(1 for i in range(len(state))
               for j in range(i + 1, len(state))
               if state[i] > state[j])


def algostory_compile(title, initial, steps,
                      expect_sorted=False):
    """Replay an algorithm storyboard on its real
    array. ``initial`` is a list of numbers; ``steps``
    is [{id, op, indices, value, label, narration,
    duration_s}] with op in compare/swap/write/mark/
    note. Returns one frame per step (state after the
    step, highlights, changed cells, inversions,
    timing), measured stats and a deterministic hash.
    Structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("algostory title required")
    if not isinstance(initial, (list, tuple)) \
            or not 1 <= len(initial) \
            <= ALGOSTORY_MAX_CELLS:
        raise ValueError("initial cells 1..%d"
                         % ALGOSTORY_MAX_CELLS)
    state = [_num(v, "initial cell") for v in initial]
    if not isinstance(steps, (list, tuple)) \
            or not 1 <= len(steps) <= ALGOSTORY_MAX_STEPS:
        raise ValueError("steps 1..%d"
                         % ALGOSTORY_MAX_STEPS)
    frames, seen, clock = [], set(), 0.0
    counts = {op: 0 for op in ALGOSTORY_OPS}
    noop, silent, fast, labels = [], [], [], {}
    distinct = set()
    for pos, raw in enumerate(steps):
        if not isinstance(raw, dict):
            raise ValueError(
                "step %d must be a dict" % pos)
        sid = str(raw.get("id") or "").strip()
        if not sid or sid in seen:
            raise ValueError(
                "step id missing/duplicate: %r" % (sid,))
        seen.add(sid)
        op = str(raw.get("op") or "").strip().lower()
        if op not in ALGOSTORY_OPS:
            raise ValueError("step %s op %r unknown"
                             % (sid, op))
        counts[op] += 1
        idx = raw.get("indices") or []
        if not isinstance(idx, (list, tuple)) or any(
                isinstance(i, bool)
                or not isinstance(i, int)
                or not 0 <= i < len(state) for i in idx):
            raise ValueError(
                "step %s indices invalid" % sid)
        idx = list(idx)
        need = {"compare": 2, "swap": 2,
                "write": 1}.get(op)
        if need is not None and len(idx) != need:
            raise ValueError(
                "step %s %s needs %d indices"
                % (sid, op, need))
        if op in ("compare", "swap") \
                and idx[0] == idx[1]:
            raise ValueError(
                "step %s %s indices distinct"
                % (sid, op))
        if op == "mark" and not idx:
            raise ValueError(
                "step %s mark needs indices" % sid)
        before = list(state)
        if op == "swap":
            if state[idx[0]] == state[idx[1]]:
                noop.append(sid)
            state[idx[0]], state[idx[1]] = \
                state[idx[1]], state[idx[0]]
        elif op == "write":
            value = _num(raw.get("value"),
                         "step %s value" % sid)
            if state[idx[0]] == value:
                noop.append(sid)
            state[idx[0]] = value
        duration = _num(raw.get("duration_s", 1.0),
                        "step %s duration_s" % sid)
        if not 0.1 <= duration <= 30.0:
            raise ValueError(
                "step %s duration 0.1..30s" % sid)
        narration = str(raw.get("narration")
                        or "").strip()
        label = str(raw.get("label") or "").strip()
        if label:
            labels.setdefault(label, []).append(sid)
        if not narration:
            silent.append(sid)
        elif len(narration) / duration \
                > ALGOSTORY_MAX_CHARS_PER_S:
            fast.append(sid)
        distinct.add(tuple(state))
        frames.append({
            "id": sid, "op": op, "indices": idx,
            "label": label, "narration": narration,
            "state": list(state),
            "changed": [i for i in range(len(state))
                        if state[i] != before[i]],
            "inversions": _inversions(state),
            "sorted": state == sorted(state),
            "start_s": round(clock, 3),
            "end_s": round(clock + duration, 3),
            "duration_s": duration})
        clock += duration
    out = {
        "title": title,
        "initial": [_num(v, "initial cell")
                    for v in initial],
        "final": list(state),
        "expect_sorted": bool(expect_sorted),
        "frames": frames,
        "stats": {
            "cells": len(state), "steps": len(frames),
            "counts": counts,
            "duration_s": round(clock, 3),
            "initial_inversions": _inversions(
                [_num(v, "c") for v in initial]),
            "final_inversions": _inversions(state),
            "final_sorted": state == sorted(state),
            "noop_steps": noop,
            "silent_steps": silent,
            "fast_narration": fast,
            "duplicate_labels": sorted(
                k for k, v in labels.items()
                if len(v) > 1),
            "narration_coverage": round(
                1.0 - len(silent) / len(frames), 4),
            "distinct_states": len(distinct)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def algostory_svg_text(title, initial, steps,
                       expect_sorted=False):
    """Bar-strip SVG: one mini bar chart per replayed
    frame."""
    req = algostory_compile(title, initial, steps,
                            expect_sorted)
    frames = req["frames"]
    cell_w, cell_h = 150, 150
    cols = min(6, len(frames))
    rows = (len(frames) + cols - 1) // cols
    peak = max([abs(v) for f in frames
                for v in f["state"]] + [1.0])
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d">'
             % (cols * cell_w, rows * cell_h + 40),
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    for n, frame in enumerate(frames):
        ox, oy = (n % cols) * cell_w, \
            (n // cols) * cell_h
        bw = (cell_w - 20) / max(1, len(frame["state"]))
        for i, value in enumerate(frame["state"]):
            h = 90.0 * abs(value) / peak
            fill = "#e8b34b" \
                if i in frame["indices"] else "#5f8fd1"
            parts.append(
                '<rect x="%.1f" y="%.1f" width="%.1f" '
                'height="%.1f" fill="%s"/>'
                % (ox + 10 + i * bw, oy + 110 - h,
                   max(2.0, bw - 3), h, fill))
            parts.append(
                '<text x="%.1f" y="%d" fill="#d8d8e2" '
                'font-size="11">%g</text>'
                % (ox + 10 + i * bw, oy + 126, value))
        parts.append(
            '<text x="%d" y="%d" fill="#b4b4c3" '
            'font-size="11">%s %s inv %d</text>'
            % (ox + 10, oy + 20, frame["id"],
               frame["op"], frame["inversions"]))
    st = req["stats"]
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">algostory %s: %d steps, '
        '%.1fs, inversions %d-&gt;%d, sorted %s</text>'
        % (rows * cell_h + 28, req["title"],
           st["steps"], st["duration_s"],
           st["initial_inversions"],
           st["final_inversions"], st["final_sorted"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def algostory_png_bytes(title, initial, steps,
                        expect_sorted=False):
    """Bar-strip sheet as PNG bytes, from the replay."""
    from PIL import Image, ImageDraw
    req = algostory_compile(title, initial, steps,
                            expect_sorted)
    frames = req["frames"]
    cell_w, cell_h = 220, 190
    cols = min(4, len(frames))
    rows = (len(frames) + cols - 1) // cols
    img = Image.new("RGB", (cols * cell_w,
                            rows * cell_h + 120),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    peak = max([abs(v) for f in frames
                for v in f["state"]] + [1.0])
    for n, frame in enumerate(frames):
        ox, oy = (n % cols) * cell_w, \
            (n // cols) * cell_h
        bw = (cell_w - 30) / max(1, len(frame["state"]))
        for i, value in enumerate(frame["state"]):
            h = 92.0 * abs(value) / peak
            colour = (232, 179, 75) \
                if i in frame["indices"] \
                else (95, 143, 209)
            x0 = ox + 15 + i * bw
            draw.rectangle([x0, oy + 140 - h,
                            x0 + max(3.0, bw - 4),
                            oy + 140], fill=colour)
            draw.text((x0, oy + 146), "%g" % value,
                      fill=(216, 216, 226))
        draw.text((ox + 15, oy + 12),
                  "%s %s inv %d" % (frame["id"],
                                    frame["op"],
                                    frame["inversions"]),
                  fill=(180, 180, 195))
        draw.text((ox + 15, oy + 28),
                  frame["narration"][:30],
                  fill=(140, 140, 160))
    st = req["stats"]
    lines = [
        "algostory %s: %d steps, %.1fs, cells %d"
        % (req["title"], st["steps"],
           st["duration_s"], st["cells"]),
        "inversions %d -> %d  final sorted %s  "
        "distinct states %d"
        % (st["initial_inversions"],
           st["final_inversions"], st["final_sorted"],
           st["distinct_states"]),
        "narration coverage %.2f  noop %s  silent %s"
        % (st["narration_coverage"], st["noop_steps"],
           st["silent_steps"]),
        "algostory sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 14
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(d):
    return {"expect_sorted":
            bool(d.get("expect_sorted"))}


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("algostory-film-undeclared", "error",
            "film name not declared",
            "declare film {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "mit":
        add("algostory-licence", "error",
            "licence %r is not MIT"
            % (d.get("licence"),),
            "declare MIT; the atlas host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = algostory_compile(
            d.get("title"), d.get("initial"),
            d.get("steps"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("algostory-invalid-input", "error", str(exc),
            "declare steps the array can actually take",
            "replayed")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"steps": st["steps"],
                 "duration_s": st["duration_s"],
                 "final_sorted": st["final_sorted"],
                 "sha256": proof["sha256"]}
        if proof["expect_sorted"] \
                and not st["final_sorted"]:
            add("algostory-not-sorted", "error",
                "story expects sorted but ends %s "
                "(%d inversions left)"
                % (proof["final"],
                   st["final_inversions"]),
                "add the steps that finish the sort",
                "finished")
        if st["narration_coverage"] < 0.5:
            add("algostory-unnarrated", "error",
                "narration coverage %.2f below 0.50"
                % st["narration_coverage"],
                "narrate at least half the frames",
                "narrated")
        if st["noop_steps"]:
            add("algostory-noop", "warning",
                "step(s) change nothing: %s"
                % (st["noop_steps"],),
                "drop or fix no-op swaps/writes",
                "honest")
        if st["silent_steps"]:
            add("algostory-silent", "warning",
                "frame(s) without narration: %s"
                % (st["silent_steps"],),
                "give every frame a line", "narrated")
        if st["fast_narration"]:
            add("algostory-fast-narration", "warning",
                "narration faster than %g chars/s: %s"
                % (ALGOSTORY_MAX_CHARS_PER_S,
                   st["fast_narration"]),
                "lengthen the frame or shorten "
                "the line", "narrated")
        if st["duplicate_labels"]:
            add("algostory-duplicate-label", "warning",
                "label(s) reused: %s"
                % (st["duplicate_labels"],),
                "label each frame once", "honest")
        if complete:
            if rendered != proof:
                add("algostory-rendered-mismatch",
                    "error",
                    "rendered algostory differs from "
                    "algostory_compile output",
                    "ship algostory_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ALGOSTORY_STATUSES:
        add("algostory-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("algostory-output-failed", "error",
            "algostory marked failed",
            "replay the steps; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason")
                           or "").strip():
            final.append({
                "code": "algostory-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without "
                           "a reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "algostory-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "algostory bundle must be a dict")
    out = {"film": d.get("film"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "initial": d.get("initial"),
           "steps": d.get("steps")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def algostory_plan(d):
    """Plan the algorithm-storyboard gate. ``d`` is
    {"film": {"name"}, "licence": "MIT", "title",
    "initial", "steps", "expect_sorted",
    "rendered": <algostory_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "algostory", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "algostory_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "algostory_verified": verified,
        "facts": facts})
    return normalised


def algostory_check(plan):
    """Validate a :func:`algostory_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "algostory":
        raise ValueError("not a algostory_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "algostory_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "algostory_verified": verified,
            "facts": facts,
            "coverage": algostory_coverage()}


def algostory_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(algostory_check,
                        algostory_text, plan)


def algostory_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("algostory", algostory_check, plan)


def algostory_coverage():
    """The six storyboard guarantees, all enforced,
    plus honest pipeline coverage: the steps are
    replayed and the strip rendered here; the atlas
    host that inspired the shape stays outside."""
    return {"total": len(ALGOSTORY_GUARANTEES),
            "enforced": len(ALGOSTORY_GUARANTEES),
            "guarantees": [g[0]
                           for g in ALGOSTORY_GUARANTEES],
            "pipeline": [
                {"stage": "declared",
                 "status": "covered",
                 "note": "film, MIT licence"},
                {"stage": "replayed",
                 "status": "covered",
                 "note": "steps run on the real array"},
                {"stage": "honest",
                 "status": "covered",
                 "note": "no-ops named"},
                {"stage": "finished",
                 "status": "covered",
                 "note": "sorted ending enforced"},
                {"stage": "narrated",
                 "status": "covered",
                 "note": "coverage + reading speed"},
                {"stage": "rendered",
                 "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, title, initial,
    steps} فيُعاد تشغيلها هنا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "algostory needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("initial") \
                or not bundle.get("steps"):
            raise ValueError(
                "algostory needs rendered, or "
                "title+initial+steps")
        bundle["rendered"] = algostory_compile(
            bundle["title"], bundle["initial"],
            bundle["steps"], **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = algostory_report(algostory_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة قصص الخوارزميات المصوّرة: خطوات "
        "خوارزمية (مقارنة/تبديل/كتابة/تعليم/ملاحظة) "
        "تُعاد على المصفوفة الحقيقية فلا يدّعي إطار "
        "حالة لم تُبلغ، والانقلابات والخلايا المتغيرة "
        "والخطوات العاطلة والنهاية المرتبة المتوقعة "
        "وتغطية السرد وسرعة قراءته تُقاس، وشريط "
        "أعمدة SVG وPNG يُرسم من إعادة التشغيل قبل "
        "الشحن",
        "film{name}, licence, title, initial, steps, "
        "expect_sorted?, rendered? | "
        "title+initial+steps, accepted?"),
}
