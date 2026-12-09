"""تتبع مواضع الكلمات فوق اللقطة (word tracking).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
محرك Red Rose في المستودع kosif199022-jpg/golden-dragon-alloy-private
@ cf87f36f (دراسة النموذج فقط — لا نسخ حرفي للكود ولا استيراد
منه ولا من أي مستودع قديم):

* النموذج المدروس يثبّت كل كلمة فوق لقطة في موضع يتبع
  نقطة ارتكاز ومسارًا، ويحسب موضعها في كل إطار.
* هنا أعيد بناء الفكرة من الصفر: الكلمات الموقّتة تُجمَّع
  في سطور زمنية متداخلة، وتُرتَّب أفقيًا من اليمين (العربية
  أولًا) حول نقطة الارتكاز، وتتبع المسار وهي ظاهرة، مع
  تنعيم عند نقاط المسار، وبوابات نهاية تمنع التسليم عند
  أي مخالفة.

المدخل:
  ``words`` — قائمة كلمات ``{"w"|"word", "start", "end"}``
  بالثواني، بالترتيب المنطوق؛ تقبل مخرجات ``edit.lrc_import``
  (``word_times``) ومخرجات ``text.kinetic_words`` (``w``).
  ``shot`` — إطار اللقطة ``{"width", "height"}`` بالبكسل.
  ``anchor`` — نقطة الارتكاز ككسرين من الإطار
  ``{"x", "y"}`` (الافتراضي مركز الإطار 0.5، 0.5).
  ``path`` — مسار اختياري: قائمة نقاط
  ``{"t"|"p", "x", "y"}``؛ ``t`` ثوانٍ، أو ``p`` كسر من
  مدة الكلمات (0..1)؛ ``x``/``y`` كسران من الإطار.
  ``fps`` و``font_px`` و``max_overlap`` و``margin_px``
  اختيارية.

الخرج:
  خطة ``{"kind": "white-rose-word-track/1", ...}`` فيها
  لكل كلمة موضعها الأساسي (مركز + عرض + ارتفاع بالبكسل)
  وإزاحتها عن الارتكاز، ودالة ``word_track_frame(plan, t)``
  حتمية تعيد مواضع كل الكلمات في اللحظة ``t`` مع الشفافية
  والظهور.

القيود:
  * الكلمة لا تخرج من الإطار أبدًا: صندوقها يُقصّ داخل
    الإطار (بهامش ``margin_px``) في الخطة وفي كل إطار.
  * لا تتداخل كلمتان ظاهرتان معًا فوق ``max_overlap``
    (الافتراضي 0.10 من مساحة الصندوق الأصغر)؛ عند
    التعارض تُزاح الكلمة اللاحقة عموديًا، وما بقي
    متداخلًا بعد الحل خطأ يمنع التسليم.
  * الكلمة تظهر وتختفي ضمن توقيتها فقط: شفافيتها 0
    خارج ``[start, end]``، مع تلاشٍ قصير داخل النافذة.
  * عرض الكلمة تقدير حتمي من عدد حروفها (بلا تشكيل
    ولا تطويل) × 0.6 × ``font_px`` — لا محرك عرض ولا
    قياس خط حقيقي؛ الأرقام تقريبية للتحكم لا للطباعة
    النهائية.
  * المسار يُنعَّم بـ smoothstep بين نقاطه؛ لا استيفاء
    خارج أول نقطة وآخر نقطة (ثبات على الطرفين).

طريقة القبول:
  ``word_track_check`` يفحص الخطة بعينة كل إطار عند
  ``fps``: حدود الإطار والتداخل والتوقيت؛
  ``word_track_report`` يجمع الفحص والملخص؛
  الاختبارات في ``tests/test_word_track.py`` تثبت حتمية
  الإطار وبوابات الحدود والتداخل والتوقيت والحالة الفارغة.

المكتبة القياسية فقط. كل الأزمنة بالثواني (float)،
وكل المواضع بالبكسل (float مقرّبة إلى 3 خانات).
"""

import math

WORD_TRACK_KIND = "white-rose-word-track/1"

FADE_S = 0.12        # تلاشي الدخول/الخروج داخل نافذة الكلمة
MAX_OVERLAP = 0.10   # أقصى تداخل مسموح: 10٪ من الصندوق الأصغر
MARGIN_PX = 8.0      # هامش داخل حدود الإطار
CHAR_W = 0.6         # عرض الحرف التقريبي بوحدات font_px
WORD_H = 1.25        # ارتفاع الكلمة بوحدات font_px
WORD_GAP = 0.3       # الفجوة بين كلمتين بوحدات font_px

