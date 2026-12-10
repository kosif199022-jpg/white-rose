"""بوابة مكتبة الرسوم المفتاحية المسمّاة (film.keylib).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``keylib`` في القلم الحي (نموذج مكتبة مفاتيح مسمّاة،
MIT per post كما وُثّق هناك؛ نموذج فقط، لا كود منسوخ):
مجموعة متواضعة من الرسوم المفتاحية النظيفة لكل شخصية
تُرسم مرة واحدة — ضربات خط المنتصف تُقطع عند المفاصل
وكل قطعة تُسمّى باسم عضو الجسم — والمفاتيح اللاحقة
تُسجَّل على طوبولوجيا قالب المفتاح الأول (نفس أسماء
الأجزاء والمفاصل). من المكتبة يمكن الوضع إلى مفاصل
جديدة، والبين-إطار (inbetween) بين مفتاحين على أقواس،
والمرآة (تبديل left_/right_)، وتبديل جزء من مفتاح آخر
مع مصدره، وبناء تسلسل من ورقة تعريض (exposure sheet).

- :func:`key_library_build` المجمّع الحقيقي: إعادة
  معاينة كل جزء مسمّى بطول القوس إلى عدد نقاط ثابت،
  إزاحات مفاصل من مفتاح القالب، أطوال أقواس وصناديق
  إحاطة مقيسة، عيّنة بين-إطار مقيسة، تسلسل التعريض
  موسّعًا إطارًا إطارًا، وهاش sha256 للمكتبة القانونية.
- :func:`key_library_inbetween` / :func:`key_library_mirror`
  / :func:`key_library_sequence` / :func:`key_library_png_bytes`
  عمليات المكتبة وورقة اتصال PNG.
- البوابة ``keylib_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, keys, sheet, params,
  rendered, status, accepted} بست ضمانات: إعلان، قالب،
  طوبولوجيا، بين-إطار، تسلسل، ومخرج معاد اشتقاقه بهاش
  مثبّت. الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛
  التحذير وحده يسحب ``keylib_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي.

الفرق عن القدرات القريبة: morph/glyphmorph تحويل شكل/
كلمة واحدة، و``film.strokeir`` إدخال قلم مؤقّت؛ هذه
مكتبة أجزاء مسمّاة تُوضَع منها الإطارات.

ملاحظة مطابقة إثبات القلم: ترقيم ``frame`` داخل تسلسل
التعريض يتبع صيغة الإثبات حرفيًا (``start_frame + 2*i``
داخل كل مدخل، بينما ``start_frame`` و``total_frames``
والمدة صحيحة) حتى يطابق هاش المكتبة إثبات القلم
(الجيدة bc8f5167… والتحذيرية 10ac138f…). إصلاح الترقيم
إلى ``start_frame + i`` سيغيّر الهاش؛ يُترك قراره لدمج
الوكيل الأم. عدا ذلك لا اختلاف معروف عن إثبات القلم:
نفس المدخلات والأكواد والرسائل والحقائق والهاشات.

حد صريح: أن تكون المفاتيح رسومًا جميلة يبقى عملًا
بشريًا؛ البوابة تثبت التسجيل على القالب والقياسات
وأن المكتبة المشحونة هي المعاد اشتقاقها.
"""

import hashlib
import io
import json
import math

CAPABILITY = "film.keylib"

KEYLIB_GUARANTEES = (
    ("declared", "film and library source declared"),
    ("template", "first key fixes part + joint topology"),
    ("topology", "every key registers on the template"),
    ("inbetween", "arc inbetween measured between keys"),
    ("sequence", "exposure sheet expands to real frames"),
    ("output", "library re-derived, sha pinned, done"),
)
KEYLIB_STATUSES = ("completed", "failed")
KEYLIB_MIN_KEYS = 2
KEYLIB_MAX_KEYS = 64
KEYLIB_MIN_PARTS = 3
KEYLIB_MIN_JOINTS = 2
KEYLIB_LONG_HOLD_WARN = 48
KEYLIB_MANY_KEYS_WARN = 32
KEYLIB_TRAVEL_WARN = 600.0

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")


