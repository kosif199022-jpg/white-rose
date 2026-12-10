"""بوابة تعبئة القلم بالتظليل hatch (film.penfill).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``penfill`` في القلم الحي (دلتا بعد نقطة التثبيت
``b5c5292`` حتى ``192b57c``، ثم دلتا الثقوب والتقاطع بعد
``dd94dfe`` حتى ``fb2fbb1``): شكل مرسوم (معطف، وشاح، سماء
فجر) مملوء بلون مسطح يقرأ كقصاصة جاهزة؛ القلم يملؤه
بخطوط تظليل متوازية مقصوصة على حدود المضلع بالضبط.
هنا تُقصّ خطوط مسح متوازية بمسافة وزاوية وسمك قلم معلنة
على المضلع باقتران زوجي-فردي (even-odd) فتُظلَّل الأشكال
المقعّرة والثلمات بلا خط يعبر الفراغ، وتُرتَّب الخطوط
ذهابًا وإيابًا (boustrophedon) فلا يكاد القلم يُرفع،
وتُقاس الأطوال وتنقّل القلم المرفوع وتغطية الحبر. الثقوب
الاختيارية ``holes`` (نوافذ/عيون/فراغات داخل الشكل) تدخل
الاقتران نفسه فلا يعبر خط داخلها، والمساحة والحبر على
الصافي (المحيط ناقص الثقوب)؛ و``passes=2`` يضيف تمريرة
تقاطع ثانية عند الزاوية+90°. الفكرة والعتبات مدروسة من
القلم؛ الكود هنا من الصفر بمكتبة قياسية فقط، بلا استيراد
من القلم وبلا نسخ حرفي.

الفرق عن القائم: ``visual.svg`` يملأ المضلع بلون مسطح
(``fill``) بلا خطوط، و``whiteboard_paint`` اسم طبقة
«fill» في ترتيب الرسم، و``ink_sim``/``drawing`` لا يقصّان
تظليلًا على مضلع؛ هذه الوحدة تولّد خطوط التظليل نفسها
وتحكم على احتوائها وكثافة حبرها قبل الرسم.

- :func:`penfill_hatch` خطوط مقصوصة بترتيب ذهاب وإياب +
  عدد خطوط/مقاطع + طول كلي + تنقّل قلم مرفوع + مساحة
  (صافية عند وجود ثقوب) + تغطية حبر (طول × سمك ÷ مساحة،
  بسقف 1) + هاش sha256. بلا ثقوب وبتمريرة واحدة يبقى
  شكل المخرج والهاش كما كانا حرفيًا؛ حقول
  ``holes``/``passes``/``pass_segment_counts`` تظهر فقط
  عند استخدامها.
- البوابة ``penfill_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source{polygon, spacing,
  angle_deg, stroke_width, holes?, passes?}, measured,
  accepted} بست ضمانات: إعلان، هندسة بسيطة بمساحة حقيقية
  بلا تقاطع ذاتي وثقوب بسيطة داخل المحيط بلا تداخل،
  معاملات في المدى (passes إما 1 أو 2)، مقاطع هي التظليل
  المقصوص حرفيًا، احتواء كل طرف/منتصف داخل الشكل وخارج
  داخل الثقوب، ومخرج بتغطية حبر معقولة مكتمل بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده (حبر > 55%) يسحب ``penfill_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي.

حد صريح: الوحدة تحسب الخطوط وتحكم؛ رسمها فعليًا على
الإطار (سمك/ملمس قلم حقيقي) خطوة لاحقة خارجها، وتغطية
الحبر تقدير طول×سمك لا عدّ بكسلات.
"""

import hashlib
import json
import math

CAPABILITY = "film.penfill"

PENFILL_GUARANTEES = (
    ("declared", "الفيلم والمضلع مُعلنان"),
    ("geometry", "مضلع بسيط بمساحة حقيقية بلا تقاطع ذاتي"),
    ("params", "المسافة والزاوية وسمك القلم في المدى"),
    ("segments", "المقاطع هي التظليل المقصوص حرفيًا"),
    ("containment", "كل طرف ومنتصف داخل الشكل"),
    ("output", "تغطية حبر معقولة ومكتمل وهاش مثبّت"),
)
PENFILL_STATUSES = ("completed", "failed")
PENFILL_INK_WARN = 0.55
PENFILL_INK_MAX = 0.90
PENFILL_INK_MIN = 0.01
SPACING_RANGE = (2.0, 200.0)
STROKE_RANGE = (0.5, 50.0)
MIN_AREA = 100.0


