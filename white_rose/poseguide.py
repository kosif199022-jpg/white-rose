"""بوابة دليل الوضعية (film.poseguide).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``pose-guide`` في القلم الحي: هيكل مفاصل مسمّاة
بإحداثيات لوحة مطبَّعة يرسم الفنان فوقه، وعظام،
وقياس تناسب بوحدات الرأس مقابل أسلوب مُعلن
(تشيبي/طفل/واقعي/بطولي)، وتناظر يسار/يمين لكل زوج
أطراف، وتوازن الحوض فوق منتصف الكاحلين، وزوايا
مفاصل، وعلامات تقصير منظور (foreshortening) وطيّ،
وتراكب دليل مولَّد (شبكة وحدات رأس وخطوط مركز وأرض
وأفق) PNG وSVG. القياس والرسم حقيقيان هنا؛ مضيف
الاستوديو يبقى خارج الوردة. فكرة نموذج رسم مدروسة
منها (MIT حسب الإدراج كما دوّنها القلم؛ المضيف نفسه
غير مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ أو
مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.brushstudio`` يرسم بمكتبة فرش، و``film.paintback``
يعيد الصورة بعد كل أداة، و``rig.*`` يحلّ هياكل
حركية؛ هذه وحدها تقيس وضعية ثابتة بوحدات الرأس
مقابل أسلوب مُعلن وتحكم على تناظرها وتوازنها
وزواياها وتراكب دليلها قبل الشحن.

- :func:`poseguide_compile` قياس الوضعية وسجلها.
- :func:`poseguide_svg_text` تراكب الدليل SVG.
- :func:`poseguide_png_bytes` ورقة اتصال بالتراكب
  والقياسات.
- البوابة ``poseguide_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, canvas, joints,
  style, bones, ground_y, horizon_y, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف الاستوديو يبقى خارجًا؛ البوابة تحكم
على الهيكل المقيس وتراكبه، لا ترسم الشخصية نفسها
ولا تقدّم واجهة رسم.
"""

import hashlib
import io
import json
import math

CAPABILITY = "film.poseguide"

POSEGUIDE_GUARANTEES = (
    ("declared", "film and licence declared; studio "
     "host stays outside the Pen"),
    ("skeleton", "every required joint present inside "
     "the canvas; bones name real joints, degenerate "
     "head or zero-length bone refused"),
    ("proportions", "head unit measured from head_top "
     "to chin; total height in head units judged "
     "against the declared style range"),
    ("symmetry-balance", "left/right limb lengths "
     "compared pair by pair; pelvis offset from the "
     "ankle midpoint measured in head units"),
    ("angles-foreshorten", "elbow/knee/shoulder/hip "
     "angles computed from the joints; segments far "
     "shorter than their proportion band are flagged "
     "foreshortened, never silently accepted"),
    ("guide-overlay", "head-unit grid, centre, ground "
     "and horizon lines generated as real PNG and SVG "
     "from the measured joints"),
)
POSEGUIDE_STATUSES = ("completed", "failed")
POSEGUIDE_MAX_JOINTS = 64
POSEGUIDE_MAX_BONES = 128

