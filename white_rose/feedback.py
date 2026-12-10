"""بوابة دورة ملاحظات المعاينة (film.feedback).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``feedback-resolve`` في القلم الحي: معاينة حية
تتيح للإنسان النقر/التحديد/الكتابة على الصورة،
والوكيل يقرأ الملاحظات ويغلق كل بند. الوردة تجمّع
الدورة بنفسها: كل بند مثبّت على نسخة الصورة التي
رآها الإنسان، وكل إغلاق يحمل دليلًا (صورة متغيرة
لـ``fixed``، وسبب لـ``wontfix``، وهدف حقيقي
لـ``duplicate``)، والبنود المفتوحة must تحجب
الشحن، والبنود القديمة على صورة أقدم تُقاس ولا
تُسقَط صامتة. مضيف المعاينة يبقى خارج الوردة.
فكرة نموذج رسم مدروسة منها (MIT حسب الإدراج كما
دوّنها القلم؛ المضيف نفسه غير مضمّن) — عقد فقط،
لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.brushstudio`` يرسم بمكتبة فرش ويقيس علامات
معاينة على الحبر، و``film.scatter`` يوزّع عناصر؛
هذه وحدها تدير دورة حياة ملاحظات الإنسان: تثبيت
على هاش الصورة، وإغلاق بدليل، وحجب must المفتوح،
وقياس القدم والتكرار القريب قبل الشحن.

- :func:`feedback_compile` تجميع الدورة وإحصاءاتها.
- :func:`feedback_svg_text` علامات SVG فوق اللوحة.
- :func:`feedback_png_bytes` ورقة اتصال بالإحصاءات.
- البوابة ``feedback_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, canvas, items,
  resolutions, current_picture_sha, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف المعاينة يبقى خارجًا؛ البوابة تحكم
على الدورة المجمّعة ورسمها، لا تقدّم واجهة معاينة.
"""

import hashlib
import io
import json
import math
from xml.sax.saxutils import escape as _xml_escape
from .gate_report import gate_report as _gate_report

CAPABILITY = "film.feedback"

FEEDBACK_GUARANTEES = (
    ("declared", "film and licence declared; preview "
     "host stays outside the Pen"),
    ("pinned", "every feedback item is pinned to the "
     "picture sha the human saw; items left on an older "
     "picture are counted stale"),
    ("evidence", "fixed needs a changed after-picture "
     "sha, wontfix needs a reason, duplicate needs a "
     "real other item"),
    ("open-blocks", "an open must-fix item blocks "
     "shipping; open should/nice items warn"),
    ("measured", "totals by status/severity/kind, "
     "resolution rate, oldest open age and near-"
     "duplicate pairs are measured from the items"),
    ("rendered", "items rendered as a real PNG sheet "
     "and SVG, markers coloured by status/severity"),
)
FEEDBACK_STATUSES = ("completed", "failed")
FEEDBACK_MAX_ITEMS = 512

_KINDS = ("click", "box", "note")
_SEVERITIES = ("must", "should", "nice")
_ACTIONS = ("fixed", "wontfix", "duplicate")
_AUTHORS = ("human", "agent")


def _unit_number(value, where):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % where)
    out = float(value)
    if not math.isfinite(out):
        raise ValueError("%s must be finite" % where)
    if not 0.0 <= out <= 1.0:
        raise ValueError("%s %r outside 0..1"
                         % (where, value))
    return out


def _canvas_size(raw):
    if not isinstance(raw, dict):
        raise ValueError("canvas must be a dict")
    width, height = raw.get("width"), raw.get("height")
    for side in (width, height):
        if isinstance(side, bool) \
                or not isinstance(side, int) \
                or not 16 <= side <= 8192:
            raise ValueError(
                "canvas width/height must be ints 16..8192")
    return width, height