def _points(polygon):
    pts = []
    for item in polygon or []:
        x, y = item
        pts.append((float(x), float(y)))
    return pts


def _area(pts):
    total = 0.0
    for i, (x1, y1) in enumerate(pts):
        x2, y2 = pts[(i + 1) % len(pts)]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2.0


def _cross(a, b, c):
    return ((b[0] - a[0]) * (c[1] - a[1])
            - (b[1] - a[1]) * (c[0] - a[0]))


def _self_intersects(pts):
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        for j in range(i + 1, n):
            if abs(i - j) <= 1 or (i == 0 and j == n - 1):
                continue
            c, d = pts[j], pts[(j + 1) % n]
            signs = [_cross(c, d, a), _cross(c, d, b),
                     _cross(a, b, c), _cross(a, b, d)]
            if all(signs) and (signs[0] > 0) != (signs[1] > 0) \
                    and (signs[2] > 0) != (signs[3] > 0):
                return True
    return False


def _inside(pt, pts):
    # على الحدّ يُحسب داخلًا (أطراف التظليل تسكن هناك).
    x, y = pt
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        edge = math.dist(a, b)
        if edge and abs(_cross(a, b, pt)) / edge < 1e-4 \
                and min(a[0], b[0]) - 1e-6 <= x \
                <= max(a[0], b[0]) + 1e-6 \
                and min(a[1], b[1]) - 1e-6 <= y \
                <= max(a[1], b[1]) + 1e-6:
            return True
    inside = False
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        if (y1 > y) != (y2 > y) \
                and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def _on_boundary(pt, pts):
    x, y = pt
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        edge = math.dist(a, b)
        if edge and abs(_cross(a, b, pt)) / edge < 1e-4 \
                and min(a[0], b[0]) - 1e-6 <= x \
                <= max(a[0], b[0]) + 1e-6 \
                and min(a[1], b[1]) - 1e-6 <= y \
                <= max(a[1], b[1]) + 1e-6:
            return True
    return False


def _strictly_inside(pt, pts):
    # داخل لا على الحدّ: أطراف الخط تسكن حدّ الثقب شرعًا،
    # المحظور هو داخله فقط.
    return _inside(pt, pts) and not _on_boundary(pt, pts)


def _segments_touch(a, b, c, d):
    # يلتقي القطعان أصلًا (تقاطع أو لمس).
    signs = [_cross(c, d, a), _cross(c, d, b),
             _cross(a, b, c), _cross(a, b, d)]
    if all(signs) and (signs[0] > 0) != (signs[1] > 0) \
            and (signs[2] > 0) != (signs[3] > 0):
        return True
    for pt, p, q in ((a, c, d), (b, c, d), (c, a, b), (d, a, b)):
        if _cross(p, q, pt) == 0 \
                and min(p[0], q[0]) - 1e-9 <= pt[0] \
                <= max(p[0], q[0]) + 1e-9 \
                and min(p[1], q[1]) - 1e-9 <= pt[1] \
                <= max(p[1], q[1]) + 1e-9:
            return True
    return False


def _validate_holes(pts, holes):
    """تحقق من ثقوب المضلع؛ تعيدها قوائم نقاط.

    كل ثقب بسيط بمساحة حقيقية، داخل المحيط تمامًا (رؤوسه
    داخله بصرامة ولا ضلع يمسّ المحيط)، ولا يتداخل مع ثقب
    آخر. أي خرق يرفع ValueError."""
    if holes is None:
        return []
    if not isinstance(holes, (list, tuple)):
        raise ValueError("penfill holes must be a list of polygons")
    rings = []
    for idx, hole in enumerate(holes):
        try:
            ring = _points(hole)
        except (TypeError, ValueError):
            raise ValueError(
                "penfill hole %d is not a list of points" % idx)
        if len(ring) < 3:
            raise ValueError(
                "penfill hole %d needs >=3 points" % idx)
        if _self_intersects(ring):
            raise ValueError(
                "penfill hole %d is self-intersecting" % idx)
        if _area(ring) <= 1e-9:
            raise ValueError("penfill hole %d area is zero" % idx)
        if not all(_strictly_inside(v, pts) for v in ring):
            raise ValueError(
                "penfill hole %d is not fully inside "
                "the polygon" % idx)
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            for j in range(len(pts)):
                c, d = pts[j], pts[(j + 1) % len(pts)]
                if _segments_touch(a, b, c, d):
                    raise ValueError(
                        "penfill hole %d crosses the "
                        "polygon outline" % idx)
        rings.append(ring)
    for i in range(len(rings)):
        for j in range(i + 1, len(rings)):
            one, two = rings[i], rings[j]
            overlap = (
                any(_inside(v, two) for v in one)
                or any(_inside(v, one) for v in two)
                or any(_segments_touch(
                    one[k], one[(k + 1) % len(one)],
                    two[m], two[(m + 1) % len(two)])
                    for k in range(len(one))
                    for m in range(len(two))))
            if overlap:
                raise ValueError(
                    "penfill holes %d and %d overlap" % (i, j))
    return rings