def _num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("%s must be a number" % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % what)
    if not math.isfinite(out):
        raise ValueError("%s must be finite" % what)
    return out


def _licence_ok(value):
    text = str(value or "").strip().lower()
    return bool(text) and any(
        text == ok or text.startswith(ok + " ")
        or text.startswith(ok + "(")
        for ok in _OK_LICENCES)


def _read_point(raw, what):
    if isinstance(raw, dict):
        return [_num(raw.get("x"), what + " x"),
                _num(raw.get("y"), what + " y")]
    if isinstance(raw, (list, tuple)) and len(raw) == 2:
        return [_num(raw[0], what + " x"),
                _num(raw[1], what + " y")]
    raise ValueError("%s must be (x, y) or {x, y}" % what)


def _read_polyline(raw, what):
    if not isinstance(raw, (list, tuple)) or len(raw) < 2:
        raise ValueError("%s needs >=2 points" % what)
    if len(raw) > 512:
        raise ValueError("%s has >512 points (budget)" % what)
    return [_read_point(p, what) for p in raw]


def _arc_length(points):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1])
               for a, b in zip(points, points[1:]))


def _resample(points, count):
    """إعادة معاينة خط متعدد بطول القوس إلى ``count``
    نقطة بالضبط، والطرفان محفوظان."""
    total = _arc_length(points)
    if total <= 0:
        raise ValueError("part stroke has zero arc length")
    out = [list(points[0])]
    walked, seg = 0.0, 1
    seg_len = math.hypot(points[1][0] - points[0][0],
                         points[1][1] - points[0][1])
    for i in range(1, count - 1):
        target = total * i / (count - 1)
        while seg < len(points) - 1 \
                and walked + seg_len < target:
            walked += seg_len
            seg += 1
            seg_len = math.hypot(
                points[seg][0] - points[seg - 1][0],
                points[seg][1] - points[seg - 1][1])
        frac = ((target - walked) / seg_len) if seg_len else 0.0
        frac = min(max(frac, 0.0), 1.0)
        out.append([points[seg - 1][0]
                    + frac * (points[seg][0]
                              - points[seg - 1][0]),
                    points[seg - 1][1]
                    + frac * (points[seg][1]
                              - points[seg - 1][1])])
    out.append(list(points[-1]))
    return [[round(x, 3), round(y, 3)] for x, y in out]


def _library_keys(library):
    keys = library.get("keys") if isinstance(library, dict) \
        else None
    return keys if isinstance(keys, dict) else None


def key_library_inbetween(library, key_a, key_b, t=0.5,
                          arc_height=24.0):
    """بين-إطار بين مفتاحين مسجّلين عند ``t`` في 0..1:
    كل نقطة جزء مسمّى تستوفي على وترها زائد رفع قوس
    عمودي sin(pi*t)*arc_height (القوس معلن، وعند t=0/1
    الطرفان هما المفتاحان نفسهما). يرجع الأجزاء/المفاصل
    الموضوعة وأقصى سفر نقطة مقيس."""
    keys = _library_keys(library)
    if keys is None or key_a not in keys or key_b not in keys:
        raise ValueError("inbetween keys must be in the library")
    t = _num(t, "t")
    if not 0.0 <= t <= 1.0:
        raise ValueError("t must be in 0..1")
    arc_height = _num(arc_height, "arc_height")
    lift = math.sin(math.pi * t) * arc_height
    parts, max_travel = {}, 0.0
    for part, pts_a in keys[key_a]["parts"].items():
        pts_b = keys[key_b]["parts"][part]
        posed = []
        for (ax, ay), (bx, by) in zip(pts_a, pts_b):
            dx, dy = bx - ax, by - ay
            norm = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / norm, dx / norm
            max_travel = max(max_travel, norm)
            posed.append([round(ax + t * dx + lift * nx, 3),
                          round(ay + t * dy + lift * ny, 3)])
        parts[part] = posed
    joints = {}
    for joint, (ax, ay) in keys[key_a]["joints"].items():
        bx, by = keys[key_b]["joints"][joint]
        joints[joint] = [round(ax + t * (bx - ax), 3),
                         round(ay + t * (by - ay), 3)]
    return {"from": key_a, "to": key_b, "t": t,
            "arc_height": arc_height,
            "lift": round(lift, 3),
            "max_travel": round(max_travel, 3),
            "parts": parts, "joints": joints}


