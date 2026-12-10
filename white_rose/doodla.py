"""بوابة السكتش الحتمي (film.doodla).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``deterministic-sketch`` في القلم الحي (هبطت على main بعد
``6744dca`` حتى ``e5f290f``): خصائص رسم معلنة + بذرة +
زمن = نفس البكسلات على أي جهاز، بوحدات مستند لا تتغير
مع المقياس، فالمعاينة والنهائي نفس الكود بمقياسين،
والرندر يبلّغ حقائق ما رسمه (حبر، صندوق، طول مرسوم)
ليستطيع الوكيل أن يرندر وينظر ويقيس ويراجع. الفكرة
والعتبات مدروسة من مرجع القلم (نموذج doodla عنده نموذج
فقط بلا كود منسوخ)؛ الكود هنا من الصفر بمكتبة قياسية
وPillow محليًا.

الفرق عن القدرات القريبة: ``visual.whiteboard_paint``
طبقات سبورة، و``film.penfill`` تظليل داخل مضلع، وأنماط
الرسم في ``gates_story`` وصفات أسلوب. هذه ترندر سكتشًا
حتميًا من خصائص معلنة وتحكم على بكسلاته قبل الشحن.

- :func:`sketch_render` إطار واحد + حقائق مرسومة: حبر
  وحصته وصندوقه وضربات/نقاط مرسومة وطول بوحدات
  المستند وهاش PNG.
- :func:`sketch_png` بايتات PNG للإطار نفسه.
- :func:`sketch_proof` حزمة معاينة 1x ونهائي 2x بنفس
  الكود؛ الحبر ينمو ~4x والهاش يثبّت الخصائص والبذرة
  والزمن وهاشي PNG.
- البوابة ``doodla_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, props, seed, time_s,
  rendered, status, accepted} بست ضمانات: إعلان،
  حتمية، مقياس، حقائق، حبر، ومخرج معاد اشتقاقه بهاش
  مثبّت. الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛
  التحذير وحده يسحب ``doodla_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي.

حد صريح: جمال السكتش يبقى حكمًا بشريًا؛ البوابة تثبت
أن البكسلات المشحونة هي رندر الخصائص والبذرة والزمن
المعلنة، لا أنها جميلة.
"""

import hashlib
import io
import json
import math
import random

CAPABILITY = "film.doodla"

DOODLA_GUARANTEES = (
    ("declared", "film, source, props, seed, time declared"),
    ("deterministic", "same props+seed+time, same pixels"),
    ("scale", "preview/final same code, ink/bbox scale true"),
    ("facts", "drawn facts re-derived, never trusted"),
    ("ink", "ink present, coverage sane, jitter bounded"),
    ("output", "output re-derived, sha pinned, done"),
)
DOODLA_STATUSES = ("completed", "failed")
DOODLA_MAX_STROKES = 256
DOODLA_MAX_POINTS = 2048
DOODLA_MIN_STROKES = 3
DOODLA_INK_SHARE_WARN = 0.60
DOODLA_JITTER_WARN = 8.0


def _colour(value, what):
    if not isinstance(value, (list, tuple)) \
            or len(value) != 3:
        raise ValueError("%s must be [r, g, b]" % what)
    channels = []
    for channel in value:
        channel = int(channel)
        if not 0 <= channel <= 255:
            raise ValueError("%s channel out of range" % what)
        channels.append(channel)
    return channels