def penfill_hatch(polygon, spacing=14.0, angle_deg=35.0,
                  stroke_width=3.0, holes=(), passes=1):
    """قصّ خطوط تظليل متوازية على ``polygon``.

    خطوط مسح عند ``angle_deg`` كل ``spacing`` وحدة تُقاطع
    مع الحدود وتُقترن زوجي-فردي، فالشكل المقعّر يأخذ
    مقاطع منفصلة لكل فص ولا يعبر خط ثلمة. ``holes`` قائمة
    اختيارية لمضلعات ثقوب داخل المحيط تمامًا: نقاط تقاطعها
    تدخل الاقتران نفسه فلا يعبر خط داخل ثقب، والمساحة
    والحبر على الصافي (المحيط ناقص الثقوب). ``passes=2``
    يضيف تمريرة تقاطع ثانية عند الزاوية+90°؛ المقاطع
    التمريرة الأولى ثم الثانية، كلٌّ ذهابًا وإيابًا. تُعاد
    المقاطع بترتيب رسم ذهاب وإياب مع الطول الكلي وتنقّل
    القلم المرفوع بين المقاطع والمساحة وتغطية الحبر
    (طول × سمك ÷ مساحة) وهاش مثبّت. النداء الافتراضي (بلا
    ثقوب، تمريرة واحدة) يعيد شكل المخرج الأصلي حرفيًا؛
    حقول ``holes``/``passes``/``pass_segment_counts`` تظهر
    فقط عند استخدامها.
    """
    pts = _points(polygon)
    spacing = float(spacing)
    angle = float(angle_deg) % 180.0
    stroke = float(stroke_width)
    if len(pts) < 3:
        raise ValueError("penfill polygon needs >=3 points")
    if not SPACING_RANGE[0] <= spacing <= SPACING_RANGE[1]:
        raise ValueError("penfill spacing must be 2..200")
    if not STROKE_RANGE[0] <= stroke <= STROKE_RANGE[1]:
        raise ValueError("penfill stroke_width must be 0.5..50")
    if isinstance(passes, bool) or passes not in (1, 2):
        raise ValueError("penfill passes must be 1 or 2")
    area = _area(pts)
    if area <= 0:
        raise ValueError("penfill polygon area is zero")
    rings = _validate_holes(pts, holes)
    net_area = area - sum(_area(ring) for ring in rings)
    if net_area <= 0:
        raise ValueError("penfill holes cover the polygon")
    extended = bool(rings) or passes == 2

    def one_pass(pass_angle):
        theta = math.radians(pass_angle)
        direction = (math.cos(theta), math.sin(theta))
        normal = (-direction[1], direction[0])

        def proj(pt, vec):
            return pt[0] * vec[0] + pt[1] * vec[1]

        offsets = [proj(pt, normal) for pt in pts]
        segs, lines = [], 0
        c = math.ceil(min(offsets) / spacing) * spacing
        while c <= max(offsets) + 1e-9:
            hits = []
            for ring in [pts] + rings:
                for i in range(len(ring)):
                    a, b = ring[i], ring[(i + 1) % len(ring)]
                    ca, cb = proj(a, normal), proj(b, normal)
                    if (ca <= c < cb) or (cb <= c < ca):
                        t = (c - ca) / (cb - ca)
                        hits.append((a[0] + t * (b[0] - a[0]),
                                     a[1] + t * (b[1] - a[1])))
            hits.sort(key=lambda q: proj(q, direction))
            line = [(hits[i], hits[i + 1])
                    for i in range(0, len(hits) - 1, 2)
                    if math.dist(hits[i], hits[i + 1]) > 1e-6]
            if line:
                if lines % 2 == 1:
                    line = [(b, a) for a, b in reversed(line)]
                segs.extend(line)
                lines += 1
            c += spacing
        return segs, lines

    segments, line_count = one_pass(angle)
    pass_counts = [len(segments)]
    if passes == 2:
        second, second_lines = one_pass((angle + 90.0) % 180.0)
        segments = segments + second
        line_count += second_lines
        pass_counts.append(len(second))
    rounded = [[[round(x, 4), round(y, 4)] for x, y in seg]
               for seg in segments]
    total = sum(math.dist(a, b) for a, b in segments)
    travel = sum(math.dist(segments[i][1], segments[i + 1][0])
                 for i in range(len(segments) - 1))
    canonical_obj = {
        "polygon": [[round(x, 4), round(y, 4)] for x, y in pts],
        "spacing": spacing, "angle_deg": angle,
        "stroke_width": stroke, "segments": rounded}
    if extended:
        canonical_obj["holes"] = [
            [[round(x, 4), round(y, 4)] for x, y in ring]
            for ring in rings]
        canonical_obj["passes"] = passes
        canonical_obj["pass_segment_counts"] = pass_counts
    canonical = json.dumps(
        canonical_obj, sort_keys=True, separators=(",", ":"))
    result = {"status": "completed",
              "polygon": [[x, y] for x, y in pts],
              "spacing": spacing, "angle_deg": angle,
              "stroke_width": stroke}
    if extended:
        result["holes"] = [[[x, y] for x, y in ring]
                           for ring in rings]
        result["passes"] = passes
        result["pass_segment_counts"] = pass_counts
    result.update({
        "segments": rounded,
        "segment_count": len(rounded),
        "line_count": line_count,
        "total_length": round(total, 4),
        "pen_up_travel": round(travel, 4),
        "area": round(net_area, 4),
        "ink_coverage": round(
            min(1.0, total * stroke / net_area), 4),
        "sha256": hashlib.sha256(
            canonical.encode("utf-8")).hexdigest()})
    return result

