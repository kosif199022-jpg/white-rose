"""بوابة النظرة الملتقطة (film.snaplook).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``snaplook`` في القلم الحي: الرسم ليس رؤية.
على الوكيل أن يلتقط وينظر إلى بكسلات فعلية — قصّ
بتكبير مُعلن بعد خطوة مسمّاة — وهذه البوابة تقيس
ما أظهرته كل نظرة فعلًا: هاش القصّ، والحبر، واللون
المهيمن، وكثافة الحواف، وهل غطّى القصّ البكسلات
التي غيّرتها تلك الخطوة. توسّع ``film.paintback``
(التي تُعيد الصورة كاملة)؛ لا شيء قبلها قاس النظرة
نفسها. فكرة نموذج رسم مدروسة منها (رخصة المصدر
غير متحقق منها كما دوّنها القلم؛ المضيف نفسه غير
مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.paintback`` ترسم وتعيد الصورة بعد كل أداة،
و``film.feedback`` تدير ملاحظات الإنسان المثبّتة؛
هذه وحدها تقيس نظرات الوكيل الملتقطة على قصّات
مكبّرة مقابل صندوق تغيير كل خطوة قبل الشحن.

- :func:`snaplook_compile` رسم ثم قياس النظرات.
- :func:`snaplook_svg_text` الصورة النهائية وإطارات
  القصّ SVG.
- :func:`snaplook_png_bytes` ورقة اتصال بالقصّات.
- البوابة ``snaplook_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, canvas, steps,
  looks, min_zoom, rendered, status, accepted} بست
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف الرسم يبقى خارجًا؛ البوابة تحكم على
النظرات المقيسة من البكسلات المرسومة هنا، لا
تلتقط شاشة ولا تقدّم واجهة رسم.
"""

import copy
import hashlib
import io
import json
from xml.sax.saxutils import escape as _xml_escape
from .gate_report import gate_report as _gate_report
from .paintback import (_apply, _composite,
                        _normalise_canvas,
                        paintback_compile)

CAPABILITY = "film.snaplook"

SNAPLOOK_GUARANTEES = (
    ("declared", "film declared; licence contract-only "
     "(source licence unverified, host stays outside)"),
    ("looked", "every look is a real crop of the picture "
     "after a named step, hashed from actual pixels"),
    ("covered", "each look's crop measured against the "
     "change bbox of the step it follows"),
    ("zoomed", "zoom declared per look; display size and "
     "low-zoom looks measured"),
    ("measured", "ink, dominant colour, edge density, "
     "blank looks and unlooked changes measured"),
    ("rendered", "looks rendered as a real PNG sheet "
     "and SVG overlay of the final picture"),
)
SNAPLOOK_STATUSES = ("completed", "failed")
SNAPLOOK_MAX_LOOKS = 64


def _composites(canvas, steps):
    """Composited picture after every step, in order."""
    work = _normalise_canvas(canvas)
    out, snapshots = [], []
    for step in steps:
        if step["tool"] == "undo":
            work = snapshots.pop()
        else:
            snapshots.append(copy.deepcopy(work))
            _apply(work, step)
        out.append(_composite(work))
    return work, out


def _overlap_frac(crop, bbox):
    cx, cy, cw, ch = crop
    ix = max(0, min(cx + cw, bbox[2] + 1)
             - max(cx, bbox[0]))
    iy = max(0, min(cy + ch, bbox[3] + 1)
             - max(cy, bbox[1]))
    area = (bbox[2] - bbox[0] + 1) \
        * (bbox[3] - bbox[1] + 1)
    return ix * iy / area