def _props(props):
    """تحقق من خصائص السكتش وطبّعها (وحدات مستند).

    أي غموض أو تجاوز ميزانية يُرفض بـ ValueError؛
    الميزانيات ترفض ولا تقتطع أبدًا. النقاط والعروض
    والاهتزاز بوحدات المستند فلا يغيّر المقياس الرسم."""
    if not isinstance(props, dict):
        raise ValueError("props must be a dict")
    try:
        width = float(props["width"])
        height = float(props["height"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("props width/height required")
    if not 16 <= width <= 4096 \
            or not 16 <= height <= 4096:
        raise ValueError("props width/height out of range")
    background = _colour(
        props.get("background", [250, 247, 240]),
        "background")
    strokes_in = props.get("strokes")
    if not isinstance(strokes_in, list) or not strokes_in:
        raise ValueError("props.strokes required")
    if len(strokes_in) > DOODLA_MAX_STROKES:
        raise ValueError("too many strokes (>%d)"
                         % DOODLA_MAX_STROKES)
    strokes = []
    for i, stroke in enumerate(strokes_in):
        if not isinstance(stroke, dict):
            raise ValueError("stroke %d must be a dict" % i)
        points_in = stroke.get("points")
        if not isinstance(points_in, list) \
                or not 2 <= len(points_in) \
                <= DOODLA_MAX_POINTS:
            raise ValueError(
                "stroke %d needs 2..%d points"
                % (i, DOODLA_MAX_POINTS))
        points = []
        for point in points_in:
            try:
                x, y = float(point[0]), float(point[1])
            except (TypeError, ValueError, IndexError):
                raise ValueError(
                    "stroke %d point not [x, y]" % i)
            points.append([round(x, 3), round(y, 3)])
        try:
            stroke_width = float(stroke.get("width", 3.0))
            jitter = float(stroke.get("jitter", 0.0))
            passes = int(stroke.get("passes", 1))
        except (TypeError, ValueError):
            raise ValueError("stroke %d numbers invalid" % i)
        if not 0.25 <= stroke_width <= 64:
            raise ValueError(
                "stroke %d width out of range" % i)
        if not 0 <= jitter <= 32:
            raise ValueError(
                "stroke %d jitter out of range" % i)
        if not 1 <= passes <= 4:
            raise ValueError(
                "stroke %d passes out of range" % i)
        reveal = stroke.get("reveal", [0.0, 1.0])
        try:
            t0, t1 = float(reveal[0]), float(reveal[1])
        except (TypeError, ValueError, IndexError):
            raise ValueError("stroke %d reveal invalid" % i)
        if t0 < 0 or t1 <= t0:
            raise ValueError(
                "stroke %d reveal must be [t0, t1], t1>t0" % i)
        strokes.append({
            "id": str(stroke.get("id") or "s%03d" % (i + 1)),
            "points": points,
            "width": stroke_width,
            "colour": _colour(
                stroke.get("colour", [40, 32, 48]),
                "stroke %d colour" % i),
            "jitter": jitter,
            "passes": passes,
            "reveal": [t0, t1]})
    if len({s["id"] for s in strokes}) != len(strokes):
        raise ValueError("stroke ids must be unique")
    return {"width": width, "height": height,
            "background": background, "strokes": strokes}


def _revealed(points, fraction):
    """بادئة الخط المنكسر التي تغطي ``fraction`` من طول
    القوس، مع استيفاء نقطة القطع؛ ويُرجع الطول المرسوم."""
    lengths = [math.hypot(b[0] - a[0], b[1] - a[1])
               for a, b in zip(points, points[1:])]
    total = sum(lengths)
    if fraction >= 1.0:
        return [list(p) for p in points], total
    if fraction <= 0.0 or total <= 0:
        return [], 0.0
    budget = total * fraction
    out = [list(points[0])]
    drawn = 0.0
    for (a, b), length in zip(zip(points, points[1:]),
                              lengths):
        if drawn + length <= budget:
            out.append(list(b))
            drawn += length
        else:
            if length > 0:
                cut = (budget - drawn) / length
                out.append([a[0] + (b[0] - a[0]) * cut,
                            a[1] + (b[1] - a[1]) * cut])
            drawn = budget
            break
    return out, drawn


def _image(props, seed, time_s, scale):
    """ارندر خصائص مطبّعة عند ``scale``؛ حتمي: الاهتزاز
    من مولّد مبذور لكل ضربة بوحدات المستند، فالمعاينة
    والنهائي يرسمان السكتش نفسه."""
    from PIL import Image, ImageDraw
    width_px = max(1, int(round(props["width"] * scale)))
    height_px = max(1, int(round(props["height"] * scale)))
    image = Image.new("RGB", (width_px, height_px),
                      tuple(props["background"]))
    draw = ImageDraw.Draw(image)
    strokes_drawn = points_drawn = 0
    length_doc = 0.0
    for i, stroke in enumerate(props["strokes"]):
        t0, t1 = stroke["reveal"]
        fraction = (float(time_s) - t0) / (t1 - t0)
        fraction = max(0.0, min(1.0, fraction))
        if fraction <= 0.0:
            continue
        revealed, drawn = _revealed(stroke["points"],
                                    fraction)
        if len(revealed) < 2:
            continue
        strokes_drawn += 1
        points_drawn += len(revealed)
        length_doc += drawn
        line_width = max(1, int(round(
            stroke["width"] * scale)))
        for pass_no in range(stroke["passes"]):
            rng = random.Random(
                "doodla:%s:%d:%d" % (seed, i, pass_no))
            jitter = stroke["jitter"] * (
                1.0 if pass_no == 0 else 0.6)
            pts = [((x + rng.uniform(-jitter, jitter))
                    * scale,
                    (y + rng.uniform(-jitter, jitter))
                    * scale)
                   for x, y in revealed]
            draw.line(pts, fill=tuple(stroke["colour"]),
                      width=line_width, joint="curve")
            radius = line_width / 2.0
            for x, y in (pts[0], pts[-1]):
                draw.ellipse([x - radius, y - radius,
                              x + radius, y + radius],
                             fill=tuple(stroke["colour"]))
    return image, strokes_drawn, points_drawn, length_doc


def _png_bytes(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def _scale(scale):
    scale = float(scale)
    if not 0.05 <= scale <= 8.0:
        raise ValueError("scale out of range")
    return scale


def sketch_render(props, seed, time_s, scale=1.0):
    """ارندر إطار سكتش حتميًا واحدًا + حقائق مرسومة.

    نفس الخصائص والبذرة والزمن والمقياس يعطي PNG
    مطابقًا بايتًا على أي جهاز (اهتزاز مبذور، لا ساعة
    حائط، لا خيوط). الحقائق: بكسلات الحبر وحصته
    وصندوقه والضربات/النقاط المرسومة والطول بوحدات
    المستند وهاش PNG."""
    normalised = _props(props)
    scale = _scale(scale)
    image, strokes_drawn, points_drawn, length_doc = \
        _image(normalised, seed, time_s, scale)
    png = _png_bytes(image)
    background = bytes(normalised["background"])
    raw = image.tobytes()
    ink = 0
    min_x, min_y = image.width, image.height
    max_x = max_y = -1
    for index in range(image.width * image.height):
        if raw[index * 3:index * 3 + 3] != background:
            ink += 1
            x = index % image.width
            y = index // image.width
            min_x = min(min_x, x)
            max_x = max(max_x, x)
            min_y = min(min_y, y)
            max_y = max(max_y, y)
    return {
        "seed": seed, "time_s": float(time_s),
        "scale": scale,
        "width_px": image.width,
        "height_px": image.height,
        "strokes_total": len(normalised["strokes"]),
        "strokes_drawn": strokes_drawn,
        "points_drawn": points_drawn,
        "length_doc": round(length_doc, 3),
        "ink_pixels": ink,
        "ink_share": round(
            ink / float(image.width * image.height), 6),
        "ink_bbox": [min_x, min_y, max_x, max_y]
        if ink else None,
        "png_sha256": hashlib.sha256(png).hexdigest(),
        "png_bytes": len(png)}


def sketch_png(props, seed, time_s, scale=1.0):
    """بايتات PNG لإطار سكتش حتمي واحد؛ تهشّ إلى
    ``sketch_render(...)["png_sha256"]``."""
    normalised = _props(props)
    image, _drawn, _points, _length = _image(
        normalised, seed, time_s, _scale(scale))
    return _png_bytes(image)


def sketch_proof(props, seed, time_s):
    """حزمة إثبات معاينة 1x + نهائي 2x بنفس الكود.

    الحبر ينمو ~4x والصندوق ~2x؛ وهاش الحزمة يثبّت
    الخصائص والبذرة والزمن وهاشي PNG."""
    normalised = _props(props)
    preview = sketch_render(normalised, seed, time_s, 1.0)
    final = sketch_render(normalised, seed, time_s, 2.0)
    ratio = (final["ink_pixels"]
             / float(preview["ink_pixels"])
             if preview["ink_pixels"] else None)
    canon = {"props": normalised, "seed": seed,
             "time_s": float(time_s),
             "preview_png": preview["png_sha256"],
             "final_png": final["png_sha256"]}
    return {"preview": preview, "final": final,
            "ink_ratio": round(ratio, 4) if ratio else None,
            "sha256": hashlib.sha256(json.dumps(
                canon, ensure_ascii=False,
                sort_keys=True).encode("utf-8")).hexdigest(),
            "status": "completed"}


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") \
        if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else None
    props = bundle.get("props") \
        if isinstance(bundle, dict) else None
    seed = bundle.get("seed") \
        if isinstance(bundle, dict) else None
    time_s = bundle.get("time_s") \
        if isinstance(bundle, dict) else None
    rendered = bundle.get("rendered") \
        if isinstance(bundle, dict) else {}
    rendered = rendered if isinstance(rendered, dict) \
        else {}
    complete = True
    normalised = None
    if props:
        try:
            normalised = _props(props)
        except (ValueError, TypeError):
            normalised = None
    preview = rendered.get("preview") \
        if isinstance(rendered.get("preview"), dict) else {}
    final = rendered.get("final") \
        if isinstance(rendered.get("final"), dict) else {}
    facts = {
        "stroke_count": len(normalised["strokes"])
        if normalised else 0,
        "strokes_drawn": preview.get("strokes_drawn"),
        "ink_pixels": preview.get("ink_pixels"),
        "ink_share": preview.get("ink_share"),
        "ink_ratio": rendered.get("ink_ratio"),
        "length_doc": preview.get("length_doc"),
        "sha256": rendered.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("doodla-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    label = source.get("label") or source.get("name") \
        if isinstance(source, dict) else source
    if not str(label or "").strip():
        add("doodla-source-undeclared", "error",
            "sketch source not declared",
            "declare source (props origin + date)",
            "declared")
        complete = False
    if not props:
        add("doodla-props-undeclared", "error",
            "no sketch props declared",
            "declare props {width, height, strokes}",
            "declared")
        complete = False
    elif normalised is None:
        add("doodla-invalid-input", "error",
            "props invalid or over budget (strokes/points/"
            "width/jitter/reveal)",
            "fix props inside budgets", "declared")
        complete = False
    if seed is None or str(seed) == "":
        add("doodla-seed-undeclared", "error",
            "no seed declared; pixels cannot be reproduced",
            "declare the integer seed", "deterministic")
        complete = False
    if time_s is None:
        add("doodla-time-undeclared", "error",
            "no time declared; reveal state unknown",
            "declare time_s", "deterministic")
        complete = False
    if normalised is not None:
        if len(normalised["strokes"]) < DOODLA_MIN_STROKES:
            add("doodla-too-few-strokes", "error",
                "only %d stroke(s); not a sketch yet"
                % len(normalised["strokes"]),
                "declare at least %d strokes"
                % DOODLA_MIN_STROKES, "facts")
        jitter_max = max(s["jitter"]
                         for s in normalised["strokes"])
        if jitter_max > DOODLA_JITTER_WARN:
            add("doodla-jitter-high", "warning",
                "jitter %.1f doc units may swallow the "
                "drawing" % jitter_max,
                "keep jitter <= %.0f" % DOODLA_JITTER_WARN,
                "ink")
        if seed is not None and time_s is not None:
            proof = sketch_proof(normalised, seed, time_s)
            if rendered.get("sha256") != proof["sha256"] \
                    or preview.get("png_sha256") \
                    != proof["preview"]["png_sha256"] \
                    or final.get("png_sha256") \
                    != proof["final"]["png_sha256"]:
                add("doodla-rendered-mismatch", "error",
                    "shipped pixels are not the re-derived "
                    "props+seed+time render",
                    "ship sketch_proof(...) verbatim",
                    "deterministic")
                complete = False
            if not proof["preview"]["ink_pixels"]:
                add("doodla-empty-ink", "error",
                    "nothing drawn at time %s (all strokes "
                    "unrevealed or off-canvas)" % (time_s,),
                    "pick a time inside the reveals", "ink")
            share = proof["preview"]["ink_share"]
            if share > DOODLA_INK_SHARE_WARN:
                add("doodla-ink-flood", "warning",
                    "ink covers %.0f%% of the canvas"
                    % (share * 100),
                    "a sketch is mostly paper", "ink")
            ratio = proof["ink_ratio"]
            if ratio is not None:
                if not 2.5 <= ratio <= 5.5:
                    add("doodla-scale-insane", "error",
                        "final/preview ink ratio %.2f, not "
                        "~4; preview and final are not the "
                        "same drawing" % ratio,
                        "render both from the same props",
                        "scale")
                elif not 3.2 <= ratio <= 4.8:
                    add("doodla-scale-loose", "warning",
                        "final/preview ink ratio %.2f "
                        "drifts from 4" % ratio,
                        "check widths/jitter at scale",
                        "scale")
    statuses = []
    for status in (bundle.get("status")
                   if isinstance(bundle, dict) else None,
                   rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in DOODLA_STATUSES:
            add("doodla-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly", "output")
            complete = False
        elif status == "failed":
            add("doodla-output-failed", "error",
                "the sketch render job failed",
                "fix the job before shipping", "output")
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "doodla-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "doodla-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no "
                           "finding" % (code,),
                "hint": "accept only a finding actually "
                        "raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("doodla bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    rendered = dict(bundle.get("rendered") or {})
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": bundle.get("source"),
            "props": bundle.get("props"),
            "seed": bundle.get("seed"),
            "time_s": bundle.get("time_s"),
            "rendered": rendered,
            "status": bundle.get("status",
                                 rendered.get("status")),
            "accepted": accepted}


def doodla_plan(bundle):
    """خطّط بوابة doodla. ``bundle`` هو ``{"film":
    {"name"}, "source": <label>, "props": {width, height,
    background, strokes[{points, width, colour, jitter,
    passes, reveal}]}, "seed", "time_s", "rendered":
    <مخرج sketch_proof>, "status", "accepted": [...]}``.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا (بكسلات
    ومقياس وهاش معاد اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "doodla", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "doodla_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "doodla_verified": verified,
        "facts": facts})
    return normalised


def doodla_check(plan):
    """تحقق من قاموس :func:`doodla_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "doodla":
        raise ValueError("not a doodla_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "doodla_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "doodla_verified": verified,
            "facts": facts,
            "coverage": doodla_coverage()}


def doodla_report(plan):
    """نتيجة البوابة + عدّ لكل كود لتشكيل واحد."""
    result = doodla_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = doodla_text(plan)
    return result


def doodla_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = doodla_check(plan)
    lines = ["doodla: %d error(s), %d warning(s), "
             "doodla_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["doodla_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def doodla_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    sketch_render/proof يرسمان ويقيسان البكسلات الحقيقية؛
    جمال السكتش يبقى عملًا بشريًا."""
    pipeline = [
        ("declared", "covered",
         "film, source, props, seed, time"),
        ("deterministic", "covered",
         "seeded jitter, byte-identical PNG"),
        ("scale", "covered",
         "preview/final ink ratio ~4"),
        ("facts", "covered", "ink/bbox/length re-derived"),
        ("ink", "covered", "empty/flood/jitter checked"),
        ("output", "covered", "output re-derived, sha"),
    ]
    return {"total": len(DOODLA_GUARANTEES),
            "enforced": len(DOODLA_GUARANTEES),
            "guarantees": [g[0] for g in DOODLA_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {props, seed, time_s, film, source}
    فيُبنى الإثبات هنا (mode: "measure")؛ بلا رندر وبلا
    خصائص تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("doodla needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("props"):
            raise ValueError(
                "doodla needs rendered, or props")
        if bundle.get("seed") is None \
                or bundle.get("time_s") is None:
            raise ValueError(
                "doodla measure needs seed and time_s")
        bundle["rendered"] = sketch_proof(
            bundle["props"], bundle["seed"],
            bundle["time_s"])
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = doodla_report(doodla_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة السكتش الحتمي: خصائص رسم معلنة وبذرة وزمن "
        "يرندرون نفس البكسلات على أي جهاز بوحدات مستند، "
        "المعاينة والنهائي نفس الكود بمقياسين وحبر ينمو "
        "~4x، وحقائق مرسومة (حبر/صندوق/طول) معاد "
        "اشتقاقها بهاش مثبّت — بخلاف أنماط الرسم الوصفية، "
        "هذه ترندر وتحكم على البكسلات قبل الشحن",
        "film{name}, source, props{width,height,"
        "background?,strokes[{points,width?,colour?,"
        "jitter?,passes?,reveal?}]}, seed, time_s, "
        "rendered? | props + seed + time_s, accepted?"),
}