def _findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("penfill-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    try:
        pts = _points(source.get("polygon"))
    except (TypeError, ValueError):
        pts = []
    area = _area(pts) if len(pts) >= 3 else 0.0
    if len(pts) < 3 or area < MIN_AREA or _self_intersects(pts):
        add("penfill-geometry-bad", "error",
            "polygon has <3 points, area <100, or "
            "self-intersecting outline",
            "declare one simple closed outline", "geometry")
        complete = False
    holes_raw = source.get("holes") or []
    holes, holes_bad = [], False
    if holes_raw:
        try:
            if len(pts) < 3:
                raise ValueError("no outline for holes")
            holes = _validate_holes(pts, holes_raw)
        except (TypeError, ValueError) as exc:
            holes, holes_bad = [], True
            add("penfill-holes-bad", "error",
                "hole geometry invalid: %s" % (exc,),
                "holes simple, inside the outline, "
                "non-overlapping", "geometry")
            complete = False
    net_area = area - sum(_area(ring) for ring in holes)
    spacing = source.get("spacing", 14.0)
    angle = source.get("angle_deg", 35.0)
    stroke = source.get("stroke_width", 3.0)
    passes = source.get("passes", 1)
    params_ok = (
        isinstance(spacing, (int, float))
        and not isinstance(spacing, bool)
        and SPACING_RANGE[0] <= spacing <= SPACING_RANGE[1]
        and isinstance(angle, (int, float))
        and not isinstance(angle, bool)
        and isinstance(stroke, (int, float))
        and not isinstance(stroke, bool)
        and STROKE_RANGE[0] <= stroke <= STROKE_RANGE[1]
        and not isinstance(passes, bool)
        and passes in (1, 2))
    if not params_ok:
        add("penfill-params-bad", "error",
            "spacing/angle/stroke/passes out of range",
            "spacing 2..200, stroke 0.5..50, passes 1 or 2",
            "params")
        complete = False
    expected = None
    if params_ok and not holes_bad and len(pts) >= 3 \
            and area > 0:
        try:
            expected = penfill_hatch(
                pts, spacing, angle, stroke,
                holes=holes, passes=passes)
        except ValueError:
            expected = None
    segments = measured.get("segments")
    segments = segments if isinstance(segments, list) else []
    if expected is None or segments != expected["segments"] \
            or not segments:
        add("penfill-segments-bad", "error",
            "segments empty or not the clipped hatch of "
            "the declared polygon/params",
            "ship penfill_hatch(...) verbatim", "segments")
        complete = False
    def seg_contained(seg):
        if not (isinstance(seg, (list, tuple))
                and len(seg) == 2):
            return False
        try:
            probes = (seg[0], seg[1],
                      ((seg[0][0] + seg[1][0]) / 2.0,
                       (seg[0][1] + seg[1][1]) / 2.0))
        except (TypeError, IndexError):
            return False
        return all(
            _inside(probe, pts)
            and not any(_strictly_inside(probe, ring)
                        for ring in holes)
            for probe in probes)

    contained = bool(segments) and len(pts) >= 3 and all(
        seg_contained(seg) for seg in segments)
    if not contained:
        add("penfill-containment-bad", "error",
            "a stroke endpoint/midpoint lies outside "
            "the polygon or inside a hole",
            "clip every stroke to the outline and holes",
            "containment")
        complete = False
    length = 0.0
    for seg in segments:
        try:
            length += math.dist(seg[0], seg[1])
        except (TypeError, ValueError, IndexError):
            pass
    ink = (length * float(stroke) / net_area
           if net_area > 0 and isinstance(stroke, (int, float))
           and not isinstance(stroke, bool) else 1.0)
    if ink > PENFILL_INK_MAX or ink < PENFILL_INK_MIN:
        add("penfill-ink-bad", "error",
            "ink coverage %.3f is not a hatch (%.2f..%.2f)"
            % (ink, PENFILL_INK_MIN, PENFILL_INK_MAX),
            "widen spacing or thin the stroke", "output")
        complete = False
    elif ink > PENFILL_INK_WARN:
        add("penfill-ink-dense", "warning",
            "ink coverage %.1f%% reads near-solid"
            % (100.0 * ink),
            "check the hatch still reads as strokes",
            "output")
    if expected is None \
            or measured.get("sha256") != expected["sha256"]:
        add("penfill-sha-mismatch", "error",
            "sha256 does not pin the hatch",
            "pin the exact hatch shipped", "output")
        complete = False
    status = measured.get("status")
    if status not in PENFILL_STATUSES:
        add("penfill-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("penfill-output-failed", "error",
            "the hatch job failed",
            "fix the job before shipping", "output")
    facts = {"segment_count": len(segments),
             "line_count": measured.get("line_count"),
             "total_length": round(length, 4),
             "pen_up_travel": measured.get("pen_up_travel"),
             "area": round(net_area, 4),
             "ink_coverage": round(min(1.0, ink), 4),
             "sha256": measured.get("sha256")}
    if holes or passes == 2:
        facts["hole_count"] = len(holes)
        facts["passes"] = passes
        facts["pass_segment_counts"] = (
            expected["pass_segment_counts"]
            if expected is not None
            else measured.get("pass_segment_counts"))
    errors = sum(1 for f in findings if f["severity"] == "error")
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
                "code": "penfill-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "penfill-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("penfill bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for entry in bundle.get("accepted", []) or []:
        entry = entry if isinstance(entry, dict) else {}
        accepted.append({"code": entry.get("code"),
                         "reason": entry.get("reason")})
    measured = dict(bundle.get("measured") or {})
    normalised_source = {
        "polygon": source.get("polygon"),
        "spacing": source.get("spacing", 14.0),
        "angle_deg": source.get("angle_deg", 35.0),
        "stroke_width": source.get("stroke_width", 3.0)}
    # الثقوب/التمريرات تُحمل فقط عند إعلانها، فتبقى شكل
    # خطط الحزم القديمة حرفيًا.
    if source.get("holes"):
        normalised_source["holes"] = source.get("holes")
    if "passes" in source:
        normalised_source["passes"] = source.get("passes")
    return {"film": {"name": film.get("name")},
            "source": normalised_source,
            "measured": measured, "accepted": accepted}


def penfill_plan(bundle):
    """خطط لبوابة تعبئة القلم.

    ``bundle`` هو {film{name}, source{polygon, spacing,
    angle_deg, stroke_width, holes?, passes?}, measured: ناتج
    penfill_hatch, accepted[]}. ``penfill_ready`` يحتاج
    صفر أخطاء واكتمالًا وتحققًا (إعلان وهندسة ومعاملات
    ومقاطع مقصوصة محتواة وحبر معقول وهاش مثبّت).
    """
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "penfill", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "penfill_ready": errors == 0 and complete and verified,
        "complete": complete,
        "penfill_verified": verified,
        "facts": facts})
    return normalised