_STYLE_RANGES = {
    "chibi": (1.8, 3.5),
    "child": (3.8, 6.0),
    "realistic": (6.8, 8.2),
    "heroic": (8.0, 9.5),
}
_REQUIRED_JOINTS = (
    "head_top", "chin", "neck", "chest", "pelvis",
    "shoulder_l", "shoulder_r", "elbow_l", "elbow_r",
    "wrist_l", "wrist_r", "hip_l", "hip_r",
    "knee_l", "knee_r", "ankle_l", "ankle_r",
)
_DEFAULT_BONES = (
    ("head_top", "chin"), ("chin", "neck"),
    ("neck", "chest"), ("chest", "pelvis"),
    ("neck", "shoulder_l"), ("neck", "shoulder_r"),
    ("shoulder_l", "elbow_l"), ("elbow_l", "wrist_l"),
    ("shoulder_r", "elbow_r"), ("elbow_r", "wrist_r"),
    ("pelvis", "hip_l"), ("pelvis", "hip_r"),
    ("hip_l", "knee_l"), ("knee_l", "ankle_l"),
    ("hip_r", "knee_r"), ("knee_r", "ankle_r"),
)
# name -> (left pair, right pair, band low, band high)
_LIMB_SEGMENTS = {
    "upper_arm": (("shoulder_l", "elbow_l"),
                  ("shoulder_r", "elbow_r"), 0.8, 1.5),
    "forearm": (("elbow_l", "wrist_l"),
                ("elbow_r", "wrist_r"), 0.7, 1.4),
    "thigh": (("hip_l", "knee_l"),
              ("hip_r", "knee_r"), 1.2, 2.1),
    "shin": (("knee_l", "ankle_l"),
             ("knee_r", "ankle_r"), 1.2, 2.1),
}
# angle name -> (a, vertex, c)
_JOINT_ANGLES = {
    "elbow_l": ("shoulder_l", "elbow_l", "wrist_l"),
    "elbow_r": ("shoulder_r", "elbow_r", "wrist_r"),
    "knee_l": ("hip_l", "knee_l", "ankle_l"),
    "knee_r": ("hip_r", "knee_r", "ankle_r"),
    "shoulder_l": ("neck", "shoulder_l", "elbow_l"),
    "shoulder_r": ("neck", "shoulder_r", "elbow_r"),
    "hip_l": ("pelvis", "hip_l", "knee_l"),
    "hip_r": ("pelvis", "hip_r", "knee_r"),
}
_FACT_KEYS = ("style", "joint_count", "bone_count",
              "height_head_units", "max_asymmetry",
              "balance_offset_head_units",
              "foreshortened", "sha256")


