"""بوابة تحويل كلمة عربية كاملة إلى أخرى (film.glyphmorph).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``glyphmorph`` في القلم الحي (هبطت على main بعد
``90e8439`` حتى ``fb989f0``): كلمة مشكولة كاملة تتحول إلى
كلمة أخرى في التيبوغرافيا الحركية — كل كلمة تُرسم مشكولة
بـ Pillow + RAQM على Amiri-Bold المحلي (أبدًا حرفًا حرفًا،
فالوصل يبقى سليمًا)، وتُستخرج خطوط حبرها الخارجية
وثقوبها بتتبع حواف البكسل، وتُعاد عيّنة كل خط بطول القوس
إلى عدد نقاط ثابت، وتُزوَّج الخارجية بالخارجية والثقب
بالثقب بأقرب مركز، والخط بلا زوج ينمو من نقطة أو ينكمش
إليها، والإطار عند k دالة حتمية نقية في k. تُقاس أمانة
الطرفين (IoU إطاري k=0/k=1 مقابل قناعَي المصدر) ومنحنى
مساحة الحبر وسفر المركز وأقصى سفر نقطة. الفكرة والعتبات
مدروسة من مرجع القلم (نموذجه text-glyph-morph عنده نموذج
فقط بلا كود منسوخ)؛ الكود هنا من الصفر.

الفرق عن القدرات القريبة: ``film.morph``/gates_morph يحوّل
مضلعًا اعتباطيًا واحدًا إلى آخر، و``film.shapeoracle`` يثبت
نتيجة التشكيل بقياس خط حقيقي ولا يحرّك شيئًا،
و``film.kinetic_text`` يحرّك كلمات كتلًا. هذه تحوّل كلمة
مشكولة كاملة بخطوط متعددة وثقوب وتثبت أن الطرفين ما زالا
يُقرآن كلمتين.

- :func:`glyphmorph_frames` إطارات التحويل وحقائقها
  المقيسة وهاش الإثبات.
- :func:`glyphmorph_png_bytes` شريط PNG للإطارات.
- البوابة ``glyphmorph_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, words, points, size, ks,
  rendered, status, accepted} بست ضمانات: إعلان، كلمات،
  خطوط، طرفان، حركة، ومخرج معاد اشتقاقه بهاش مثبّت.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``glyphmorph_verified`` وبالتالي الجاهزية،
  حتى لو أُعفي.

حد صريح: أن تُقرأ الإطارات الوسيطة خطًا عربيًا جميلًا
يبقى حكمًا بشريًا؛ البوابة تثبت أن الإطارات المشحونة هي
التحويل المعاد اشتقاقه وأن طرفيه يقعان على الكلمتين.
"""

import hashlib
import io
import json
import math
import os

CAPABILITY = "film.glyphmorph"

GLYPHMORPH_GUARANTEES = (
    ("declared", "film and source declared"),
    ("words", "two different whole words, shaped intact"),
    ("contours", "outer/hole contours paired by centroid"),
    ("endpoints", "k=0/k=1 frames land on the source words"),
    ("motion", "travel and ink-area swing measured"),
    ("output", "frames re-derived, sha pinned, done"),
)
GLYPHMORPH_STATUSES = ("completed", "failed")
GLYPHMORPH_MAX_CHARS = 24
GLYPHMORPH_MIN_POINTS = 16
GLYPHMORPH_MAX_POINTS = 256
GLYPHMORPH_MIN_SIZE = 48
GLYPHMORPH_MAX_SIZE = 320
GLYPHMORPH_IOU_FLOOR = 0.80
GLYPHMORPH_IOU_WARN = 0.90
GLYPHMORPH_TRAVEL_WARN = 0.30
GLYPHMORPH_AREA_MIN = 0.55