def _rect(raw, where):
    if not isinstance(raw, dict):
        raise ValueError("%s must be a dict {x,y,w,h}"
                         % where)
    rect = {}
    for key in ("x", "y", "w", "h"):
        value = raw.get(key)
        if isinstance(value, bool) \
                or not isinstance(value, (int, float)):
            raise ValueError("%s %s must be a number"
                             % (where, key))
        number = float(value)
        if not math.isfinite(number) \
                or not 0.0 <= number <= 1.0:
            raise ValueError(
                "%s %s %r outside 0.0..1.0"
                % (where, key, value))
        rect[key] = number
    if rect["w"] <= 0 or rect["h"] <= 0 \
            or rect["x"] + rect["w"] > 1.000001 \
            or rect["y"] + rect["h"] > 1.000001:
        raise ValueError(
            "%s must sit inside the canvas with w,h > 0"
            % where)
    return rect


def _text_or_none(value):
    return str(value or "") or None


def feedback_compile(canvas, items=None, resolutions=None,
                     current_picture_sha=None):
    """Compile a preview-feedback lifecycle.

    ``items``: [{id, kind click|box|note, x, y
    (click/note), rect {x,y,w,h} (box), text, severity
    must|should|nice, author human|agent, picture_sha,
    seq}]. ``resolutions``: [{id, action
    fixed|wontfix|duplicate, note, by,
    after_picture_sha, duplicate_of}]. Returns enriched
    items + measured stats + sha256. Structural
    problems raise ValueError; semantic problems (open
    must, fixed without change, ...) are counted in
    stats for the gate to judge."""
    width, height = _canvas_size(canvas)
    items = items or []
    resolutions = resolutions or []
    if not isinstance(items, list) \
            or len(items) > FEEDBACK_MAX_ITEMS:
        raise ValueError("feedback items 0..%d"
                         % FEEDBACK_MAX_ITEMS)
    if not isinstance(resolutions, list) \
            or len(resolutions) > FEEDBACK_MAX_ITEMS:
        raise ValueError("feedback resolutions 0..%d"
                         % FEEDBACK_MAX_ITEMS)

    by_id = {}
    clean = []
    for index, raw in enumerate(items):
        if not isinstance(raw, dict):
            raise ValueError(
                "feedback item %d must be a dict" % index)
        fid = str(raw.get("id") or "").strip()
        if not fid:
            raise ValueError(
                "feedback item %d needs an id" % index)
        if fid in by_id:
            raise ValueError("duplicate feedback id %r" % fid)
        kind = raw.get("kind") or "click"
        if kind not in _KINDS:
            raise ValueError("feedback kind %r" % (kind,))
        severity = raw.get("severity") or "should"
        if severity not in _SEVERITIES:
            raise ValueError(
                "feedback severity %r" % (severity,))
        author = raw.get("author") or "human"
        if author not in _AUTHORS:
            raise ValueError("feedback author %r" % (author,))
        text = str(raw.get("text") or "").strip()
        if not text:
            raise ValueError("feedback %s needs text" % fid)
        if kind == "box":
            rect = _rect(raw.get("rect"),
                         "feedback %s rect" % fid)
            cx = rect["x"] + rect["w"] / 2.0
            cy = rect["y"] + rect["h"] / 2.0
        else:
            rect = None
            cx = _unit_number(raw.get("x"),
                              "feedback %s x" % fid)
            cy = _unit_number(raw.get("y"),
                              "feedback %s y" % fid)
        seq = raw.get("seq", index + 1)
        if isinstance(seq, bool) \
                or not isinstance(seq, int) or seq < 0:
            raise ValueError("feedback %s seq" % fid)
        entry = {
            "id": fid, "kind": kind, "rect": rect,
            "x": round(cx, 6), "y": round(cy, 6),
            "x_px": round(cx * width, 2),
            "y_px": round(cy * height, 2),
            "text": text, "severity": severity,
            "author": author,
            "picture_sha": _text_or_none(
                raw.get("picture_sha")),
            "seq": seq, "status": "open",
            "resolution": None}
        by_id[fid] = entry
        clean.append(entry)

    for raw in resolutions:
        if not isinstance(raw, dict):
            raise ValueError("resolution must be a dict")
        fid = str(raw.get("id") or "").strip()
        if fid not in by_id:
            raise ValueError(
                "resolution for unknown feedback %r" % fid)
        entry = by_id[fid]
        if entry["status"] == "resolved":
            raise ValueError(
                "feedback %s resolved twice" % fid)
        action = raw.get("action")
        if action not in _ACTIONS:
            raise ValueError(
                "resolution action %r" % (action,))
        entry["status"] = "resolved"
        entry["resolution"] = {
            "action": action,
            "note": str(raw.get("note") or "").strip(),
            "by": str(raw.get("by") or "agent"),
            "after_picture_sha": _text_or_none(
                raw.get("after_picture_sha")),
            "duplicate_of": _text_or_none(
                raw.get("duplicate_of"))}

    current = _text_or_none(current_picture_sha)
    max_seq = max([e["seq"] for e in clean], default=0)
    for entry in clean:
        entry["stale"] = bool(
            current and entry["picture_sha"]
            and entry["picture_sha"] != current)
        entry["age"] = max_seq - entry["seq"]
        res = entry["resolution"]
        entry["evidence_ok"] = None
        if res:
            if res["action"] == "fixed":
                entry["evidence_ok"] = bool(
                    res["after_picture_sha"]
                    and res["after_picture_sha"]
                    != entry["picture_sha"])
            elif res["action"] == "wontfix":
                entry["evidence_ok"] = bool(res["note"])
            else:
                entry["evidence_ok"] = bool(
                    res["duplicate_of"] in by_id
                    and res["duplicate_of"] != entry["id"])

    pairs = []
    for a in range(len(clean)):
        for b in range(a + 1, len(clean)):
            ea, eb = clean[a], clean[b]
            dist = ((ea["x"] - eb["x"]) ** 2
                    + (ea["y"] - eb["y"]) ** 2) ** 0.5
            words_a = set(ea["text"].lower().split())
            words_b = set(eb["text"].lower().split())
            overlap = len(words_a & words_b) / max(
                1, min(len(words_a), len(words_b)))
            if dist <= 0.03 and overlap >= 0.5:
                pairs.append([ea["id"], eb["id"],
                              round(dist, 4),
                              round(overlap, 3)])

    open_items = [e for e in clean if e["status"] == "open"]

    def count(predicate, pool=clean):
        return sum(1 for e in pool if predicate(e))

    def action_count(action):
        return count(lambda e: e["resolution"]
                     and e["resolution"]["action"] == action)

    stats = {
        "total": len(clean),
        "resolved": len(clean) - len(open_items),
        "open": len(open_items),
        "open_must": count(
            lambda e: e["severity"] == "must", open_items),
        "open_should": count(
            lambda e: e["severity"] == "should", open_items),
        "open_nice": count(
            lambda e: e["severity"] == "nice", open_items),
        "human": count(lambda e: e["author"] == "human"),
        "agent": count(lambda e: e["author"] == "agent"),
        "stale_open": count(lambda e: e["stale"], open_items),
        "unpinned": count(lambda e: not e["picture_sha"]),
        "evidence_missing": count(
            lambda e: e["evidence_ok"] is False),
        "fixed": action_count("fixed"),
        "wontfix": action_count("wontfix"),
        "duplicate": action_count("duplicate"),
        "resolution_rate": round(
            (len(clean) - len(open_items)) / len(clean), 4)
        if clean else 1.0,
        "oldest_open_age": max(
            [e["age"] for e in open_items], default=0),
        "near_duplicate_pairs": pairs,
        "by_kind": {k: count(lambda e, k=k: e["kind"] == k)
                    for k in _KINDS}}
    result = {"width": width, "height": height,
              "current_picture_sha": current,
              "items": clean, "stats": stats}
    result["sha256"] = hashlib.sha256(json.dumps(
        result, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def _marker_colour(entry):
    if entry["status"] == "resolved":
        return "#7fc97f" if entry["evidence_ok"] \
            else "#e5a13d"
    return {"must": "#e5484d", "should": "#f2c14e",
            "nice": "#6ab0e5"}[entry["severity"]]


def feedback_svg_text(canvas, items=None, resolutions=None,
                      current_picture_sha=None):
    """Feedback markers as SVG over the canvas."""
    req = feedback_compile(canvas, items, resolutions,
                           current_picture_sha)
    width, height = req["width"], req["height"]
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'width="%d" height="%d" viewBox="0 0 %d %d">'
        % (width, height, width, height),
        '<rect width="100%" height="100%" fill="#101018"/>',
        '<title>%s</title>' % _xml_escape(
            "feedback %d open / %d total"
            % (req["stats"]["open"], req["stats"]["total"]))]
    for entry in req["items"]:
        colour = _marker_colour(entry)
        if entry["rect"]:
            rect = entry["rect"]
            lines.append(
                '<rect x="%.2f" y="%.2f" width="%.2f" '
                'height="%.2f" fill="none" stroke="%s" '
                'stroke-width="3"/>'
                % (rect["x"] * width, rect["y"] * height,
                   rect["w"] * width, rect["h"] * height,
                   colour))
        lines.append(
            '<circle cx="%.2f" cy="%.2f" r="14" '
            'fill="%s" opacity="0.9"/>'
            % (entry["x_px"], entry["y_px"], colour))
        lines.append(
            '<text x="%.2f" y="%.2f" font-size="16" '
            'fill="#101018" text-anchor="middle">%s</text>'
            % (entry["x_px"], entry["y_px"] + 5,
               _xml_escape(entry["id"][:3])))
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def feedback_png_bytes(canvas, items=None, resolutions=None,
                       current_picture_sha=None):
    """Contact sheet: markers left, lifecycle stats
    right. Deterministic."""
    from PIL import Image, ImageDraw
    req = feedback_compile(canvas, items, resolutions,
                           current_picture_sha)
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    ox, oy, gw, gh = 40, 30, 300, 460
    draw.rectangle([ox, oy, ox + gw, oy + gh],
                   outline=(90, 90, 110))
    # simple dawn scene so markers sit on a picture
    draw.ellipse([ox + 110, oy + 300, ox + 190, oy + 380],
                 fill=(242, 193, 78))
    draw.rectangle([ox, oy + 380, ox + gw, oy + gh],
                   fill=(38, 52, 44))
    for entry in req["items"]:
        colour = _marker_colour(entry)
        rgb = tuple(int(colour[i:i + 2], 16)
                    for i in (1, 3, 5))
        if entry["rect"]:
            rect = entry["rect"]
            draw.rectangle(
                [ox + rect["x"] * gw, oy + rect["y"] * gh,
                 ox + (rect["x"] + rect["w"]) * gw,
                 oy + (rect["y"] + rect["h"]) * gh],
                outline=rgb, width=2)
        x = ox + entry["x"] * gw
        y = oy + entry["y"] * gh
        draw.ellipse([x - 11, y - 11, x + 11, y + 11],
                     fill=rgb)
        draw.text((x - 7, y - 6), entry["id"][:3],
                  fill=(16, 16, 24))
    st = req["stats"]
    rows = [
        "feedback %d total  %d resolved  %d open"
        % (st["total"], st["resolved"], st["open"]),
        "open must/should/nice %d/%d/%d"
        % (st["open_must"], st["open_should"],
           st["open_nice"]),
        "fixed %d  wontfix %d  duplicate %d"
        % (st["fixed"], st["wontfix"], st["duplicate"]),
        "resolution rate %.2f" % st["resolution_rate"],
        "stale open %d  unpinned %d"
        % (st["stale_open"], st["unpinned"]),
        "evidence missing %d" % st["evidence_missing"],
        "human %d  agent %d" % (st["human"], st["agent"]),
        "kinds %s" % (st["by_kind"],),
        "near-duplicate pairs %d"
        % len(st["near_duplicate_pairs"]),
        "oldest open age %d" % st["oldest_open_age"],
    ]
    for i, row in enumerate(rows):
        draw.text((400, 40 + i * 26), row,
                  fill=(200, 200, 215))
    for i, entry in enumerate(req["items"][:8]):
        draw.text((400, 320 + i * 24),
                  "%s [%s/%s] %s"
                  % (entry["id"], entry["status"],
                     entry["severity"], entry["text"][:34]),
                  fill=(180, 180, 195))
    draw.text((40, 505),
              "feedback: %d/%d resolved sha %s"
              % (st["resolved"], st["total"],
                 req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(bundle):
    return {"items": bundle.get("items"),
            "resolutions": bundle.get("resolutions"),
            "current_picture_sha":
                bundle.get("current_picture_sha")}


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") \
        if isinstance(bundle, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("feedback-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(bundle.get("licence") or "") \
        .strip().lower()
    if licence != "mit":
        add("feedback-licence", "error",
            "licence %r is not the declared MIT"
            % (bundle.get("licence"),),
            "declare the model licence; the preview "
            "host stays outside")

    rendered = bundle.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = feedback_compile(bundle.get("canvas"),
                                 **_compile_kwargs(bundle))
    except (ValueError, TypeError) as exc:
        add("feedback-invalid-input", "error", str(exc),
            "declare items/resolutions inside budget",
            "pinned")
        proof = None

    if proof is not None:
        st = proof["stats"]
        facts = {"total": st["total"],
                 "resolved": st["resolved"],
                 "open": st["open"],
                 "open_must": st["open_must"],
                 "stale_open": st["stale_open"],
                 "evidence_missing":
                     st["evidence_missing"],
                 "resolution_rate": st["resolution_rate"],
                 "sha256": proof["sha256"]}
        if st["total"] == 0:
            add("feedback-none", "warning",
                "no feedback items recorded",
                "a preview round with zero notes is "
                "possible but worth confirming", "measured")
        if st["open_must"]:
            add("feedback-open-must", "error",
                "%d open must-fix item(s) block shipping"
                % st["open_must"],
                "fix them or resolve with evidence",
                "open-blocks")
        if st["open_should"] or st["open_nice"]:
            add("feedback-open-items", "warning",
                "%d open should/nice item(s) remain"
                % (st["open_should"] + st["open_nice"]),
                "resolve or consciously carry them",
                "open-blocks")
        if st["evidence_missing"]:
            add("feedback-evidence", "error",
                "%d resolution(s) lack evidence (fixed "
                "without a changed picture, wontfix "
                "without a reason, or duplicate of "
                "nothing)" % st["evidence_missing"],
                "attach after_picture_sha / reason / "
                "duplicate_of", "evidence")
        if st["stale_open"]:
            add("feedback-stale-open", "warning",
                "%d open item(s) were left on an older "
                "picture" % st["stale_open"],
                "re-check them against the current "
                "picture", "pinned")
        if st["unpinned"]:
            add("feedback-unpinned", "warning",
                "%d item(s) carry no picture sha"
                % st["unpinned"],
                "pin every item to the picture seen",
                "pinned")
        if st["near_duplicate_pairs"]:
            add("feedback-near-duplicates", "warning",
                "%d near-duplicate pair(s) %s"
                % (len(st["near_duplicate_pairs"]),
                   st["near_duplicate_pairs"][:3]),
                "resolve one as duplicate of the other",
                "measured")
        if complete:
            if rendered != proof:
                add("feedback-rendered-mismatch", "error",
                    "rendered feedback differs from "
                    "feedback_compile output",
                    "ship feedback_compile(...) verbatim",
                    "pinned")
            else:
                verified = True

    status = bundle.get("status", "completed")
    if status not in FEEDBACK_STATUSES:
        add("feedback-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("feedback-output-failed", "error",
            "feedback marked failed",
            "re-run the preview round; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "feedback-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "feedback-accept-unknown-code",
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


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("feedback bundle must be a dict")
    out = {"film": bundle.get("film"),
           "licence": bundle.get("licence"),
           "canvas": bundle.get("canvas")}
    out.update(_compile_kwargs(bundle))
    out.update({"rendered": bundle.get("rendered"),
                "status": bundle.get("status", "completed"),
                "accepted": bundle.get("accepted") or []})
    return out


def _counts(findings):
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return errors, warnings


def feedback_plan(bundle):
    """Plan the feedback-resolve gate. ``bundle`` is
    {"film": {"name"}, "licence", "canvas", "items",
    "resolutions", "current_picture_sha", "rendered":
    <feedback_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors, warnings = _counts(findings)
    normalised.update({
        "kind": "feedback", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "feedback_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "feedback_verified": verified,
        "facts": facts})
    return normalised


def feedback_check(plan):
    """Validate a :func:`feedback_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "feedback":
        raise ValueError("not a feedback_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "feedback_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "feedback_verified": verified,
            "facts": facts,
            "coverage": feedback_coverage()}


def feedback_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(feedback_check, feedback_text, plan)


def feedback_text(plan):
    """One-line summary + one line per finding."""
    result = feedback_check(plan)
    lines = ["feedback: %d error(s), %d warning(s), "
             "feedback_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["feedback_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def feedback_coverage():
    """The six feedback guarantees, all enforced, plus
    honest pipeline coverage: the lifecycle is compiled
    here, staleness/evidence/openness measured here and
    PNG+SVG rendered here; the preview host stays
    outside."""
    return {"total": len(FEEDBACK_GUARANTEES),
            "enforced": len(FEEDBACK_GUARANTEES),
            "guarantees": [g[0] for g in FEEDBACK_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence"},
                {"stage": "pinned", "status": "covered",
                 "note": "picture sha per item, stale "
                         "counted"},
                {"stage": "evidence", "status": "covered",
                 "note": "changed picture / reason / "
                         "duplicate target"},
                {"stage": "open-blocks", "status": "covered",
                 "note": "open must blocks, rest warns"},
                {"stage": "measured", "status": "covered",
                 "note": "rates, ages, near-duplicates"},
                {"stage": "rendered", "status": "covered",
                 "note": "PNG sheet + SVG markers"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, canvas, ...}
    فيُوزَّع هنا (mode: "measure")؛ بلا مخرج وبلا
    لوحة تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("feedback needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("canvas"):
            raise ValueError(
                "feedback needs rendered, or canvas")
        bundle["rendered"] = feedback_compile(
            bundle["canvas"], **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = feedback_report(feedback_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة دورة ملاحظات المعاينة: كل بند نقر/تحديد/"
        "ملاحظة مثبّت على هاش الصورة التي رآها الإنسان، "
        "وكل إغلاق بدليل (صورة متغيرة لـfixed وسبب "
        "لـwontfix وهدف حقيقي لـduplicate)، وmust "
        "المفتوح يحجب الشحن وshould/nice يحذّران، "
        "والقديم على صورة أقدم وغير المثبّت والتكرار "
        "القريب تُقاس، ورسم PNG وSVG بعلامات ملوّنة "
        "بالحالة/الأهمية — تحكم على الدورة قبل الشحن",
        "film{name}, licence, canvas{width,height}, "
        "items?, resolutions?, current_picture_sha?, "
        "rendered? | canvas, accepted?"),
}