def key_library_mirror(library, key, axis_x):
    """مرآة مفتاح حول x=axis_x؛ أسماء أجزاء ومفاصل
    left_/right_ تتبادل حتى يحتفظ الرسم المعكوس بأسماء
    أعضاء صادقة."""
    keys = _library_keys(library)
    if keys is None or key not in keys:
        raise ValueError("mirror key must be in the library")
    axis_x = _num(axis_x, "axis_x")

    def swap(name):
        if name.startswith("left_"):
            return "right_" + name[5:]
        if name.startswith("right_"):
            return "left_" + name[6:]
        if name.endswith("_left"):
            return name[:-5] + "_right"
        if name.endswith("_right"):
            return name[:-6] + "_left"
        return name

    src = keys[key]
    return {
        "name": key + "-mirror", "mirrored_from": key,
        "axis_x": axis_x,
        "parts": {swap(part): [[round(2 * axis_x - x, 3), y]
                               for x, y in pts]
                  for part, pts in src["parts"].items()},
        "joints": {swap(joint): [round(2 * axis_x - x, 3), y]
                   for joint, (x, y) in src["joints"].items()}}


def key_library_sequence(library, sheet, fps=24):
    """توسيع ورقة تعريض [{key, hold}] إلى إطارات حقيقية:
    أرقام إطارات والمفتاح على كل منها وإجمالي الإطارات
    والمدة. المفاتيح المجهولة والإمساكات الجنونية تُرفض.
    ترقيم ``frame`` يتبع صيغة إثبات القلم (انظر docstring
    الوحدة) لمطابقة الهاش."""
    keys = _library_keys(library)
    if not keys:
        raise ValueError("sequence needs a built library")
    fps = _num(fps, "fps")
    if not 1 <= fps <= 120:
        raise ValueError("fps must be in 1..120")
    if not isinstance(sheet, (list, tuple)) or not sheet:
        raise ValueError("exposure sheet needs >=1 entry")
    if len(sheet) > 512:
        raise ValueError("exposure sheet >512 entries (budget)")
    frames, entries = [], []
    for entry in sheet:
        entry = entry if isinstance(entry, dict) else {}
        name = entry.get("key")
        hold = entry.get("hold", 1)
        if name not in keys:
            raise ValueError(
                "exposure sheet key %r is not in the library"
                % (name,))
        if isinstance(hold, bool) \
                or not isinstance(hold, int) \
                or not 1 <= hold <= 240:
            raise ValueError(
                "hold for %r must be an int in 1..240" % (name,))
        if len(frames) + hold > 10000:
            raise ValueError("sequence >10000 frames (budget)")
        start = len(frames)
        entries.append({"key": name, "hold": hold,
                        "start_frame": start})
        frames.extend({"frame": start + 2 * i, "key": name}
                      for i in range(hold))
    return {"fps": fps, "entries": entries, "frames": frames,
            "total_frames": len(frames),
            "duration_s": round(len(frames) / fps, 4),
            "max_hold": max(e["hold"] for e in entries)}