def penfill_check(plan):
    """تحقق من قاموس penfill_plan؛ النتائج تُشتق من جديد."""
    if not isinstance(plan, dict) or plan.get("kind") != "penfill":
        raise ValueError("not a penfill_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "penfill_ready": errors == 0 and complete and verified,
            "complete": complete,
            "penfill_verified": verified, "facts": facts,
            "coverage": penfill_coverage()}


def penfill_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل تظليل واحد."""
    result = penfill_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = penfill_text(plan)
    return result


def penfill_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = penfill_check(plan)
    lines = ["penfill: %d error(s), %d warning(s), "
             "penfill_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["penfill_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"], finding["message"]))
    return "\n".join(lines)


def penfill_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة."""
    pipeline = [
        ("declared", "covered", "الفيلم والمضلع مُعلنان"),
        ("geometry", "covered",
         "مضلع بسيط وثقوب داخلية بلا تداخل"),
        ("params", "covered", "المسافة والزاوية والسمك في المدى"),
        ("segments", "covered", "قصّ زوجي-فردي وذهاب وإياب"),
        ("containment", "covered",
         "الأطراف والمنتصفات داخل الشكل وخارج الثقوب"),
        ("output", "covered", "حبر معقول وهاش التظليل مثبّت"),
        ("crosshatch", "covered",
         "ثقوب مستبعدة وتمريرة تقاطع عند +90°"),
    ]
    return {"total": len(PENFILL_GUARANTEES),
            "enforced": len(PENFILL_GUARANTEES),
            "guarantees": [g[0] for g in PENFILL_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {polygon, spacing?, angle_deg?,
    stroke_width?, holes?, passes?, film, source?}
    فيُظلَّل هنا فعلًا
    (mode: "hatch")؛ بلا قياس وبلا مضلع تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("penfill needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        source = bundle.get("source") \
            if isinstance(bundle.get("source"), dict) else {}
        polygon = bundle.get("polygon", source.get("polygon"))
        if not polygon:
            raise ValueError(
                "penfill needs measured, or polygon")
        spacing = bundle.get("spacing",
                             source.get("spacing", 14.0))
        angle = bundle.get("angle_deg",
                           source.get("angle_deg", 35.0))
        stroke = bundle.get("stroke_width",
                            source.get("stroke_width", 3.0))
        holes = bundle.get("holes", source.get("holes", ()))
        passes = bundle.get("passes", source.get("passes", 1))
        bundle["measured"] = penfill_hatch(
            polygon, spacing, angle, stroke,
            holes=holes, passes=passes)
        bundle["source"] = dict(
            source, polygon=polygon, spacing=spacing,
            angle_deg=angle, stroke_width=stroke)
        if holes:
            bundle["source"]["holes"] = holes
        if "passes" in bundle or "passes" in source:
            bundle["source"]["passes"] = passes
        mode = "hatch"
    report = penfill_report(penfill_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "hatch":
        report["segments"] = bundle["measured"]["segments"]
        report["hatch"] = bundle["measured"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تعبئة القلم بالتظليل: املأ شكلًا مرسومًا "
        "(معطف، وشاح، سماء) بخطوط تظليل متوازية مقصوصة "
        "على مضلعه باقتران زوجي-فردي فلا يعبر خط ثلمة، "
        "مرتبة ذهابًا وإيابًا فلا يكاد القلم يُرفع، بقياس "
        "الطول وتنقّل القلم المرفوع وتغطية الحبر وهاش "
        "مثبّت؛ ثقوب اختيارية داخل الشكل تُستبعد من "
        "التظليل بمساحة صافية، وتمريرة ثانية متقاطعة عند "
        "+90° لظل أعمق — بخلاف تعبئة visual.svg المسطحة "
        "وطبقة fill في whiteboard_paint، هذه خطوط قلم "
        "حقيقية محكومة الاحتواء والكثافة قبل الرسم",
        "film{name}, source{polygon, spacing, angle_deg, "
        "stroke_width, holes?, passes?}, measured? | "
        "polygon + spacing? + angle_deg? + stroke_width? + "
        "holes? + passes?, accepted?"),
}