def _word_pair(words):
    """زوج كلمات صالح أو ValueError؛ كلمات كاملة فقط:
    مسافة داخل الكلمة تكسر التشكيل فتُرفض ولا تُقسَّم."""
    if not isinstance(words, (list, tuple)) \
            or len(words) != 2:
        raise ValueError("words must be [from_word, to_word]")
    cleaned = []
    for raw in words:
        word = str(raw or "").strip()
        if not word or len(word) > GLYPHMORPH_MAX_CHARS \
                or any(ch.isspace() for ch in word):
            raise ValueError(
                "each word: 1..%d chars, no whitespace"
                % GLYPHMORPH_MAX_CHARS)
        cleaned.append(word)
    if cleaned[0] == cleaned[1]:
        raise ValueError("words must differ to morph")
    return cleaned


def _font_path():
    """مسار Amiri-Bold المحلي (قائمة خطوط الوردة أولًا)."""
    try:
        from . import font_metrics
        for font in font_metrics.list_fonts():
            if os.path.basename(font["path"]) == \
                    "Amiri-Bold.ttf":
                return font["path"]
    except Exception:
        pass
    for cand in (
            os.path.expanduser(
                "~/.local/share/fonts/Amiri-Bold.ttf"),
            "/usr/share/fonts/truetype/amiri/Amiri-Bold.ttf"):
        if os.path.exists(cand):
            return cand
    return None