def snaplook_compile(canvas, steps, looks=None,
                     min_zoom=2.0):
    """Paint, then measure snapshot looks at real pixels.

    ``canvas``/``steps`` are paintback's. ``looks`` items:
    {id, after_step, crop [x, y, w, h] px, zoom, purpose}.
    Returns per-look pixel stats + aggregates + sha256.
    Structural problems raise ValueError."""
    if isinstance(min_zoom, bool) or not isinstance(
            min_zoom, (int, float)) \
            or not 0.25 <= float(min_zoom) <= 16.0:
        raise ValueError("min_zoom 0.25..16")
    if not isinstance(looks, list) or not looks \
            or len(looks) > SNAPLOOK_MAX_LOOKS:
        raise ValueError("looks 1..%d" % SNAPLOOK_MAX_LOOKS)
    painted = paintback_compile(canvas, steps)
    work, composites = _composites(canvas, steps)
    width, height = painted["width"], painted["height"]
    background = work["background"]
    seen_ids = set()
    out_looks = []
    for look in looks:
        if not isinstance(look, dict):
            raise ValueError("look must be a dict")
        lid = str(look.get("id") or "").strip()
        if not lid or lid in seen_ids:
            raise ValueError("look ids unique, non-empty")
        seen_ids.add(lid)
        after = look.get("after_step")
        if isinstance(after, bool) \
                or not isinstance(after, int) \
                or not 0 <= after < len(steps):
            raise ValueError(
                "look %s after_step 0..%d"
                % (lid, len(steps) - 1))
        crop = look.get("crop")
        if not isinstance(crop, (list, tuple)) \
                or len(crop) != 4 or any(
                    isinstance(v, bool)
                    or not isinstance(v, int) for v in crop):
            raise ValueError(
                "look %s crop [x, y, w, h] ints" % lid)
        cx, cy, cw, ch = crop
        if cw <= 0 or ch <= 0 or cx < 0 or cy < 0 \
                or cx + cw > width or cy + ch > height:
            raise ValueError(
                "look %s crop inside canvas" % lid)
        zoom = look.get("zoom", 1.0)
        if isinstance(zoom, bool) or not isinstance(
                zoom, (int, float)) \
                or not 0.25 <= float(zoom) <= 16.0:
            raise ValueError("look %s zoom 0.25..16" % lid)
        comp = composites[after]
        pixels = [comp[y][x]
                  for y in range(cy, cy + ch)
                  for x in range(cx, cx + cw)]
        rows = [["#%02X%02X%02X" % comp[y][x]
                 for x in range(cx, cx + cw)]
                for y in range(cy, cy + ch)]
        counts = {}
        for px in pixels:
            counts[px] = counts.get(px, 0) + 1
        dominant, dom_n = max(
            counts.items(), key=lambda kv: (kv[1], kv[0]))
        edges = pairs = 0
        for y in range(cy, cy + ch):
            for x in range(cx, cx + cw):
                lum = sum(comp[y][x]) / 3.0
                if x + 1 < cx + cw:
                    pairs += 1
                    if abs(lum - sum(comp[y][x + 1])
                           / 3.0) > 32:
                        edges += 1
                if y + 1 < cy + ch:
                    pairs += 1
                    if abs(lum - sum(comp[y + 1][x])
                           / 3.0) > 32:
                        edges += 1
        bbox = painted["journal"][after]["change_bbox"]
        coverage = 1.0 if bbox is None else round(
            _overlap_frac(crop, bbox), 4)
        ink = sum(1 for px in pixels if px != background)
        out_looks.append({
            "id": lid, "after_step": after,
            "step_name": painted["journal"][after]["name"],
            "crop": [cx, cy, cw, ch],
            "zoom": float(zoom),
            "display_px": [round(cw * float(zoom)),
                           round(ch * float(zoom))],
            "purpose": str(look.get("purpose")
                           or "").strip(),
            "picture_sha256": painted["journal"][after][
                "picture_sha256"],
            "crop_sha256": hashlib.sha256(json.dumps(
                rows, separators=(",", ":")).encode(
                    "utf-8")).hexdigest(),
            "ink_coverage": round(ink / len(pixels), 4),
            "distinct_colours": len(counts),
            "dominant_colour": "#%02X%02X%02X" % dominant,
            "dominant_share": round(dom_n / len(pixels), 4),
            "edge_density": round(edges / pairs, 4)
            if pairs else 0.0,
            "mean_luminance": round(
                sum(sum(px) / 3.0 for px in pixels)
                / len(pixels), 2),
            "change_bbox": bbox,
            "change_coverage": coverage,
            "blank": ink == 0})
    uncovered = []
    for entry in painted["journal"]:
        bbox = entry["change_bbox"]
        if bbox is None or not entry["changed_pixels"]:
            continue
        best = 0.0
        for look in out_looks:
            if look["after_step"] < entry["index"]:
                continue
            best = max(best,
                       _overlap_frac(look["crop"], bbox))
        if best < 0.9:
            uncovered.append(entry["index"])
    stats = {
        "looks": len(out_looks),
        "steps": len(steps),
        "steps_looked": len({l["after_step"]
                              for l in out_looks}),
        "final_looked": any(
            l["after_step"] == len(steps) - 1
            for l in out_looks),
        "blank_looks": sum(1 for l in out_looks
                           if l["blank"]),
        "low_zoom_looks": sum(
            1 for l in out_looks
            if l["zoom"] < float(min_zoom)),
        "min_zoom_seen": min(l["zoom"] for l in out_looks),
        "mean_change_coverage": round(
            sum(l["change_coverage"] for l in out_looks)
            / len(out_looks), 4),
        "uncovered_change_steps": uncovered,
        "purpose_missing": sum(
            1 for l in out_looks if not l["purpose"]),
        "distinct_crops": len({l["crop_sha256"]
                                for l in out_looks}),
        "min_zoom": float(min_zoom)}
    result = {"width": width, "height": height,
              "final_picture_sha256": painted[
                  "final_picture_sha256"],
              "looks": out_looks, "stats": stats}
    result["sha256"] = hashlib.sha256(json.dumps(
        result, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def snaplook_svg_text(canvas, steps, looks=None,
                      min_zoom=2.0):
    """Final picture pixels + look crop outlines as SVG."""
    req = snaplook_compile(canvas, steps, looks, min_zoom)
    painted = paintback_compile(canvas, steps)
    scale = 20
    width = req["width"] * scale
    height = req["height"] * scale
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d" viewBox="0 0 %d %d">'
             % (width, height, width, height),
             '<title>%s</title>' % _xml_escape(
                 "snaplook %d looks final %s"
                 % (req["stats"]["looks"],
                    req["final_picture_sha256"][:16]))]
    for y, row in enumerate(painted["final_pixels"]):
        for x, colour in enumerate(row):
            lines.append(
                '<rect x="%d" y="%d" width="%d" '
                'height="%d" fill="%s"/>'
                % (x * scale, y * scale, scale, scale,
                   colour))
    for look in req["looks"]:
        cx, cy, cw, ch = look["crop"]
        lines.append(
            '<rect x="%d" y="%d" width="%d" height="%d" '
            'fill="none" stroke="#FFD27F" '
            'stroke-width="3"><title>%s</title></rect>'
            % (cx * scale, cy * scale, cw * scale,
               ch * scale, _xml_escape(look["id"])))
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def snaplook_png_bytes(canvas, steps, looks=None,
                       min_zoom=2.0):
    """Contact sheet: each look crop enlarged + stats."""
    from PIL import Image, ImageDraw
    req = snaplook_compile(canvas, steps, looks, min_zoom)
    _work, composites = _composites(canvas, steps)
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    shown = req["looks"][:4]
    for i, look in enumerate(shown):
        cx, cy, cw, ch = look["crop"]
        comp = composites[look["after_step"]]
        ox, oy = 30 + i * 170, 40
        pw, ph = 150, 300
        sx, sy = pw / cw, ph / ch
        for y in range(ch):
            for x in range(cw):
                draw.rectangle(
                    [ox + x * sx, oy + y * sy,
                     ox + (x + 1) * sx - 1,
                     oy + (y + 1) * sy - 1],
                    fill=comp[cy + y][cx + x])
        draw.rectangle([ox, oy, ox + pw, oy + ph],
                       outline=(255, 210, 127))
        draw.text((ox, oy + ph + 8),
                  "%s step %d z%.1f" % (look["id"][:12],
                                        look["after_step"],
                                        look["zoom"]),
                  fill=(200, 200, 215))
        draw.text((ox, oy + ph + 26),
                  "ink %.2f cov %.2f"
                  % (look["ink_coverage"],
                     look["change_coverage"]),
                  fill=(200, 200, 215))
    st = req["stats"]
    rows = [
        "looks %d steps %d" % (st["looks"], st["steps"]),
        "final looked %s" % st["final_looked"],
        "blank %d low-zoom %d" % (st["blank_looks"],
                                  st["low_zoom_looks"]),
        "mean coverage %.2f" % st["mean_change_coverage"],
        "uncovered %s" % (st["uncovered_change_steps"],),
        "distinct crops %d" % st["distinct_crops"],
    ]
    for i, row in enumerate(rows):
        draw.text((730, 50 + i * 26), row,
                  fill=(200, 200, 215))
    draw.text((30, 505),
              "snaplook: %d looks sha %s"
              % (st["looks"], req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(bundle):
    return {"steps": bundle.get("steps"),
            "looks": bundle.get("looks"),
            "min_zoom": bundle.get("min_zoom", 2.0)}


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
        add("snaplook-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(bundle.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("snaplook-licence", "error",
            "licence %r is not contract-only (source "
            "licence unverified)" % (bundle.get("licence"),),
            "declare contract-only; the paint host "
            "stays outside")
    rendered = bundle.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = snaplook_compile(bundle.get("canvas"),
                                 **_compile_kwargs(bundle))
    except (ValueError, TypeError) as exc:
        add("snaplook-invalid-input", "error", str(exc),
            "declare looks with crops inside the canvas",
            "looked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"looks": st["looks"], "steps": st["steps"],
                 "final_looked": st["final_looked"],
                 "mean_change_coverage":
                     st["mean_change_coverage"],
                 "sha256": proof["sha256"]}
        if not st["final_looked"]:
            add("snaplook-final-not-looked", "error",
                "no look at the final picture; the agent "
                "never saw what it ships",
                "snapshot-and-look after the last step",
                "looked")
        if st["mean_change_coverage"] < 0.5:
            add("snaplook-change-uncovered", "error",
                "looks cover only %.2f of the changes "
                "they follow" % st["mean_change_coverage"],
                "crop around the changed pixels",
                "covered")
        if st["blank_looks"] == st["looks"]:
            add("snaplook-all-blank", "error",
                "every look is blank background",
                "look where the ink is", "measured")
        elif st["blank_looks"]:
            add("snaplook-blank-look", "warning",
                "%d look(s) are blank background"
                % st["blank_looks"],
                "drop or move blank looks", "measured")
        if st["uncovered_change_steps"]:
            add("snaplook-unlooked-changes", "warning",
                "changed steps never covered by a later "
                "look: %s"
                % (st["uncovered_change_steps"],),
                "look at each changed region", "covered")
        if st["low_zoom_looks"]:
            add("snaplook-low-zoom", "warning",
                "%d look(s) below zoom %.1f"
                % (st["low_zoom_looks"], st["min_zoom"]),
                "zoom in so pixels are legible", "zoomed")
        if st["purpose_missing"]:
            add("snaplook-purpose-missing", "warning",
                "%d look(s) declare no purpose"
                % st["purpose_missing"],
                "say what each look checks", "declared")
        if st["looks"] == 1 and st["steps"] > 3:
            add("snaplook-single-look", "warning",
                "one look for %d steps" % st["steps"],
                "look as you paint, not only at the end",
                "looked")
        if complete:
            if rendered != proof:
                add("snaplook-rendered-mismatch", "error",
                    "rendered snaplook differs from "
                    "snaplook_compile output",
                    "ship snaplook_compile(...) verbatim",
                    "looked")
            else:
                verified = True
    status = bundle.get("status", "completed")
    if status not in SNAPLOOK_STATUSES:
        add("snaplook-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("snaplook-output-failed", "error",
            "snaplook marked failed",
            "re-look at the picture; do not ship",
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
                "code": "snaplook-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "snaplook-accept-unknown-code",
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
        raise ValueError("snaplook bundle must be a dict")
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


def snaplook_plan(bundle):
    """Plan the snapshot-look gate. ``bundle`` is {"film":
    {"name"}, "licence": "contract-only", "canvas",
    "steps", "looks", "min_zoom",
    "rendered": <snaplook_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors, warnings = _counts(findings)
    normalised.update({
        "kind": "snaplook", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "snaplook_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "snaplook_verified": verified,
        "facts": facts})
    return normalised


def snaplook_check(plan):
    """Validate a :func:`snaplook_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "snaplook":
        raise ValueError("not a snaplook_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "snaplook_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "snaplook_verified": verified,
            "facts": facts,
            "coverage": snaplook_coverage()}


def snaplook_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(snaplook_check, snaplook_text,
                        plan)


def snaplook_text(plan):
    """One-line summary + one line per finding."""
    result = snaplook_check(plan)
    lines = ["snaplook: %d error(s), %d warning(s), "
             "snaplook_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["snaplook_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def snaplook_coverage():
    """The six snapshot-look guarantees, all enforced,
    plus honest pipeline coverage: the looks are
    measured from painted pixels here and render
    PNG+SVG; the paint host stays outside."""
    return {"total": len(SNAPLOOK_GUARANTEES),
            "enforced": len(SNAPLOOK_GUARANTEES),
            "guarantees": [g[0]
                           for g in SNAPLOOK_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, contract-only licence"},
                {"stage": "looked", "status": "covered",
                 "note": "crop hash from actual pixels"},
                {"stage": "covered", "status": "covered",
                 "note": "crop vs change bbox measured"},
                {"stage": "zoomed", "status": "covered",
                 "note": "zoom + display size measured"},
                {"stage": "measured", "status": "covered",
                 "note": "ink/dominant/edge/blank"},
                {"stage": "rendered", "status": "covered",
                 "note": "PNG sheet + SVG overlay"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, canvas, steps,
    looks} فيُقاس هنا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("snaplook needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("canvas") \
                or not bundle.get("steps") \
                or not bundle.get("looks"):
            raise ValueError(
                "snaplook needs rendered, or "
                "canvas+steps+looks")
        bundle["rendered"] = snaplook_compile(
            bundle["canvas"], **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = snaplook_report(snaplook_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة النظرة الملتقطة: كل نظرة قصّ فعلي من "
        "الصورة بعد خطوة مسمّاة يُهشَّم من بكسلات "
        "حقيقية، وتُقاس تغطيته لصندوق تغيير خطوته "
        "وتكبيره وحبره ولونه المهيمن وكثافة حوافه، "
        "والنظرات الفارغة والتغييرات غير المنظورة "
        "تُعدّ، ورسم PNG وSVG بإطارات القصّ — تحكم "
        "على أن الوكيل رأى ما يشحنه قبل الشحن",
        "film{name}, licence, canvas, steps, looks, "
        "min_zoom?, rendered? | canvas+steps+looks, "
        "accepted?"),
}