def _bounded_number(value, where, lo, hi):
    """A finite JSON number inside [lo, hi], as float.

    Booleans are not measurements; the error wording is
    part of the gate contract."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % where)
    out = float(value)
    if not math.isfinite(out) or not lo <= out <= hi:
        raise ValueError("%s %r outside %s..%s"
                         % (where, value, lo, hi))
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


def _joint_points(raw):
    if not isinstance(raw, dict) or not raw \
            or len(raw) > POSEGUIDE_MAX_JOINTS:
        raise ValueError(
            "joints must be a dict of 1..%d entries"
            % POSEGUIDE_MAX_JOINTS)
    points = {}
    for name, pt in raw.items():
        if not isinstance(name, str) or not name.strip() \
                or not isinstance(pt, (list, tuple)) \
                or len(pt) != 2:
            raise ValueError("joint %r must be [x, y]"
                             % (name,))
        points[name] = (
            _bounded_number(pt[0], "joint %s x" % name,
                            0.0, 1.0),
            _bounded_number(pt[1], "joint %s y" % name,
                            0.0, 1.0))
    missing = [n for n in _REQUIRED_JOINTS
               if n not in points]
    if missing:
        raise ValueError("missing required joints: %s"
                         % ", ".join(missing))
    return points


def _bone_pairs(raw, points):
    if raw is None:
        return [list(pair) for pair in _DEFAULT_BONES]
    if not isinstance(raw, (list, tuple)) or not raw \
            or len(raw) > POSEGUIDE_MAX_BONES:
        raise ValueError("bones must be a list of "
                         "1..%d pairs"
                         % POSEGUIDE_MAX_BONES)
    pairs = []
    for bone in raw:
        if not isinstance(bone, (list, tuple)) \
                or len(bone) != 2 \
                or bone[0] not in points \
                or bone[1] not in points \
                or bone[0] == bone[1]:
            raise ValueError(
                "bone %r must name two distinct joints"
                % (bone,))
        pairs.append([bone[0], bone[1]])
    return pairs


def _pixel_length(points, a, b, width, height):
    ax, ay = points[a]
    bx, by = points[b]
    return (((ax - bx) * width) ** 2
            + ((ay - by) * height) ** 2) ** 0.5


def _vertex_angle(points, a, vertex, c, width, height):
    def px(name):
        return (points[name][0] * width,
                points[name][1] * height)
    ax, ay = px(a)
    bx, by = px(vertex)
    cx, cy = px(c)
    v1 = (ax - bx, ay - by)
    v2 = (cx - bx, cy - by)
    n1 = (v1[0] ** 2 + v1[1] ** 2) ** 0.5
    n2 = (v2[0] ** 2 + v2[1] ** 2) ** 0.5
    if n1 <= 0 or n2 <= 0:
        raise ValueError("degenerate angle at %s" % vertex)
    cosine = max(-1.0, min(1.0,
                           (v1[0] * v2[0]
                            + v1[1] * v2[1]) / (n1 * n2)))
    return round(math.degrees(math.acos(cosine)), 2)


def _digest(record):
    return hashlib.sha256(json.dumps(
        record, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()


def poseguide_compile(canvas, joints, style="realistic",
                      bones=None, ground_y=None,
                      horizon_y=None):
    """Measure a pose guide: head-unit proportions vs
    the declared style, limb symmetry, balance over the
    feet, joint angles, foreshortening flags and the
    guide grid lines. Coordinates are normalised
    0..1; distances use real canvas pixels so aspect
    never distorts a measurement. Raises ValueError on
    missing/outside joints, unknown style or bones."""
    width, height = _canvas_size(canvas)
    points = _joint_points(joints)
    if style not in _STYLE_RANGES:
        raise ValueError(
            "style %r not one of %s"
            % (style, "|".join(sorted(_STYLE_RANGES))))
    bone_list = _bone_pairs(bones, points)
    ground = None if ground_y is None else \
        _bounded_number(ground_y, "ground_y", 0.0, 1.0)
    horizon = None if horizon_y is None else \
        _bounded_number(horizon_y, "horizon_y", 0.0, 1.0)

    head_px = _pixel_length(points, "head_top", "chin",
                            width, height)
    if head_px < 4.0:
        raise ValueError("head unit is degenerate "
                         "(%.2f px)" % head_px)
    for a, b in bone_list:
        if _pixel_length(points, a, b, width, height) < 1.0:
            raise ValueError("bone %s-%s is degenerate"
                             % (a, b))

    ankle_y = max(points["ankle_l"][1],
                  points["ankle_r"][1])
    height_px = (ankle_y - points["head_top"][1]) * height
    if height_px <= 0:
        raise ValueError("ankles must sit below head_top")
    head_units = round(height_px / head_px, 4)
    style_lo, style_hi = _STYLE_RANGES[style]

    segments = {}
    asymmetry = {}
    foreshortened = []
    for name, (left, right, seg_lo, seg_hi) \
            in _LIMB_SEGMENTS.items():
        left_px = _pixel_length(points, left[0], left[1],
                                width, height)
        right_px = _pixel_length(points, right[0], right[1],
                                 width, height)
        segments[name] = {
            "left_head_units": round(left_px / head_px, 4),
            "right_head_units": round(right_px / head_px, 4),
            "band": [seg_lo, seg_hi]}
        longest = max(left_px, right_px)
        asymmetry[name] = round(
            abs(left_px - right_px) / longest, 4) \
            if longest > 0 else 0.0
        for side, length in (("l", left_px),
                             ("r", right_px)):
            if length / head_px < seg_lo * 0.55:
                foreshortened.append("%s_%s" % (name, side))

    angles = {name: _vertex_angle(points, a, vertex, c,
                                  width, height)
              for name, (a, vertex, c)
              in _JOINT_ANGLES.items()}
    ankle_mid_x = (points["ankle_l"][0]
                   + points["ankle_r"][0]) / 2.0
    balance = round(abs(points["pelvis"][0] - ankle_mid_x)
                    * width / head_px, 4)

    grid = []
    step = head_px / height
    y = points["head_top"][1]
    index = 0
    while y <= 1.0 and index <= 20:
        grid.append({"head_index": index, "y": round(y, 6)})
        y += step
        index += 1

    record = {
        "width": width, "height": height, "style": style,
        "style_range": [style_lo, style_hi],
        "joint_count": len(points),
        "joints": {k: [round(v[0], 6), round(v[1], 6)]
                   for k, v in sorted(points.items())},
        "bones": bone_list,
        "bone_count": len(bone_list),
        "head_unit_px": round(head_px, 4),
        "height_head_units": head_units,
        "proportion_ok": style_lo <= head_units <= style_hi,
        "segments": segments,
        "asymmetry": asymmetry,
        "max_asymmetry": max(asymmetry.values()),
        "angles_deg": angles,
        "folded_joints": sorted(
            k for k, v in angles.items() if v < 25.0),
        "foreshortened": sorted(foreshortened),
        "balance_offset_head_units": balance,
        "ankle_mid_x": round(ankle_mid_x, 6),
        "ground_y": ground, "horizon_y": horizon,
        "ground_gap": None if ground is None else
        round(abs(ground - ankle_y), 6),
        "grid_lines": grid}
    record["sha256"] = _digest(record)
    return record


def poseguide_svg_text(canvas, joints, style="realistic",
                       bones=None, ground_y=None,
                       horizon_y=None):
    """Guide overlay as SVG: head-unit grid, centre,
    ground/horizon, bones and joint dots."""
    req = poseguide_compile(
        canvas, joints, style=style, bones=bones,
        ground_y=ground_y, horizon_y=horizon_y)
    width, height = req["width"], req["height"]
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d" '
             'viewBox="0 0 %d %d">'
             % (width, height, width, height),
             '<rect width="100%" height="100%" '
             'fill="#101018"/>']
    for line in req["grid_lines"]:
        y = line["y"] * height
        lines.append(
            '<line x1="0" y1="%.2f" x2="%d" y2="%.2f" '
            'stroke="#335" stroke-width="1"/>'
            % (y, width, y))
        lines.append(
            '<text x="6" y="%.2f" fill="#88a" '
            'font-size="14">%d</text>'
            % (y + 14, line["head_index"]))
    centre_x = req["joints"]["pelvis"][0] * width
    lines.append(
        '<line x1="%.2f" y1="0" x2="%.2f" y2="%d" '
        'stroke="#553" stroke-dasharray="6 4"/>'
        % (centre_x, centre_x, height))
    for key, colour in (("ground_y", "#4c4"),
                        ("horizon_y", "#cc4")):
        if req[key] is not None:
            y = req[key] * height
            lines.append(
                '<line x1="0" y1="%.2f" x2="%d" '
                'y2="%.2f" stroke="%s" '
                'stroke-width="2"/>' % (y, width, y, colour))
    for a, b in req["bones"]:
        ax, ay = req["joints"][a]
        bx, by = req["joints"][b]
        lines.append(
            '<line x1="%.2f" y1="%.2f" x2="%.2f" '
            'y2="%.2f" stroke="#eee" '
            'stroke-width="3"/>'
            % (ax * width, ay * height,
               bx * width, by * height))
    for name, (x, y) in req["joints"].items():
        lines.append(
            '<circle cx="%.2f" cy="%.2f" r="5" '
            'fill="#f66"><title>%s</title></circle>'
            % (x * width, y * height, name))
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def poseguide_png_bytes(canvas, joints, style="realistic",
                        bones=None, ground_y=None,
                        horizon_y=None):
    """Contact sheet: guide overlay left, measured
    proportions/angles right."""
    from PIL import Image, ImageDraw
    req = poseguide_compile(
        canvas, joints, style=style, bones=bones,
        ground_y=ground_y, horizon_y=horizon_y)
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    ox, oy, gw, gh = 40, 30, 300, 460

    def px(pt):
        return (ox + pt[0] * gw, oy + pt[1] * gh)

    draw.rectangle([ox, oy, ox + gw, oy + gh],
                   outline=(90, 90, 110))
    for line in req["grid_lines"]:
        y = oy + line["y"] * gh
        draw.line([ox, y, ox + gw, y], fill=(50, 50, 80))
        draw.text((ox + 4, y + 2),
                  str(line["head_index"]),
                  fill=(130, 130, 170))
    for key, colour in (("ground_y", (80, 200, 80)),
                        ("horizon_y", (200, 200, 80))):
        if req[key] is not None:
            y = oy + req[key] * gh
            draw.line([ox, y, ox + gw, y],
                      fill=colour, width=2)
    for a, b in req["bones"]:
        draw.line([px(req["joints"][a]),
                   px(req["joints"][b])],
                  fill=(235, 235, 235), width=3)
    for name, pt in req["joints"].items():
        x, y = px(pt)
        draw.ellipse([x - 4, y - 4, x + 4, y + 4],
                     fill=(255, 90, 90))
    rows = [
        "style %s  height %.2f heads (range %.1f-%.1f)"
        % (req["style"], req["height_head_units"],
           req["style_range"][0], req["style_range"][1]),
        "max asymmetry %.3f" % req["max_asymmetry"],
        "balance offset %.3f heads"
        % req["balance_offset_head_units"],
        "foreshortened: %s"
        % (", ".join(req["foreshortened"]) or "none"),
        "folded: %s"
        % (", ".join(req["folded_joints"]) or "none"),
        ""]
    for name, seg in sorted(req["segments"].items()):
        rows.append("%s L %.2f  R %.2f heads"
                    % (name, seg["left_head_units"],
                       seg["right_head_units"]))
    rows.append("")
    for name, ang in sorted(req["angles_deg"].items()):
        rows.append("%s %.1f deg" % (name, ang))
    for i, row in enumerate(rows):
        draw.text((400, 40 + i * 22), row,
                  fill=(200, 200, 215))
    draw.text((40, 505),
              "poseguide: %d joints, %d bones, "
              "%.2f heads sha %s"
              % (req["joint_count"], req["bone_count"],
                 req["height_head_units"],
                 req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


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
        add("poseguide-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(bundle.get("licence") or "") \
        .strip().lower()
    if licence != "mit":
        add("poseguide-licence", "error",
            "licence %r is not the declared MIT"
            % (bundle.get("licence"),),
            "declare the model licence; the studio host "
            "stays outside")

    rendered = bundle.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = poseguide_compile(
            bundle.get("canvas"), bundle.get("joints"),
            style=bundle.get("style") or "realistic",
            bones=bundle.get("bones"),
            ground_y=bundle.get("ground_y"),
            horizon_y=bundle.get("horizon_y"))
    except (ValueError, TypeError) as exc:
        add("poseguide-invalid-input", "error", str(exc),
            "declare every required joint inside the "
            "canvas", "skeleton")
        proof = None

    if proof is not None:
        facts = {k: proof[k] for k in _FACT_KEYS}
        if not proof["proportion_ok"]:
            add("poseguide-proportion", "error",
                "height %.2f head units outside %s "
                "range %.1f-%.1f"
                % (proof["height_head_units"],
                   proof["style"],
                   proof["style_range"][0],
                   proof["style_range"][1]),
                "fix the pose or declare the style it "
                "really is", "proportions")
        if proof["max_asymmetry"] > 0.30:
            add("poseguide-asymmetry", "error",
                "limb asymmetry %.0f%% reads as a "
                "drawing error, not a pose"
                % (proof["max_asymmetry"] * 100),
                "match the limb pair or declare the "
                "foreshortening", "symmetry-balance")
        elif proof["max_asymmetry"] > 0.12:
            add("poseguide-asymmetry", "warning",
                "limb asymmetry %.0f%%"
                % (proof["max_asymmetry"] * 100),
                "check the shorter limb",
                "symmetry-balance")
        if proof["balance_offset_head_units"] > 0.35:
            add("poseguide-balance", "error",
                "pelvis %.2f head units off the ankle "
                "midpoint; the figure falls"
                % proof["balance_offset_head_units"],
                "move the pelvis over the feet or show "
                "the motion", "symmetry-balance")
        elif proof["balance_offset_head_units"] > 0.15:
            add("poseguide-balance", "warning",
                "pelvis %.2f head units off balance"
                % proof["balance_offset_head_units"],
                "check the weight shift",
                "symmetry-balance")
        if proof["ground_y"] is None:
            add("poseguide-no-ground", "warning",
                "no ground line; feet float",
                "declare ground_y at the ankles",
                "guide-overlay")
        elif proof["ground_gap"] > 0.05:
            add("poseguide-ground-gap", "warning",
                "ground line %.3f from the ankles"
                % proof["ground_gap"],
                "align ground_y with the feet",
                "guide-overlay")
        if proof["foreshortened"]:
            add("poseguide-foreshortened", "warning",
                "foreshortened segments: %s"
                % ", ".join(proof["foreshortened"]),
                "confirm the limb points at camera",
                "angles-foreshorten")
        if proof["folded_joints"]:
            add("poseguide-folded", "warning",
                "folded joints under 25 deg: %s"
                % ", ".join(proof["folded_joints"]),
                "confirm the fold is intended",
                "angles-foreshorten")
        if complete:
            if rendered != proof:
                add("poseguide-rendered-mismatch", "error",
                    "rendered guide differs from "
                    "poseguide_compile output",
                    "ship poseguide_compile(...) verbatim",
                    "skeleton")
            else:
                verified = True

    status = bundle.get("status", "completed")
    if status not in POSEGUIDE_STATUSES:
        add("poseguide-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("poseguide-output-failed", "error",
            "pose guide marked failed",
            "re-pose; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "poseguide-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "poseguide-accept-unknown-code",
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
        raise ValueError("poseguide bundle must be a dict")
    return {"film": bundle.get("film"),
            "licence": bundle.get("licence"),
            "canvas": bundle.get("canvas"),
            "joints": bundle.get("joints"),
            "style": bundle.get("style") or "realistic",
            "bones": bundle.get("bones"),
            "ground_y": bundle.get("ground_y"),
            "horizon_y": bundle.get("horizon_y"),
            "rendered": bundle.get("rendered"),
            "status": bundle.get("status", "completed"),
            "accepted": bundle.get("accepted") or []}


def _counts(findings):
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return errors, warnings


def poseguide_plan(bundle):
    """Plan the pose-guide gate. ``bundle`` is {"film":
    {"name"}, "licence", "canvas", "joints", "style",
    "bones", "ground_y", "horizon_y", "rendered":
    <poseguide_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors, warnings = _counts(findings)
    normalised.update({
        "kind": "poseguide", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "poseguide_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "poseguide_verified": verified,
        "facts": facts})
    return normalised


def poseguide_check(plan):
    """Validate a :func:`poseguide_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "poseguide":
        raise ValueError("not a poseguide_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "poseguide_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "poseguide_verified": verified,
            "facts": facts,
            "coverage": poseguide_coverage()}


def poseguide_report(plan):
    """Gate result + per-code counts for one job."""
    result = poseguide_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = poseguide_text(plan)
    return result


def poseguide_text(plan):
    """One-line summary + one line per finding."""
    result = poseguide_check(plan)
    lines = ["poseguide: %d error(s), %d warning(s), "
             "poseguide_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["poseguide_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def poseguide_coverage():
    """The six poseguide guarantees, all enforced, plus
    honest pipeline coverage: the guide measures the
    skeleton, proportions, symmetry, balance and angles
    itself and generates the guide overlay; the studio
    host stays outside."""
    return {"total": len(POSEGUIDE_GUARANTEES),
            "enforced": len(POSEGUIDE_GUARANTEES),
            "guarantees": [g[0]
                           for g in POSEGUIDE_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence"},
                {"stage": "skeleton",
                 "status": "covered",
                 "note": "required joints, bones, "
                         "degenerate refused"},
                {"stage": "proportions",
                 "status": "covered",
                 "note": "head units vs style range"},
                {"stage": "symmetry-balance",
                 "status": "covered",
                 "note": "limb pairs + pelvis offset"},
                {"stage": "angles-foreshorten",
                 "status": "covered",
                 "note": "joint angles, short segments "
                         "flagged"},
                {"stage": "guide-overlay",
                 "status": "covered",
                 "note": "grid/ground/horizon PNG+SVG"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, canvas, joints,
    ...} فيُقاس هنا (mode: "measure")؛ بلا مخرج وبلا
    مفاصل تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("poseguide needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("canvas") \
                or not bundle.get("joints"):
            raise ValueError(
                "poseguide needs rendered, or canvas + "
                "joints")
        bundle["rendered"] = poseguide_compile(
            bundle["canvas"], bundle["joints"],
            style=bundle.get("style") or "realistic",
            bones=bundle.get("bones"),
            ground_y=bundle.get("ground_y"),
            horizon_y=bundle.get("horizon_y"))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = poseguide_report(poseguide_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة دليل الوضعية: هيكل مفاصل مسمّاة "
        "بإحداثيات مطبَّعة وعظام تُقاس تناسباته "
        "بوحدات الرأس مقابل أسلوب مُعلن "
        "(تشيبي/طفل/واقعي/بطولي)، وتناظر أطراف "
        "يسار/يمين وتوازن حوض فوق الكاحلين وزوايا "
        "مفاصل وعلامات تقصير وطيّ، وتراكب دليل "
        "بشبكة وحدات رأس وخطوط أرض وأفق PNG وSVG "
        "— تحكم على الوضعية قبل الشحن",
        "film{name}, licence, canvas{width,height}, "
        "joints{}, style?, bones?, ground_y?, "
        "horizon_y?, rendered? | canvas + joints, "
        "accepted?"),
}