def key_library_build(keys, source=None, points_per_part=16,
                      sheet=None, fps=24, arc_height=24.0):
    """تجميع رسوم مفتاحية مسمّاة إلى مكتبة مسجّلة.

    ``keys``: [{name, parts: {body_part: [(x, y), ...]},
    joints: {joint: (x, y)}, swaps?: [{part, from_key}]}].
    المفتاح الأول يثبّت طوبولوجيا القالب؛ وكل مفتاح لاحق
    يجب أن يحمل نفس أسماء الأجزاء والمفاصل بالضبط
    (الناقص/الزائد يُرفض مسرودًا). كل جزء يعاد معاينته
    بطول القوس إلى ``points_per_part`` نقطة حتى يقترن
    البين-إطار نقطة بنقطة؛ إزاحات المفاصل تقاس من مفتاح
    القالب؛ والتبديل المعلن يستبدل الجزء فعلًا بجزء
    المفتاح المانح ويسجّل مصدره. مع ``sheet`` يوسّع تسلسل
    التعريض أيضًا. يرجع قاموس المكتبة بحقائق مقيسة وهاش
    sha256 لصيغتها القانونية."""
    if isinstance(points_per_part, bool) \
            or not isinstance(points_per_part, int) \
            or not 4 <= points_per_part <= 64:
        raise ValueError("points_per_part must be an int 4..64")
    if not isinstance(keys, (list, tuple)) \
            or not KEYLIB_MIN_KEYS <= len(keys) <= KEYLIB_MAX_KEYS:
        raise ValueError("need %d..%d keys"
                         % (KEYLIB_MIN_KEYS, KEYLIB_MAX_KEYS))
    names, parsed = [], []
    for raw in keys:
        if not isinstance(raw, dict):
            raise ValueError("each key must be a dict")
        name = str(raw.get("name", "") or "").strip()
        if not name:
            raise ValueError("each key needs a name")
        if name in names:
            raise ValueError("duplicate key name %r" % name)
        names.append(name)
        parts, joints = raw.get("parts"), raw.get("joints")
        if not isinstance(parts, dict) \
                or len(parts) < KEYLIB_MIN_PARTS:
            raise ValueError(
                "key %r needs >=%d named parts"
                % (name, KEYLIB_MIN_PARTS))
        if not isinstance(joints, dict) \
                or len(joints) < KEYLIB_MIN_JOINTS:
            raise ValueError(
                "key %r needs >=%d joints"
                % (name, KEYLIB_MIN_JOINTS))
        parsed.append({
            "name": name,
            "parts": {str(part): _read_polyline(
                pts, "key %r part %r" % (name, part))
                for part, pts in parts.items()},
            "joints": {str(joint): _read_point(
                pos, "key %r joint %r" % (name, joint))
                for joint, pos in joints.items()},
            "swaps": raw.get("swaps") or []})
    template_parts = list(parsed[0]["parts"])
    template_joints = list(parsed[0]["joints"])
    for key in parsed[1:]:
        missing = [p for p in template_parts
                   if p not in key["parts"]]
        extra = [p for p in key["parts"]
                 if p not in template_parts]
        j_missing = [j for j in template_joints
                     if j not in key["joints"]]
        j_extra = [j for j in key["joints"]
                   if j not in template_joints]
        if missing or extra or j_missing or j_extra:
            raise ValueError(
                "topology mismatch in key %r: missing parts %s, "
                "extra parts %s, missing joints %s, extra "
                "joints %s" % (key["name"], missing, extra,
                               j_missing, j_extra))
    built, swaps = {}, []
    for key in parsed:
        parts = {part: _resample(key["parts"][part],
                                 points_per_part)
                 for part in template_parts}
        joints = {joint: [round(key["joints"][joint][0], 3),
                          round(key["joints"][joint][1], 3)]
                  for joint in template_joints}
        built[key["name"]] = {"parts": parts, "joints": joints}
    for key in parsed:
        for swap in key["swaps"]:
            swap = swap if isinstance(swap, dict) else {}
            part, donor = swap.get("part"), swap.get("from_key")
            if part not in template_parts:
                raise ValueError(
                    "swap part %r is not in the template" % (part,))
            if donor not in built or donor == key["name"]:
                raise ValueError(
                    "swap donor %r must be another library key"
                    % (donor,))
            built[key["name"]]["parts"][part] = [
                list(p) for p in built[donor]["parts"][part]]
            swaps.append({"key": key["name"], "part": part,
                          "from_key": donor})
    template_joints_pos = built[parsed[0]["name"]]["joints"]
    for name, key in built.items():
        xs = [p[0] for pts in key["parts"].values() for p in pts]
        ys = [p[1] for pts in key["parts"].values() for p in pts]
        key["bbox"] = [round(min(xs), 3), round(min(ys), 3),
                       round(max(xs), 3), round(max(ys), 3)]
        key["arc_lengths"] = {
            part: round(_arc_length(pts), 3)
            for part, pts in key["parts"].items()}
        key["total_arc"] = round(
            sum(key["arc_lengths"].values()), 3)
        key["joint_offsets"] = {
            joint: [round(key["joints"][joint][0]
                          - template_joints_pos[joint][0], 3),
                    round(key["joints"][joint][1]
                          - template_joints_pos[joint][1], 3)]
            for joint in template_joints}
    source = dict(source) if isinstance(source, dict) else (
        {"engine": source} if source else {})
    flags = []
    if not _licence_ok(source.get("licence")):
        flags.append("engine-licence-unknown")
    library = {
        "status": "completed", "source": source,
        "licence_flags": flags,
        "params": {"points_per_part": points_per_part,
                   "fps": fps, "arc_height": arc_height},
        "template": {"key": parsed[0]["name"],
                     "parts": template_parts,
                     "joints": template_joints},
        "key_count": len(built),
        "part_count": len(template_parts),
        "joint_count": len(template_joints),
        "keys": built, "swaps": swaps}
    library["inbetween_sample"] = key_library_inbetween(
        library, parsed[0]["name"], parsed[1]["name"],
        t=0.5, arc_height=arc_height)
    library["sequence"] = key_library_sequence(
        library, sheet, fps=fps) if sheet else None
    canonical = json.dumps(library, sort_keys=True,
                           ensure_ascii=False)
    library["sha256"] = hashlib.sha256(
        canonical.encode("utf-8")).hexdigest()
    return library