def _ink_mask(word, size):
    """قناع حبر كلمة مشكولة كاملة مقصوصًا لصندوق حبرها."""
    from PIL import Image, ImageDraw, ImageFont
    path = _font_path()
    if not path:
        raise ValueError("Amiri-Bold.ttf not found locally")
    try:
        font = ImageFont.truetype(
            path, size, layout_engine=ImageFont.Layout.RAQM)
    except (OSError, AttributeError) as exc:
        raise ValueError("RAQM shaping unavailable: %s" % exc)
    canvas = Image.new("L", (size * 8, size * 3), 0)
    ImageDraw.Draw(canvas).text(
        (size // 2, size // 2), word, font=font, fill=255)
    bbox = canvas.getbbox()
    if bbox is None:
        raise ValueError("word %r renders no ink" % word)
    return canvas.crop(bbox)


def _signed_area(pts):
    total = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        total += x1 * y2 - x2 * y1
    return total / 2.0


def _trace_contours(mask, ox, oy):
    """خطوط حواف البكسل: خارجي/ثقب بإشارة اللف، نقاط
    مستقيمة الخط محذوفة، مزاحة إلى اللوحة المشتركة."""
    width, height = mask.size
    px = mask.load()

    def ink(x, y):
        return 0 <= x < width and 0 <= y < height \
            and px[x, y] > 127

    # كل حافة مكشوفة لخلية حبر تصبح قطعة موجهة بحيث يبقى
    # الحبر على يمين اتجاه السير؛ الخارجي موجب المساحة.
    outgoing = {}
    for y in range(height):
        for x in range(width):
            if not ink(x, y):
                continue
            if not ink(x, y - 1):
                outgoing.setdefault((x, y), []).append(
                    (x + 1, y))
            if not ink(x + 1, y):
                outgoing.setdefault(
                    (x + 1, y), []).append((x + 1, y + 1))
            if not ink(x, y + 1):
                outgoing.setdefault(
                    (x + 1, y + 1), []).append((x, y + 1))
            if not ink(x - 1, y):
                outgoing.setdefault(
                    (x, y + 1), []).append((x, y))
    contours = []
    while outgoing:
        start = next(iter(outgoing))
        loop, cur = [start], start
        while True:
            nxts = outgoing.get(cur)
            if not nxts:
                break
            nxt = nxts.pop()
            if not nxts:
                del outgoing[cur]
            if nxt == start:
                break
            loop.append(nxt)
            cur = nxt
        if len(loop) < 4:
            continue
        corners = []
        for i, p in enumerate(loop):
            before = loop[i - 1]
            after = loop[(i + 1) % len(loop)]
            if (p[0] - before[0], p[1] - before[1]) != \
                    (after[0] - p[0], after[1] - p[1]):
                corners.append([p[0] + ox, p[1] + oy])
        if len(corners) >= 3:
            area = _signed_area([tuple(p) for p in corners])
            contours.append({
                "kind": "outer" if area > 0 else "hole",
                "points": corners})
    contours.sort(key=lambda c: (
        c["kind"] != "outer",
        -abs(_signed_area([tuple(p) for p in c["points"]]))))
    return contours


def _fill(contours, width, height):
    """ملء زوجي-فردي بمراكز البكسل -> خريطة حبر bytearray
    (الثقوب تسقط من قاعدة الزوجي-الفردي)."""
    ink = bytearray(width * height)
    crossings = [[] for _ in range(height)]
    for contour in contours:
        pts = contour["points"]
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if y1 == y2:
                continue
            lo, hi = min(y1, y2), max(y1, y2)
            for row in range(max(0, int(math.floor(lo))),
                             min(height,
                                 int(math.ceil(hi)))):
                centre = row + 0.5
                if lo <= centre < hi:
                    crossings[row].append(
                        x1 + (x2 - x1) * (centre - y1)
                        / (y2 - y1))
    for row, hits in enumerate(crossings):
        hits.sort()
        for a, b in zip(hits[0::2], hits[1::2]):
            start = max(0, int(math.ceil(a - 0.5)))
            stop = min(width, int(math.ceil(b - 0.5)))
            for x in range(start, stop):
                ink[row * width + x] = 1
    return ink


def _iou(a, b):
    inter = sum(1 for x, y in zip(a, b) if x and y)
    union = sum(1 for x, y in zip(a, b) if x or y)
    return inter / union if union else 0.0


def _centroid(pts):
    return [sum(p[0] for p in pts) / len(pts),
            sum(p[1] for p in pts) / len(pts)]


def _resample(pts, points):
    """عيّنة محيط مغلق إلى نقاط متساوية القوس من أول رأس."""
    poly = [tuple(p) for p in pts]
    if len(poly) > 3 and poly[0] == poly[-1]:
        poly = poly[:-1]
    segments = []
    perimeter = 0.0
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        segments.append((a, b, length))
        perimeter += length
    if perimeter <= 0:
        raise ValueError("polygon has zero perimeter")
    out, step = [], perimeter / points
    target, walked, idx = 0.0, 0.0, 0
    for _ in range(points):
        while idx < len(segments) - 1 \
                and walked + segments[idx][2] < target:
            walked += segments[idx][2]
            idx += 1
        a, b, length = segments[idx]
        frac = 0.0 if length == 0 else \
            (target - walked) / length
        frac = min(1.0, max(0.0, frac))
        out.append([a[0] + (b[0] - a[0]) * frac,
                    a[1] + (b[1] - a[1]) * frac])
        target += step
    return out


def _align(source, target):
    """وحّد لف الهدف مع المصدر ثم دوّر بدايته لأقل سفر."""
    src = [tuple(p) for p in source]
    tgt = [tuple(p) for p in target]
    if (_signed_area(src) > 0) != (_signed_area(tgt) > 0):
        tgt = [tgt[0]] + list(reversed(tgt[1:]))
    n = len(src)
    best, best_cost = tgt, None
    for shift in range(n):
        cost = 0.0
        for i in range(n):
            dx = src[i][0] - tgt[(i + shift) % n][0]
            dy = src[i][1] - tgt[(i + shift) % n][1]
            cost += dx * dx + dy * dy
        if best_cost is None or cost < best_cost:
            best_cost = cost
            best = [tgt[(i + shift) % n] for i in range(n)]
    return [list(p) for p in best]


def glyphmorph_frames(words, points=64, size=160,
                      ks=(0.0, 0.25, 0.5, 0.75, 1.0)):
    """حوّل كلمة مشكولة كاملة إلى أخرى: خطوط معاد عيّنتها
    بطول القوس، خارجي<->خارجي وثقب<->ثقب بأقرب مركز،
    وبلا زوج ينمو من نقطة/ينكمش إليها، والإطار عند k دالة
    نقية. يرجع الإطارات وحقائق مقيسة: IoU الطرفين مقابل
    قناعَي المصدر، منحنى الحبر، سفر المركز، أقصى سفر
    نقطة، وsha256. مدخل فاسد يرفع ValueError؛ الميزانيات
    ترفض ولا تقتطع."""
    words = _word_pair(words)
    if not isinstance(points, int) \
            or isinstance(points, bool) \
            or not GLYPHMORPH_MIN_POINTS <= points \
            <= GLYPHMORPH_MAX_POINTS:
        raise ValueError("points int %d..%d"
                         % (GLYPHMORPH_MIN_POINTS,
                            GLYPHMORPH_MAX_POINTS))
    if not isinstance(size, int) or isinstance(size, bool) \
            or not GLYPHMORPH_MIN_SIZE <= size \
            <= GLYPHMORPH_MAX_SIZE:
        raise ValueError("size int %d..%d"
                         % (GLYPHMORPH_MIN_SIZE,
                            GLYPHMORPH_MAX_SIZE))
    try:
        ks = [float(k) for k in ks]
    except (TypeError, ValueError):
        raise ValueError("ks must be numbers in [0, 1]")
    if not 2 <= len(ks) <= 21 or ks[0] != 0.0 \
            or ks[-1] != 1.0 \
            or any(b <= a for a, b in zip(ks, ks[1:])):
        raise ValueError(
            "ks: 2..21 increasing values from 0.0 to 1.0")
    masks = [_ink_mask(w, size) for w in words]
    width = max(m.size[0] for m in masks) + 40
    height = max(m.size[1] for m in masks) + 40
    sides, placed = [], []
    for mask in masks:
        ox = (width - mask.size[0]) // 2
        oy = (height - mask.size[1]) // 2
        sides.append(_trace_contours(mask, ox, oy))
        canvas = bytearray(width * height)
        px = mask.load()
        for y in range(mask.size[1]):
            for x in range(mask.size[0]):
                if px[x, y] > 127:
                    canvas[(y + oy) * width + x + ox] = 1
        placed.append(canvas)
    # عيّنة كل خط؛ تزويج داخل النوع بجشع عالمي: أصغر
    # مسافة مركز أولًا.
    resampled = [[{"kind": c["kind"],
                   "points": _resample(c["points"], points)}
                  for c in side] for side in sides]
    for side in resampled:
        for contour in side:
            contour["centroid"] = _centroid(contour["points"])
    candidates = []
    for i, a in enumerate(resampled[0]):
        for j, b in enumerate(resampled[1]):
            if a["kind"] != b["kind"]:
                continue
            candidates.append((math.hypot(
                a["centroid"][0] - b["centroid"][0],
                a["centroid"][1] - b["centroid"][1]), i, j))
    pairs, used_a, used_b = [], set(), set()
    for _dist, i, j in sorted(candidates):
        if i not in used_a and j not in used_b:
            used_a.add(i)
            used_b.add(j)
            pairs.append((i, j))
    tracks = []
    for i, j in sorted(pairs):
        a, b = resampled[0][i], resampled[1][j]
        tracks.append({
            "kind": a["kind"], "paired": True,
            "from": a["points"],
            "to": _align(a["points"], b["points"])})
    for i, a in enumerate(resampled[0]):
        if i not in used_a:
            tracks.append({
                "kind": a["kind"], "paired": False,
                "from": a["points"],
                "to": [list(a["centroid"])] * points})
    for j, b in enumerate(resampled[1]):
        if j not in used_b:
            tracks.append({
                "kind": b["kind"], "paired": False,
                "from": [list(b["centroid"])] * points,
                "to": b["points"]})
    frames, ink_areas, centroids = [], [], []
    for k in ks:
        eased = k * k * (3 - 2 * k)
        contours = []
        for track in tracks:
            pts = [[round(a[0] + (b[0] - a[0]) * eased, 2),
                    round(a[1] + (b[1] - a[1]) * eased, 2)]
                   for a, b in zip(track["from"],
                                   track["to"])]
            contours.append({"kind": track["kind"],
                             "paired": track["paired"],
                             "points": pts})
        ink = _fill(contours, width, height)
        area = sum(ink)
        ink_areas.append(area)
        if area:
            cx = sum(i % width for i, v in enumerate(ink)
                     if v) / area
            cy = sum(i // width for i, v in enumerate(ink)
                     if v) / area
        else:
            cx, cy = width / 2.0, height / 2.0
        centroids.append([round(cx, 2), round(cy, 2)])
        frames.append({"k": k, "contours": contours,
                       "ink_area": area,
                       "centroid": centroids[-1]})
    diag = math.hypot(width, height)
    endpoint_iou = [
        round(_iou(_fill(frames[0]["contours"],
                         width, height), placed[0]), 4),
        round(_iou(_fill(frames[-1]["contours"],
                         width, height), placed[1]), 4)]
    max_travel = max(
        (math.hypot(b[0] - a[0], b[1] - a[1])
         for track in tracks
         for a, b in zip(track["from"], track["to"])),
        default=0.0)
    facts = {
        "words": words, "points": points, "size": size,
        "ks": ks, "canvas": [width, height],
        "contours_from": {
            kind: sum(1 for c in sides[0]
                      if c["kind"] == kind)
            for kind in ("outer", "hole")},
        "contours_to": {
            kind: sum(1 for c in sides[1]
                      if c["kind"] == kind)
            for kind in ("outer", "hole")},
        "paired": len(pairs),
        "unpaired": len(tracks) - len(pairs),
        "frames": frames,
        "ink_areas": ink_areas,
        "area_ratio_min": round(
            min(ink_areas)
            / max(ink_areas[0], ink_areas[-1], 1), 4),
        "endpoint_iou": endpoint_iou,
        "centroid_travel": round(math.hypot(
            centroids[-1][0] - centroids[0][0],
            centroids[-1][1] - centroids[0][1]) / diag, 4),
        "max_point_travel": round(max_travel / diag, 4),
        "status": "completed"}
    canon = {"words": words, "points": points,
             "size": size, "ks": ks,
             "frames": [[c["points"]
                         for c in f["contours"]]
                        for f in frames]}
    facts["sha256"] = hashlib.sha256(json.dumps(
        canon, ensure_ascii=False,
        sort_keys=True).encode("utf-8")).hexdigest()
    return facts


def glyphmorph_png_bytes(words, points=64, size=160,
                         ks=(0.0, 0.25, 0.5, 0.75, 1.0)):
    """شريط PNG لإطارات التحويل (حبر على ورق، k تحت كل
    إطار)؛ إطاراته تهشّ إلى glyphmorph_frames(...)["sha256"]
    لنفس المدخلات."""
    from PIL import Image, ImageDraw
    facts = glyphmorph_frames(words, points, size, ks)
    width, height = facts["canvas"]
    strip = Image.new(
        "RGB", (width * len(facts["frames"]), height + 28),
        (245, 243, 238))
    draw = ImageDraw.Draw(strip)
    for i, frame in enumerate(facts["frames"]):
        ink = _fill(frame["contours"], width, height)
        tile = Image.new("RGB", (width, height),
                         (255, 255, 255))
        tile_px = tile.load()
        for pos, value in enumerate(ink):
            if value:
                tile_px[pos % width, pos // width] = \
                    (90, 30, 60)
        strip.paste(tile, (i * width, 0))
        draw.text((i * width + 12, height + 8),
                  "k=%.2f" % frame["k"], fill=(40, 40, 40))
    buffer = io.BytesIO()
    strip.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = d.get("source") if isinstance(d, dict) else None
    words = d.get("words") if isinstance(d, dict) else None
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    points = d.get("points", 64) if isinstance(d, dict) else 64
    size = d.get("size", 160) if isinstance(d, dict) else 160
    ks = d.get("ks", (0.0, 0.25, 0.5, 0.75, 1.0)) \
        if isinstance(d, dict) else (0.0, 1.0)
    complete = True
    facts = {"words": words,
             "endpoint_iou": rendered.get("endpoint_iou"),
             "ink_areas": rendered.get("ink_areas"),
             "max_point_travel":
                 rendered.get("max_point_travel"),
             "centroid_travel":
                 rendered.get("centroid_travel"),
             "paired": rendered.get("paired"),
             "unpaired": rendered.get("unpaired"),
             "sha256": rendered.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("glyphmorph-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    label = source.get("label") or source.get("name") \
        if isinstance(source, dict) else source
    if not str(label or "").strip():
        add("glyphmorph-source-undeclared", "error",
            "word source not declared",
            "declare source (line the words come from)",
            "declared")
        complete = False
    words_ok = True
    if not isinstance(words, (list, tuple)) or len(words) < 2:
        add("glyphmorph-words-undeclared", "error",
            "need two words to morph between",
            "declare words [from_word, to_word]", "words")
        complete = False
        words_ok = False
    else:
        try:
            _word_pair(words)
        except ValueError as exc:
            code = ("glyphmorph-same-word"
                    if "differ" in str(exc)
                    else "glyphmorph-word-invalid")
            add(code, "error", str(exc),
                "two different whole words, no whitespace",
                "words")
            complete = False
            words_ok = False
    if words_ok:
        try:
            proof = glyphmorph_frames(words, points, size, ks)
        except (ValueError, TypeError) as exc:
            proof = None
            add("glyphmorph-invalid-input", "error",
                "words/points/size/ks invalid: %s" % exc,
                "fix inputs inside budgets", "contours")
            complete = False
        if proof is not None:
            if rendered.get("sha256") != proof["sha256"]:
                add("glyphmorph-rendered-mismatch", "error",
                    "shipped frames are not the re-derived "
                    "word morph",
                    "ship glyphmorph_frames(...) verbatim",
                    "output")
                complete = False
            worst_iou = min(proof["endpoint_iou"])
            if worst_iou < GLYPHMORPH_IOU_FLOOR:
                add("glyphmorph-endpoint-iou-low", "error",
                    "endpoint frame IoU %.3f vs its source "
                    "word; the word no longer reads"
                    % worst_iou,
                    "raise points or size so k=0/k=1 land "
                    "on the words", "endpoints")
            elif worst_iou < GLYPHMORPH_IOU_WARN:
                add("glyphmorph-endpoint-iou-thin", "warning",
                    "endpoint IoU %.3f is thin" % worst_iou,
                    "more points would land closer",
                    "endpoints")
            if proof["max_point_travel"] \
                    > GLYPHMORPH_TRAVEL_WARN:
                add("glyphmorph-travel-large", "warning",
                    "a contour point travels %.0f%% of the "
                    "canvas diagonal"
                    % (proof["max_point_travel"] * 100),
                    "words far apart in shape; check the "
                    "in-betweens read", "motion")
            if proof["area_ratio_min"] < GLYPHMORPH_AREA_MIN:
                add("glyphmorph-area-swing", "warning",
                    "thinnest frame keeps %.0f%% of the "
                    "endpoint ink" % (
                        proof["area_ratio_min"] * 100),
                    "ink collapses mid-morph; check k=0.5",
                    "motion")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in GLYPHMORPH_STATUSES:
            add("glyphmorph-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly", "output")
            complete = False
        elif status == "failed":
            add("glyphmorph-output-failed", "error",
                "the glyph-morph job failed",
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
                "code": "glyphmorph-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "glyphmorph-accept-unknown-code",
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


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("glyphmorph bundle must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) \
        else {}
    rendered = dict(d.get("rendered") or {})
    accepted = []
    for a in d.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": d.get("source"),
            "words": d.get("words"),
            "points": d.get("points", 64),
            "size": d.get("size", 160),
            "ks": d.get("ks", (0.0, 0.25, 0.5, 0.75, 1.0)),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def glyphmorph_plan(d):
    """خطط بوابة تحويل الكلمة. ``d`` هي {"film": {"name"},
    "source": <label>, "words": [from, to], "points",
    "size", "ks", "rendered": <glyphmorph_frames output>,
    "status", "accepted": [...]}. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتثبتًا (إطارات وIoU طرفين وهاش معاد
    اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "glyphmorph", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "glyphmorph_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "glyphmorph_verified": verified,
        "facts": facts})
    return normalised


def glyphmorph_check(plan):
    """تحقق من قاموس :func:`glyphmorph_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "glyphmorph":
        raise ValueError("not a glyphmorph_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "glyphmorph_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "glyphmorph_verified": verified,
            "facts": facts,
            "coverage": glyphmorph_coverage()}


def glyphmorph_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = glyphmorph_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = glyphmorph_text(plan)
    return result


def glyphmorph_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = glyphmorph_check(plan)
    lines = ["glyphmorph: %d error(s), %d warning(s), "
             "glyphmorph_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["glyphmorph_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def glyphmorph_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    glyphmorph_frames/png_bytes تشكّلان وتتتبعان وتزوّجان
    وتستكملان الخطوط الحقيقية؛ أن تُقرأ الوسائط خطًا يبقى
    عملًا بشريًا."""
    pipeline = [
        ("declared", "covered",
         "film and source declared"),
        ("words", "covered",
         "whole shaped words, never per-letter"),
        ("contours", "covered",
         "outer/hole pairing by centroid"),
        ("endpoints", "covered",
         "endpoint IoU vs source masks"),
        ("motion", "covered",
         "travel + ink-area curve"),
        ("output", "covered", "frames re-derived, sha"),
    ]
    return {"total": len(GLYPHMORPH_GUARANTEES),
            "enforced": len(GLYPHMORPH_GUARANTEES),
            "guarantees": [g[0]
                           for g in GLYPHMORPH_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words, points?, size?, ks?, film,
    source} فيُبنى التحويل هنا (mode: "measure")؛ بلا مخرج
    وبلا كلمات تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("glyphmorph needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("words"):
            raise ValueError(
                "glyphmorph needs rendered, or words")
        bundle["rendered"] = glyphmorph_frames(
            bundle["words"], bundle.get("points", 64),
            bundle.get("size", 160),
            bundle.get("ks", (0.0, 0.25, 0.5, 0.75, 1.0)))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = glyphmorph_report(glyphmorph_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تحويل كلمة عربية مشكولة كاملة إلى أخرى: "
        "تُرسم الكلمتان بـ RAQM على Amiri-Bold (أبدًا "
        "حرفًا حرفًا)، تُتتبع خطوط الحبر الخارجية "
        "والثقوب وتُعاد عيّنتها بطول القوس وتُزوَّج "
        "بأقرب مركز (وبلا زوج ينمو من نقطة/ينكمش "
        "إليها)، وتُقاس أمانة الطرفين IoU ومنحنى الحبر "
        "وسفر النقاط بهاش مثبّت — بخلاف تحويل مضلع "
        "واحد، هذه تحوّل كلمة كاملة متعددة الخطوط "
        "وتثبت أن طرفيها يُقرآن",
        "film{name}, source, words[from,to], points?, "
        "size?, ks?, rendered? | words, accepted?"),
}