_FINDING_CODES = ("out-of-frame", "word-overlap", "word-outside-time",
                  "word-scaled", "no-words", "word-too-wide")


def _clamp01(x):
    return min(1.0, max(0.0, float(x)))


def _smoothstep(x):
    """تنعيم 0..1: بطيء عند الطرفين، سريع في الوسط."""
    x = _clamp01(x)
    return x * x * (3.0 - 2.0 * x)


def _count_letters(word):
    """عدد حروف الكلمة بلا تشكيل (U+064B–U+0652) ولا تطويل."""
    n = 0
    for ch in word:
        if ch == "\u0640":
            continue
        if "\u064b" <= ch <= "\u0652":
            continue
        n += 1
    return max(n, 1)


def _word_size(word, font_px):
    """عرض/ارتفاع تقديري لصندوق الكلمة بالبكسل."""
    return (_count_letters(word) * CHAR_W * font_px,
            WORD_H * font_px)


def _read_word(raw, index):
    """طبّع كلمة مدخلة إلى ``{"w", "start", "end"}``."""
    if not isinstance(raw, dict):
        raise ValueError("word_track: word %d must be a dict" % index)
    text = raw.get("w", raw.get("word", ""))
    text = str(text).strip() if text is not None else ""
    if not text:
        raise ValueError("word_track: word %d needs text" % index)
    try:
        start = float(raw["start"])
        end = float(raw["end"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("word_track: word %r needs numeric start/end"
                         % text)
    if start < 0.0 or end <= start:
        raise ValueError("word_track: word %r needs 0 <= start < end"
                         % text)
    return {"w": text, "start": round(start, 3), "end": round(end, 3)}


def _normalize_path(path, duration_s):
    """طبّع المسار إلى نقاط ``{"t", "x", "y"}`` مرتبة زمنيًا."""
    if path is None:
        return []
    if not isinstance(path, list) or len(path) < 2:
        raise ValueError("word_track: path needs at least 2 waypoints")
    points = []
    for i, raw in enumerate(path):
        if not isinstance(raw, dict):
            raise ValueError("word_track: path point %d must be a dict"
                             % i)
        try:
            x = float(raw["x"])
            y = float(raw["y"])
        except (KeyError, TypeError, ValueError):
            raise ValueError("word_track: path point %d needs "
                             "numeric x/y" % i)
        if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
            raise ValueError("word_track: path point %d x/y must be "
                             "fractions 0..1" % i)
        if "t" in raw:
            try:
                t = float(raw["t"])
            except (TypeError, ValueError):
                raise ValueError("word_track: path point %d needs "
                                 "numeric t" % i)
        elif "p" in raw:
            try:
                t = float(raw["p"]) * duration_s
            except (TypeError, ValueError):
                raise ValueError("word_track: path point %d needs "
                                 "numeric p" % i)
        else:
            raise ValueError("word_track: path point %d needs 't' or "
                             "'p'" % i)
        if t < 0.0 or t > duration_s:
            raise ValueError("word_track: path point %d at %.3fs is "
                             "outside the words duration %.3fs"
                             % (i, t, duration_s))
        points.append({"t": round(t, 3), "x": round(x, 4),
                       "y": round(y, 4)})
    for a, b in zip(points, points[1:]):
        if b["t"] <= a["t"]:
            raise ValueError("word_track: path times must strictly "
                             "increase (%.3f then %.3f)"
                             % (a["t"], b["t"]))
    return points


def _anchor_at(plan, t):
    """موضع الارتكاز (بالبكسل) في اللحظة t مع تنعيم المسار."""
    shot = plan["shot"]
    path = plan["path"]
    if not path:
        return (plan["anchor"]["x"] * shot["width"],
                plan["anchor"]["y"] * shot["height"])
    if t <= path[0]["t"]:
        p = path[0]
        return (p["x"] * shot["width"], p["y"] * shot["height"])
    if t >= path[-1]["t"]:
        p = path[-1]
        return (p["x"] * shot["width"], p["y"] * shot["height"])
    for a, b in zip(path, path[1:]):
        if a["t"] <= t <= b["t"]:
            span = b["t"] - a["t"]
            e = _smoothstep((t - a["t"]) / span) if span > 0 else 1.0
            x = a["x"] + (b["x"] - a["x"]) * e
            y = a["y"] + (b["y"] - a["y"]) * e
            return (x * shot["width"], y * shot["height"])
    p = path[-1]
    return (p["x"] * shot["width"], p["y"] * shot["height"])


def _clamp_center(cx, cy, w, h, frame_w, frame_h, margin):
    """قصّ مركز صندوق داخل الإطار بالهامش."""
    half_w, half_h = w / 2.0, h / 2.0
    lo_x, hi_x = margin + half_w, frame_w - margin - half_w
    lo_y, hi_y = margin + half_h, frame_h - margin - half_h
    if hi_x < lo_x:  # الصندوق أعرض من الإطار: وسّطه
        cx = frame_w / 2.0
    else:
        cx = min(max(cx, lo_x), hi_x)
    if hi_y < lo_y:
        cy = frame_h / 2.0
    else:
        cy = min(max(cy, lo_y), hi_y)
    return cx, cy


def _overlap_ratio(a, b):
    """نسبة التداخل إلى مساحة الصندوق الأصغر (0 بلا تداخل)."""
    ax0, ay0 = a["cx"] - a["width"] / 2.0, a["cy"] - a["height"] / 2.0
    ax1, ay1 = a["cx"] + a["width"] / 2.0, a["cy"] + a["height"] / 2.0
    bx0, by0 = b["cx"] - b["width"] / 2.0, b["cy"] - b["height"] / 2.0
    bx1, by1 = b["cx"] + b["width"] / 2.0, b["cy"] + b["height"] / 2.0
    iw = min(ax1, bx1) - max(ax0, bx0)
    ih = min(ay1, by1) - max(ay0, by0)
    if iw <= 0.0 or ih <= 0.0:
        return 0.0
    smaller = min(a["width"] * a["height"], b["width"] * b["height"])
    return (iw * ih) / smaller if smaller > 0 else 0.0


def _clusters(words):
    """جمّع الكلمات المتداخلة زمنيًا (تظهر معًا فتُرتب سطرًا)."""
    groups, current, current_end = [], [], None
    for w in words:
        if current and w["start"] >= current_end:
            groups.append(current)
            current, current_end = [], None
        current.append(w)
        current_end = max(current_end or 0.0, w["end"])
    if current:
        groups.append(current)
    return groups


def _layout_cluster(group, plan):
    """رتّب سطرًا زمنيًا أفقيًا من اليمين حول الارتكاز.

    يعيد لكل كلمة (dx, dy, w, h, scale)؛ الكلمة الأولى
    (الأسبق نطقًا) في أقصى اليمين.
    """
    font_px = plan["font_px"]
    frame_w = plan["shot"]["width"]
    margin = plan["margin_px"]
    gap = WORD_GAP * font_px
    sizes = [_word_size(w["w"], font_px) for w in group]
    total = sum(s[0] for s in sizes) + gap * max(len(group) - 1, 0)
    avail = frame_w - 2.0 * margin
    scale = min(1.0, avail / total) if total > avail > 0 else 1.0
    rows = []
    right = total * scale / 2.0
    for w, (ww, hh) in zip(group, sizes):
        cw, ch = ww * scale, hh * scale
        cx = right - cw / 2.0
        right -= cw + gap * scale
        rows.append({"w": w["w"], "start": w["start"], "end": w["end"],
                     "dx": round(cx, 3), "dy": 0.0,
                     "width": round(cw, 3), "height": round(ch, 3),
                     "scale": round(scale, 4)})
    return rows, scale


def _assign_lanes(rows, plan):
    """وزّع كلمات كل سطر زمني على مسارات عمودية بلا تداخل.

    تمريرة واحدة حتمية: الكلمة تأخذ أول مسار لا تتداخل
    فيه (فوق الحد) مع كلمة سبقتها في المسار نفسه؛ ثم
    يُزاح السطر كله عموديًا ليتسع داخل الإطار إن أمكن.
    المسار 0 هو صف الارتكاز، والمسارات التالية تحته.
    """
    frame_h = plan["shot"]["height"]
    margin = plan["margin_px"]
    max_overlap = plan["max_overlap"]
    by_line = {}
    for r in rows:
        by_line.setdefault(r["line"], []).append(r)
    for group in by_line.values():
        lane_h = (max(r["height"] for r in group)
                  + WORD_GAP * plan["font_px"])
        ordered = sorted(group, key=lambda r: (r["cx"], r["start"]))
        lanes = []  # كل مسار: قائمة كلمات فيه
        lane_of = {}
        for r in ordered:
            placed = None
            for li, members in enumerate(lanes):
                probe = {"cx": r["cx"],
                         "cy": r["_anchor_y"] + li * lane_h,
                         "width": r["width"], "height": r["height"]}
                clash = False
                for m in members:
                    other = {"cx": m["cx"],
                             "cy": m["_anchor_y"] + li * lane_h,
                             "width": m["width"], "height": m["height"]}
                    if _overlap_ratio(probe, other) > max_overlap:
                        clash = True
                        break
                if not clash:
                    placed = li
                    break
            if placed is None:
                placed = len(lanes)
                lanes.append([])
            lanes[placed].append(r)
            lane_of[id(r)] = placed
        for r in group:
            r["cy"] = r["_anchor_y"] + lane_of[id(r)] * lane_h
        # أزح السطر كله ليتسع داخل الإطار (إن أمكن)
        top = min(r["cy"] - r["height"] / 2.0 for r in group)
        bottom = max(r["cy"] + r["height"] / 2.0 for r in group)
        shift = 0.0
        if top < margin:
            shift = margin - top
        elif bottom > frame_h - margin:
            shift = (frame_h - margin) - bottom
        for r in group:
            r["cy"] = round(r["cy"] + shift, 3)
            r["cx"], r["cy"] = _clamp_center(
                r["cx"], r["cy"], r["width"], r["height"],
                plan["shot"]["width"], frame_h, margin)
            r["dy"] = round(r["cy"] - r["_anchor_y"], 3)
    return rows


def word_track_plan(words, shot, anchor=None, path=None, fps=30,
                    font_px=64, max_overlap=MAX_OVERLAP,
                    margin_px=MARGIN_PX):
    """خطط تتبع الكلمات فوق اللقطة.

    ``words`` قائمة ``{"w"|"word", "start", "end"}`` مرتبة
    زمنيًا (ترتيب غير متزايد خطأ)؛ قائمة فارغة خطة فارغة
    صالحة بلا كلمات. ``shot`` ``{"width", "height"}``
    بأعداد صحيحة موجبة. ``anchor`` كسران 0..1 من الإطار.
    ``path`` مسار اختياري بنقاط ``{"t"|"p", "x", "y"}``.
    """
    if not isinstance(words, list):
        raise ValueError("word_track: words must be a list")
    if not isinstance(shot, dict):
        raise ValueError("word_track: shot must be a dict")
    try:
        frame_w = int(shot["width"])
        frame_h = int(shot["height"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("word_track: shot needs numeric width/height")
    if frame_w <= 0 or frame_h <= 0:
        raise ValueError("word_track: shot width/height must be positive")
    if int(fps) <= 0:
        raise ValueError("word_track: fps must be positive")
    if float(font_px) <= 0:
        raise ValueError("word_track: font_px must be positive")
    if not (0.0 <= float(max_overlap) < 1.0):
        raise ValueError("word_track: max_overlap must be 0..1")
    if float(margin_px) < 0:
        raise ValueError("word_track: margin_px must not be negative")
    anchor = dict(anchor) if anchor else {"x": 0.5, "y": 0.5}
    try:
        ax = float(anchor["x"])
        ay = float(anchor["y"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("word_track: anchor needs numeric x/y")
    if not (0.0 <= ax <= 1.0 and 0.0 <= ay <= 1.0):
        raise ValueError("word_track: anchor x/y must be fractions 0..1")
    anchor = {"x": round(ax, 4), "y": round(ay, 4)}

    parsed = [_read_word(raw, i) for i, raw in enumerate(words)]
    for a, b in zip(parsed, parsed[1:]):
        if b["start"] < a["start"]:
            raise ValueError("word_track: words must be in time order "
                             "(%r at %.3f after %r at %.3f)"
                             % (b["w"], b["start"], a["w"], a["start"]))
    duration_s = round(max((w["end"] for w in parsed), default=0.0), 3)
    plan = {"kind": WORD_TRACK_KIND, "shot": {"width": frame_w,
                                              "height": frame_h},
            "anchor": anchor, "fps": int(fps),
            "font_px": float(font_px),
            "max_overlap": float(max_overlap),
            "margin_px": float(margin_px),
            "duration_s": duration_s, "words": [], "path": []}
    plan["path"] = _normalize_path(path, duration_s)
    if not parsed:
        return plan

    scaled_any = False
    rows = []
    for li, group in enumerate(_clusters(parsed)):
        laid, scale = _layout_cluster(group, plan)
        if scale < 1.0:
            scaled_any = True
        for row in laid:
            mid = (row["start"] + row["end"]) / 2.0
            ax_px, ay_px = _anchor_at(plan, mid)
            cx, cy = _clamp_center(ax_px + row["dx"], ay_px + row["dy"],
                                   row["width"], row["height"],
                                   frame_w, frame_h, plan["margin_px"])
            rows.append({"w": row["w"], "line": li,
                         "start": row["start"], "end": row["end"],
                         "cx": round(cx, 3), "cy": round(cy, 3),
                         "dx": round(cx - ax_px, 3),
                         "dy": round(cy - ay_px, 3),
                         "width": row["width"], "height": row["height"],
                         "scale": row["scale"],
                         "_anchor_y": round(ay_px, 3)})
    rows = _assign_lanes(rows, plan)
    for row in rows:
        row.pop("_anchor_y", None)
    plan["words"] = rows
    plan["scaled"] = scaled_any
    return plan


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != WORD_TRACK_KIND
            or "words" not in plan or "shot" not in plan):
        raise ValueError("not a word_track_plan dict")


def _opacity_at(word, t):
    """شفافية الكلمة في اللحظة t: 0 خارج نافذتها، تلاشٍ داخلها."""
    start, end = word["start"], word["end"]
    if t < start or t > end:
        return 0.0
    span = end - start
    fade = min(FADE_S, span / 4.0)
    if fade <= 0:
        return 1.0
    if t < start + fade:
        return round(_smoothstep((t - start) / fade), 3)
    if t > end - fade:
        return round(_smoothstep((end - t) / fade), 3)
    return 1.0


def word_track_frame(plan, t):
    """مواضع كل الكلمات في اللحظة t — دالة حتمية خالصة.

    كل كلمة ``{"w", "cx", "cy", "width", "height", "opacity",
    "visible"}``؛ المركز بالبكسل من أعلى-يسار الإطار.
    الكلمة الظاهرة تتبع الارتكاز/المسار بإزاحتها الثابتة،
    وصندوقها مقصوص داخل الإطار دائمًا.
    """
    _require_plan(plan)
    t = float(t)
    ax_px, ay_px = _anchor_at(plan, t)
    out = []
    for w in plan["words"]:
        cx, cy = _clamp_center(ax_px + w["dx"], ay_px + w["dy"],
                               w["width"], w["height"],
                               plan["shot"]["width"],
                               plan["shot"]["height"],
                               plan["margin_px"])
        opacity = _opacity_at(w, t)
        # نافذة نصف مفتوحة [start, end): كلمتان متتابعتان
        # لا تظهران معًا في إطار الحدود بينهما؛ والكلمة
        # الأخيرة تظهر في اللحظة الأخيرة للمدة كاملةً.
        visible = (w["start"] <= t < w["end"]
                   or (abs(t - plan["duration_s"]) < 1e-9
                       and w["end"] == plan["duration_s"]
                       and w["start"] <= t))
        out.append({"w": w["w"], "cx": round(cx, 3),
                    "cy": round(cy, 3), "width": w["width"],
                    "height": w["height"], "opacity": opacity,
                    "visible": visible})
    return {"t": round(t, 3), "words": out}


def word_track_check(plan):
    """افحص خطة التتبع بعينة كل إطار؛ الأخطاء تمنع التسليم.

    حدود الإطار والتداخل فوق الحد والتوقيت أخطاء؛
    تصغير كلمة لتتسع تحذير، والخطة الفارغة تحذير.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    if not plan["words"]:
        add("no-words", "warning", "no words to track",
            "give at least one timed word, or accept an empty track")
        return {"ok": True, "errors": 0, "warnings": 1,
                "findings": findings, "frames_sampled": 0,
                "max_overlap": 0.0}
    if plan.get("scaled"):
        add("word-scaled", "warning",
            "a line was scaled down to fit the frame width",
            "shorten the line or raise the frame width / lower font_px")
    fps = plan["fps"]
    total = max(int(round(plan["duration_s"] * fps)), 1)
    max_overlap_seen = 0.0
    seen_overlap_pairs = set()
    frame_w = plan["shot"]["width"]
    frame_h = plan["shot"]["height"]
    margin = plan["margin_px"]
    for i in range(total + 1):
        t = i / fps
        frame = word_track_frame(plan, t)
        visible = [w for w in frame["words"] if w["visible"]]
        for w in visible:
            if (w["cx"] - w["width"] / 2.0 < margin - 0.001
                    or w["cx"] + w["width"] / 2.0 > frame_w - margin + 0.001
                    or w["cy"] - w["height"] / 2.0 < margin - 0.001
                    or w["cy"] + w["height"] / 2.0 > frame_h - margin + 0.001):
                add("out-of-frame", "error",
                    "word %r leaves the frame at t=%.3f" % (w["w"], t),
                    "move the anchor/path inward or lower font_px")
                break
        for a in visible:
            for b in visible:
                if a is b:
                    continue
                ratio = _overlap_ratio(a, b)
                max_overlap_seen = max(max_overlap_seen, ratio)
                if ratio > plan["max_overlap"]:
                    pair = tuple(sorted((a["w"], b["w"])))
                    if pair in seen_overlap_pairs:
                        break
                    seen_overlap_pairs.add(pair)
                    add("word-overlap", "error",
                        "words %r and %r overlap %.0f%% at t=%.3f "
                        "(limit %.0f%%)"
                        % (a["w"], b["w"], ratio * 100, t,
                           plan["max_overlap"] * 100),
                        "spread the words in time or lower max_overlap "
                        "is not allowed — shorten the line instead")
                    break
            else:
                continue
            break
        # التوقيت: كلمة خارج نافذتها يجب أن تكون شفافيتها 0
        for w in frame["words"]:
            if not w["visible"] and w["opacity"] != 0.0:
                add("word-outside-time", "error",
                    "word %r is visible outside %.3f–%.3f at t=%.3f"
                    % (w["w"], w["start"], w["end"], t),
                    "opacity must be 0 outside the word timing")
                break
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "frames_sampled": total + 1,
            "max_overlap": round(max_overlap_seen, 4)}


def word_track_report(plan):
    """تقرير كامل: فحص + ملخص الخطة + نص، جاهز لـ JSON."""
    _require_plan(plan)
    check = word_track_check(plan)
    result = {"capability": "text.word_track",
              "kind": WORD_TRACK_KIND,
              "words": len(plan["words"]),
              "duration_s": plan["duration_s"],
              "fps": plan["fps"], "font_px": plan["font_px"],
              "shot": plan["shot"], "anchor": plan["anchor"],
              "path_points": len(plan["path"]),
              "errors": check["errors"], "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "frames_sampled": check["frames_sampled"],
              "max_overlap": check["max_overlap"],
              "layout": plan["words"]}
    result["text"] = word_track_text(plan)
    return result


def word_track_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    _require_plan(plan)
    check = word_track_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["تتبع كلمات: %d كلمة / %.1f ث / %d×%d @%d إطارًا، "
             "أقصى تداخل %.0f%% — %s"
             % (len(plan["words"]), plan["duration_s"],
                plan["shot"]["width"], plan["shot"]["height"],
                plan["fps"], check["max_overlap"] * 100, status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _word_track_handler(payload):
    if not isinstance(payload, dict) or "words" not in payload:
        raise ValueError("word_track needs {'words': [...], 'shot': "
                         "{'width': ..., 'height': ...}}")
    if "shot" not in payload:
        raise ValueError("word_track needs a shot frame")
    return word_track_report(word_track_plan(
        payload["words"], payload["shot"], payload.get("anchor"),
        payload.get("path"), payload.get("fps", 30),
        payload.get("font_px", 64), payload.get("max_overlap",
                                                MAX_OVERLAP),
        payload.get("margin_px", MARGIN_PX)))


HANDLERS = {"text.word_track": _word_track_handler}
INFO = {
    "text.word_track": ("تتبع مواضع الكلمات فوق اللقطة — موضع حتمي "
                        "لكل كلمة في كل إطار مع بوابات الحدود "
                        "والتداخل والتوقيت",
                        "words[], shot{}, anchor?, path?, fps?, "
                        "font_px?"),
}