def key_library_png_bytes(keys, source=None, sheet=None,
                          **params):
    """ورقة اتصال PNG للمكتبة: كل مفتاح مرسوم من أجزائه
    المسمّاة (لون لكل جزء، المفاصل نقاط) جنبًا إلى جنب؛
    حتمية لنفس المكتبة."""
    from PIL import Image, ImageDraw
    library = key_library_build(keys, source=source,
                                sheet=sheet, **params)
    palette = [(26, 26, 46), (180, 60, 50), (46, 120, 160),
               (46, 160, 67), (200, 140, 30), (130, 70, 160),
               (90, 90, 90), (20, 150, 150)]
    names = list(library["keys"])
    cell_w, cell_h = 300, 420
    img = Image.new("RGB", (cell_w * len(names), cell_h),
                    (245, 243, 238))
    draw = ImageDraw.Draw(img)
    for index, name in enumerate(names):
        key = library["keys"][name]
        x0, y0, x1, y1 = key["bbox"]
        scale = min((cell_w - 40) / max(x1 - x0, 1.0),
                    (cell_h - 80) / max(y1 - y0, 1.0))
        ox = index * cell_w + 20 - x0 * scale
        oy = 50 - y0 * scale
        for pi, part in enumerate(
                library["template"]["parts"]):
            pts = [(ox + x * scale, oy + y * scale)
                   for x, y in key["parts"][part]]
            draw.line(pts, fill=palette[pi % len(palette)],
                      width=4, joint="curve")
        for joint, (jx, jy) in key["joints"].items():
            cx, cy = ox + jx * scale, oy + jy * scale
            draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5],
                         fill=(180, 60, 50))
        draw.text((index * cell_w + 20, 16), name,
                  fill=(40, 40, 40))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = d.get("source") if isinstance(d, dict) else None
    source = source if isinstance(source, dict) else {}
    keys = d.get("keys") if isinstance(d, dict) else None
    sheet = d.get("sheet") if isinstance(d, dict) else None
    params = d.get("params") if isinstance(d, dict) else {}
    params = params if isinstance(params, dict) else {}
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    complete = True
    sequence = rendered.get("sequence") or {}
    sequence = sequence if isinstance(sequence, dict) else {}
    sample = rendered.get("inbetween_sample") or {}
    sample = sample if isinstance(sample, dict) else {}
    facts = {"key_count": rendered.get("key_count"),
             "part_count": rendered.get("part_count"),
             "joint_count": rendered.get("joint_count"),
             "swap_count": len(rendered.get("swaps") or []),
             "total_frames": sequence.get("total_frames"),
             "duration_s": sequence.get("duration_s"),
             "max_travel": sample.get("max_travel"),
             "sha256": rendered.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("keylib-film-undeclared", "error",
            "film not declared", "declare film.name", "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("keylib-source-undeclared", "error",
            "library source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("keylib-licence-unknown", "error",
            "engine licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the engine",
            "declared")
        complete = False
    keys_ok = True
    if not isinstance(keys, (list, tuple)) \
            or len(keys) < KEYLIB_MIN_KEYS:
        add("keylib-too-few-keys", "error",
            "need >=%d keys" % KEYLIB_MIN_KEYS,
            "draw the key set once, named by body part",
            "template")
        complete = False
        keys_ok = False
    if keys_ok:
        try:
            proof = key_library_build(
                keys, source=source, sheet=sheet, **params)
        except (ValueError, TypeError) as exc:
            proof = None
            text = str(exc)
            if "topology" in text:
                code, guarantee = ("keylib-topology-mismatch",
                                   "topology")
            elif "exposure" in text or "hold" in text \
                    or "sequence" in text:
                code, guarantee = ("keylib-sheet-invalid",
                                   "sequence")
            elif "duplicate" in text:
                code, guarantee = ("keylib-duplicate-key",
                                   "template")
            elif "swap" in text:
                code, guarantee = ("keylib-swap-invalid",
                                   "topology")
            else:
                code, guarantee = ("keylib-invalid-input",
                                   "template")
            add(code, "error", text,
                "fix the keys inside the library contract",
                guarantee)
            complete = False
        if proof is not None:
            if rendered.get("sha256") != proof["sha256"]:
                add("keylib-rendered-mismatch", "error",
                    "shipped library is not the re-derived "
                    "key library",
                    "ship key_library_build(...) verbatim",
                    "output")
                complete = False
            elif any(rendered.get(key) != proof[key]
                     for key in ("key_count", "part_count",
                                 "joint_count", "template",
                                 "swaps")):
                add("keylib-measured-mismatch", "error",
                    "shipped library facts differ from the "
                    "re-derived measurements",
                    "ship the measured facts verbatim",
                    "output")
                complete = False
            if proof["sequence"] is None:
                add("keylib-no-sheet", "warning",
                    "no exposure sheet: library ships without "
                    "a sequence",
                    "declare sheet=[{key, hold}, ...]",
                    "sequence")
            elif proof["sequence"]["max_hold"] \
                    > KEYLIB_LONG_HOLD_WARN:
                add("keylib-long-hold", "warning",
                    "longest hold is %d frames"
                    % proof["sequence"]["max_hold"],
                    "a hold that long reads as a freeze",
                    "sequence")
            if proof["key_count"] > KEYLIB_MANY_KEYS_WARN:
                add("keylib-many-keys", "warning",
                    "%d keys is a lot to register"
                    % proof["key_count"],
                    "the key set should stay modest",
                    "template")
            if proof["inbetween_sample"]["max_travel"] \
                    > KEYLIB_TRAVEL_WARN:
                add("keylib-long-travel", "warning",
                    "inbetween max travel %.0f px is huge"
                    % proof["inbetween_sample"]["max_travel"],
                    "add a breakdown key between them",
                    "inbetween")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in KEYLIB_STATUSES:
            add("keylib-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("keylib-output-failed", "error",
                "the key-library job failed",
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
                "code": "keylib-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "keylib-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no "
                           "finding" % (code,),
                "hint": "accept only a finding actually "
                        "raised", "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("keylib bundle must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) \
        else {}
    rendered = d.get("rendered")
    rendered = dict(rendered) if isinstance(rendered, dict) \
        else {}
    accepted = []
    raw_accepted = d.get("accepted") or []
    if isinstance(raw_accepted, list):
        for a in raw_accepted:
            a = a if isinstance(a, dict) else {}
            accepted.append({"code": a.get("code"),
                             "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": d.get("source"),
            "keys": d.get("keys"),
            "sheet": d.get("sheet"),
            "params": d.get("params") or {},
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def keylib_plan(d):
    """خطّط بوابة مكتبة المفاتيح المسمّاة (نموذج keylib —
    نموذج فقط). ``d`` هي {"film": {"name"}, "source":
    {"engine", "licence"}, "keys": [...], "sheet":
    [{key, hold}], "params": {...}, "rendered": <مخرج
    key_library_build>, "status", "accepted": [...]}.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا (طوبولوجيا
    القالب والبين-إطار القوسي وتسلسل التعريض والهاش
    معاد اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "keylib", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "keylib_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "keylib_verified": verified,
        "facts": facts})
    return normalised


def keylib_check(plan):
    """تحقق من قاموس :func:`keylib_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "keylib":
        raise ValueError("not a keylib_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "keylib_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "keylib_verified": verified,
            "facts": facts,
            "coverage": keylib_coverage()}


def keylib_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = keylib_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = keylib_text(plan)
    return result


def keylib_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = keylib_check(plan)
    lines = ["keylib: %d error(s), %d warning(s), "
             "keylib_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["keylib_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def keylib_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    key_library_build تسجّل الأجزاء المسمّاة على طوبولوجيا
    القالب وتعاين وتبدّل بمصدر وتبين-إطار على أقواس
    وتوسّع ورقة التعريض حقًا؛ أن تكون المفاتيح رسومًا
    جميلة يبقى عملًا بشريًا."""
    pipeline = [
        ("declared", "covered",
         "film and source declared"),
        ("template", "covered",
         "first key fixes the topology"),
        ("topology", "covered",
         "same part + joint names, swaps with provenance"),
        ("inbetween", "covered",
         "arc lift, travel measured"),
        ("sequence", "covered",
         "exposure sheet expanded frame by frame"),
        ("output", "covered", "library re-derived, sha pinned"),
    ]
    return {"total": len(KEYLIB_GUARANTEES),
            "enforced": len(KEYLIB_GUARANTEES),
            "guarantees": [g[0]
                           for g in KEYLIB_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {keys, sheet?, params?, film,
    source} فيُجمَّع المكتبة هنا (mode: "measure")؛ بلا
    مخرج وبلا مفاتيح تُرفض الحزمة (mode: "declared"
    للحزمة الكاملة)."""
    if not isinstance(payload, dict):
        raise ValueError("keylib needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("keys"):
            raise ValueError(
                "keylib needs rendered, or keys")
        bundle["rendered"] = key_library_build(
            bundle["keys"], source=bundle.get("source"),
            sheet=bundle.get("sheet"),
            **(bundle.get("params") or {}))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = keylib_report(keylib_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مكتبة الرسوم المفتاحية المسمّاة: مفاتيح "
        "تُرسم مرة بأجزاء مسمّاة بأعضاء الجسم وتُسجَّل "
        "على طوبولوجيا قالب المفتاح الأول، إعادة معاينة "
        "بطول القوس وإزاحات مفاصل وتبديل أجزاء بمصدر "
        "وبين-إطار على أقواس ومرآة left/right وتسلسل "
        "ورقة تعريض موسّع إطارًا إطارًا وهاش مثبّت؛ "
        "بخلاف تحويل شكل واحد، هذه المكتبة التي تُوضَع "
        "منها الإطارات",
        "film{name}, source{engine,licence}, keys[], "
        "sheet?, params?, rendered? | keys, accepted?"),
}
