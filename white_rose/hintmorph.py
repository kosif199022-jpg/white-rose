"""
بوابة مورف أشكال بتلميحات شكل (film.hintmorph).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
دلتا القلم الحي ``350b3e7``: ``morph_shapes`` مع
``hints`` في ``film_check.py`` و``shape_hint_check``
في ``motion_tracks.py``. المضيف كما دوّنه القلم
حرفيًا: نموذج تلميحات الشكل في AniCraft/Animate
(shape hints model) — «from scratch» عنده، ولم يُدوَّن
قرب الكود أي رخصة مضيف صريحة (لا MIT ولا غيرها)،
فلا يُدّعى هنا أي رخصة مضيف: عقد النمط فقط، وقيمة
``hintmorph_licence.code`` هي ``"contract-only"``
موثّقةً لهذا السبب، ولا كود ولا رسم منسوخ. المحرّك
يُعيد أخذ عيّنات المحيطين بطول القوس مقسّمًا عند
التلميحات: كل تلميح كسر محيطي ``[src_frac, dst_frac]``
في [0, 1) يثبّت نقطة من الشكل الأول على نقطة من
الثاني بنفس الفهرس في الطرفين، والنقاط بين تلميحين
تتوزع على الامتداد المقابل فقط فلا يلتوي عضو على
غيره، والإطارات استيفاء smoothstep بين الطرفين
المثبّتين. التلميحات يجب أن تجري بنفس الترتيب
الدائري على المحيطين وأن يتفق اتجاه اللف، وإلا
حُظرت. هذا يتجاوز محاذاة أقل سفر عمدًا: مراسلة
الرسّام تغلب الأقصر.

الفرق عن القدرات القريبة: ``motion.shape_morph``
(``gates_morph.py``) يحوّل مضلّعًا إلى مضلّع بمحاذاة
أقل سفر وبلا تلميحات أصلًا، فلا يستطيع تثبيت رأس
نجمة على نقطة بعينها؛ hintmorph يثبّت نقاط التلميح
(``hint_error`` مقاس = 0) ويحصر كل امتداد بين
تلميحين في مقابله ويتجاوز أقل سفر. و``film.glyphmorph``
يحوّل كلمة عربية مشكولة كاملة بخطوط حبر وثقوب
مزوّجة بأقرب مركز، لا مضلّعين معلنين بتلميحات كسرية.

- :func:`hintmorph_point_at` نقطة عند كسر محيطي.
- :func:`hintmorph_resample` عيّنات الطرفين المثبّتة.
- :func:`hintmorph_morph` مورف كامل بإطارات وحقائق.
- :func:`hintmorph_frames` مورف حزمة معلنة.
- :func:`hintmorph_sheet_pixels` بكسلات ورقة الإطارات.
- :func:`hintmorph_sheet_bytes` ورقة PNG الحقيقية.
- :func:`hintmorph_spec_text` مواصفة JSON القانونية.
- :func:`hintmorph_measure` قياسات الهبوط والطوبولوجيا.
- :func:`hintmorph_outputs` المخرجات وبصماتها.
- :func:`hintmorph_compile` تجميع العقد وحكمه.
- :func:`hintmorph_manifest_text` بيان العقد.
- :func:`hintmorph_export_json_text` تصدير JSON.
- :func:`hintmorph_export_csv_text` تصدير CSV.
- :func:`hintmorph_demo_bundle` حزمة العرض الواقعية.
البوابة ``hintmorph_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem, from,
to, hints, points, frames, canvas, bg, ink,
constraints, renderer, hintmorph_licence, account,
telemetry, api_key, remote_asset, measures, outputs,
compile_hash, rendered, status, accepted} باثنتي
عشرة ضمانة. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعد البصمة
بالمشترك. تحذير واحد خاص بالوردة: سقف خطأ تلميح
معلن أكبر من 10 بوحدة x10000 (أي 0.1٪ من القطر)
يسمح بانحراف مرئي عن التثبيت فتحذّر (القلم لا
تحذير عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف AniCraft/Animate كما دوّنه القلم
نموذج تلميحات فقط بلا رخصة مدوّنة، ومحرّره وعيناته
تبقى خارجًا؛ البوابة تثبّت وتحوّل وتقيس وتحكم هنا
محليًا فقط، ولا يُدّعى أن المضيف شُغّل، ولا أن
الإطارات الوسيطة جميلة — ذلك حكم بشري.
"""
import bisect
import csv
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.hintmorph"

HINTMORPH_GUARANTEES = (
    ("hints", "hints are perimeter fractions in [0, 1) "
     "running in the same circular order on both "
     "outlines, wound the same way; crossing, repeated "
     "or out-of-range hints block"),
    ("pinned", "every hinted point shares one index in "
     "both resamples and lands exactly on its pinned "
     "target; measured hint_error is zero"),
    ("stretch", "points between two hints spread only "
     "over the matching stretch of each outline, so a "
     "feature cannot twist onto the wrong part and the "
     "animator's correspondence overrides least travel"),
    ("endpoints", "the first frame is the pinned source "
     "resample and the last is the pinned target "
     "resample, endpoint error measured zero"),
    ("frames", "frames ease source to target by "
     "smoothstep, one shared point count throughout, "
     "mid frame halfway home"),
    ("topology", "no frame self-intersects and no frame "
     "collapses under 35 percent of the larger endpoint "
     "area"),
    ("measure", "hint count, hint and endpoint error, "
     "crossings, thinnest area, largest step and sheet "
     "ink are measured from the real frames, not "
     "declared"),
    ("limits", "declared limits are measured: hints at "
     "or above their floor, hint error, crossings and "
     "step at or under their ceilings, thinnest area "
     "at or above its floor"),
    ("deterministic", "morphing the same bundle twice "
     "gives byte-identical sheet and spec outputs"),
    ("licence", "contract-only; the Pen documented no "
     "host licence for the AniCraft/Animate shape-hints "
     "model, so none is claimed and no code is copied"),
    ("local", "morphing and checks run locally; no "
     "account, telemetry or hosted editor"),
    ("ship", "sheet and spec shipped verbatim and "
     "hashed; hashes recompute from the real bytes"))
HINTMORPH_STATUSES = ("completed", "failed")
HINTMORPH_LOCAL = ("local", "mock", "living-pen",
                   "hintmorph-local", "browser-local")
HINTMORPH_AREA_MIN_X100 = 35

_hintmorph_hash = _gate_hash


def _colour(value, what):
    if (not isinstance(value, (list, tuple)) or len(value) != 4
            or any(isinstance(c, bool) or not isinstance(c, int)
                   or c < 0 or c > 255 for c in value)):
        raise ValueError("%s %r; RGBA ints 0-255 only"
                         % (what, value))
    return tuple(value)


def _polygon(value, what):
    if not isinstance(value, (list, tuple)) or len(value) < 3:
        raise ValueError("%s polygon of >=3 points required"
                         % what)
    pts = []
    for item in value:
        if not isinstance(item, (list, tuple)) \
                or len(item) != 2:
            raise ValueError("%s point %r; [x, y] only"
                             % (what, item))
        coords = []
        for v in item:
            if isinstance(v, bool) \
                    or not isinstance(v, (int, float)) \
                    or not math.isfinite(float(v)):
                raise ValueError("%s coord %r; finite number "
                                 "only" % (what, v))
            coords.append(float(v))
        pts.append((coords[0], coords[1]))
    if len(pts) > 3 and pts[0] == pts[-1]:
        pts.pop()
    if len(pts) < 3 or _signed_area(pts) == 0:
        raise ValueError("%s polygon is degenerate" % what)
    if _crossings(pts):
        raise ValueError("%s polygon self-intersects" % what)
    return pts


def _signed_area(pts):
    return 0.5 * sum(
        pts[i][0] * pts[(i + 1) % len(pts)][1]
        - pts[(i + 1) % len(pts)][0] * pts[i][1]
        for i in range(len(pts)))


def _crossings(pts):
    def orient(a, b, c):
        return ((b[0] - a[0]) * (c[1] - a[1])
                - (b[1] - a[1]) * (c[0] - a[0]))
    n = len(pts)
    total = 0
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            c, d = pts[j], pts[(j + 1) % n]
            s1, s2 = orient(c, d, a), orient(c, d, b)
            s3, s4 = orient(a, b, c), orient(a, b, d)
            if (s1 and s2 and s3 and s4
                    and (s1 > 0) != (s2 > 0)
                    and (s3 > 0) != (s4 > 0)):
                total += 1
    return total


def _cumulative(pts):
    cumulative = [0.0]
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        cumulative.append(cumulative[-1] + math.hypot(
            b[0] - a[0], b[1] - a[1]))
    if cumulative[-1] <= 0:
        raise ValueError("polygon has zero perimeter")
    return cumulative


def hintmorph_point_at(poly, frac):
    """نقطة عند كسر محيطي ``frac`` (يلتف) من مضلّع
    مغلق، بالمشي على حوافه بطول القوس."""
    pts = _polygon(poly, "outline")
    if isinstance(frac, bool) \
            or not isinstance(frac, (int, float)) \
            or not math.isfinite(float(frac)):
        raise ValueError("frac %r; finite number only"
                         % (frac,))
    return _point_at(pts, _cumulative(pts), frac)


def _point_at(pts, cumulative, frac):
    target = (float(frac) % 1.0) * cumulative[-1]
    idx = bisect.bisect_right(cumulative, target) - 1
    idx = min(idx, len(pts) - 1)
    a, b = pts[idx], pts[(idx + 1) % len(pts)]
    seg = cumulative[idx + 1] - cumulative[idx]
    f = 0.0 if seg == 0 else (target - cumulative[idx]) / seg
    f = min(1.0, max(0.0, f))
    return [a[0] + (b[0] - a[0]) * f,
            a[1] + (b[1] - a[1]) * f]


def _validate_hints(hints):
    """تلميحات مرتّبة بالمصدر ومفكوكة الالتفاف:
    ``(src_fracs, dst_fracs)`` متزايدة تمامًا ومداها
    أقل من دورة. التلميحات المتقاطعة أو المكررة أو
    خارج [0, 1) ترفع ValueError."""
    if not isinstance(hints, (list, tuple)) or not hints:
        raise ValueError("hints must be a non-empty list of "
                         "[src_frac, dst_frac] pairs")
    pairs = []
    for hint in hints:
        if not isinstance(hint, (list, tuple)) \
                or len(hint) != 2:
            raise ValueError("each hint is a [src, dst] pair")
        pair = []
        for value in hint:
            if isinstance(value, bool) \
                    or not isinstance(value, (int, float)) \
                    or not math.isfinite(float(value)) \
                    or not 0.0 <= value < 1.0:
                raise ValueError(
                    "hint fractions must be numbers in [0, 1)")
            pair.append(float(value))
        pairs.append(pair)
    if len({p[0] for p in pairs}) != len(pairs) \
            or len({p[1] for p in pairs}) != len(pairs):
        raise ValueError("hint fractions must not repeat")
    ordered = sorted(pairs, key=lambda p: p[0])
    src = [p[0] for p in ordered]
    dst = [ordered[0][1]]
    for _s, d_frac in ordered[1:]:
        nxt = d_frac
        while nxt <= dst[-1]:
            nxt += 1.0
        dst.append(nxt)
    if dst[-1] - dst[0] >= 1.0:
        raise ValueError(
            "hints must keep the same circular order on "
            "both outlines (crossing hints would twist "
            "the morph)")
    return src, dst


def hintmorph_resample(from_pts, to_pts, points, hints):
    """عيّنات الطرفين بتقسيم مشترك عند التلميحات:
    كل تلميح يهبط على نفس الفهرس في الطرفين، والنقاط
    بين تلميحين تتوزع على الامتداد المقابل فقط (العدد
    بوزن الامتداد الأطول، أكبر باقٍ حتمي). يعيد
    ``(source, target, hint_indices)``."""
    src_poly = _polygon(from_pts, "from")
    dst_poly = _polygon(to_pts, "to")
    if (_signed_area(src_poly) > 0) \
            != (_signed_area(dst_poly) > 0):
        raise ValueError(
            "hinted morph needs both outlines wound the "
            "same way; reverse one outline or drop the "
            "hints")
    if isinstance(points, bool) \
            or not isinstance(points, int) or points < 3:
        raise ValueError("points int >= 3 required")
    src_fracs, dst_fracs = _validate_hints(hints)
    count = len(src_fracs)
    if points < count:
        raise ValueError("points must cover every hint")
    gaps = []
    for i in range(count):
        nxt = (i + 1) % count
        wrap = 1.0 if nxt == 0 else 0.0
        gaps.append((src_fracs[nxt] + wrap - src_fracs[i],
                     dst_fracs[nxt] + wrap - dst_fracs[i]))
    weights = [max(s_gap, d_gap) for s_gap, d_gap in gaps]
    total_w = sum(weights)
    raw = [points * w / total_w for w in weights]
    counts = [max(1, int(r)) for r in raw]
    while sum(counts) > points:
        cand = [i for i in range(count) if counts[i] > 1]
        i = max(cand, key=lambda j: (counts[j] - raw[j], -j))
        counts[i] -= 1
    while sum(counts) < points:
        i = max(range(count),
                key=lambda j: (raw[j] - counts[j], -j))
        counts[i] += 1
    src_cum = _cumulative(src_poly)
    dst_cum = _cumulative(dst_poly)
    source, target, indices = [], [], []
    for i in range(count):
        indices.append(len(source))
        s_gap, d_gap = gaps[i]
        for j in range(counts[i]):
            f = j / counts[i]
            source.append(_point_at(
                src_poly, src_cum, src_fracs[i] + s_gap * f))
            target.append(_point_at(
                dst_poly, dst_cum, dst_fracs[i] + d_gap * f))
    return source, target, indices


def hintmorph_morph(from_pts, to_pts, points=64, frames=9,
                    hints=None):
    """مورف مثبّت بالتلميحات: عيّنات بطول القوس
    مقسّمة عند التلميحات ثم إطارات smoothstep.
    ``hints`` إلزامية هنا (بلا تلميحات هذا عمل
    ``motion.shape_morph``). يعيد الإطارات والطرفين
    وفهارس التلميحات وحقائق مقاسة؛ مدخل فاسد يرفع."""
    if isinstance(frames, bool) \
            or not isinstance(frames, int) or frames < 3:
        raise ValueError("frames int >= 3 required")
    if isinstance(points, bool) \
            or not isinstance(points, int) or points < 8:
        raise ValueError("points int >= 8 required")
    if hints is None:
        raise ValueError("hints required; unhinted morph "
                         "is motion.shape_morph")
    source, target, indices = hintmorph_resample(
        from_pts, to_pts, points, hints)
    out = []
    for k in range(frames):
        t = k / (frames - 1)
        eased = t * t * (3 - 2 * t)
        out.append([[a[0] + (b[0] - a[0]) * eased,
                     a[1] + (b[1] - a[1]) * eased]
                    for a, b in zip(source, target)])
    src_fracs, dst_fracs = _validate_hints(hints)
    diag = _diag(out)
    hint_error = 0.0
    src_poly = _polygon(from_pts, "from")
    dst_poly = _polygon(to_pts, "to")
    src_cum, dst_cum = _cumulative(src_poly), \
        _cumulative(dst_poly)
    for idx, s_frac, d_frac in zip(indices, src_fracs,
                                   dst_fracs):
        for frame, poly, cum, frac in (
                (out[0], src_poly, src_cum, s_frac),
                (out[-1], dst_poly, dst_cum, d_frac)):
            want = _point_at(poly, cum, frac)
            got = frame[idx]
            hint_error = max(hint_error, math.hypot(
                got[0] - want[0], got[1] - want[1]))
    facts = _facts(out, source, target)
    facts["hint_count"] = len(indices)
    facts["hint_error"] = hint_error / diag
    return {"frames": out, "source": source,
            "target": target, "hint_indices": indices,
            "facts": facts}


def _diag(frames):
    pts = [p for frame in frames for p in frame]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return max(math.hypot(max(xs) - min(xs),
                          max(ys) - min(ys)), 1e-9)


def _facts(frames, source, target):
    diag = _diag(frames)
    areas = [abs(_signed_area([tuple(p) for p in f]))
             for f in frames]
    base = max(abs(_signed_area([tuple(p) for p in source])),
               abs(_signed_area([tuple(p) for p in target])),
               1e-9)
    step_max = 0.0
    for a, b in zip(frames, frames[1:]):
        for p, q in zip(a, b):
            step_max = max(step_max, math.hypot(
                q[0] - p[0], q[1] - p[1]))
    endpoint = 0.0
    for frame, ref in ((frames[0], source),
                       (frames[-1], target)):
        for p, q in zip(frame, ref):
            endpoint = max(endpoint, math.hypot(
                p[0] - q[0], p[1] - q[1]))
    return {"frame_count": len(frames),
            "point_count": len(frames[0]),
            "diag": diag,
            "endpoint_error": endpoint / diag,
            "area_ratio_min": min(areas) / base,
            "self_intersections": sum(
                _crossings([tuple(p) for p in f])
                for f in frames),
            "step_max": step_max / diag}


def _spec(bundle):
    """تحليل الحزمة والتحقق منها: مضلّعان وتلميحات
    ونقاط وإطارات ولوحة وألوان."""
    src = _polygon(bundle.get("from"), "from")
    dst = _polygon(bundle.get("to"), "to")
    hints = bundle.get("hints")
    src_fracs, dst_fracs = _validate_hints(hints)
    if (_signed_area(src) > 0) != (_signed_area(dst) > 0):
        raise ValueError(
            "hinted morph needs both outlines wound the "
            "same way; reverse one outline or drop the "
            "hints")
    points, frames = bundle.get("points"), bundle.get("frames")
    for label, v, lo, hi in (("points", points, 8, 512),
                             ("frames", frames, 3, 60)):
        if isinstance(v, bool) or not isinstance(v, int) \
                or not lo <= v <= hi:
            raise ValueError("%s %r; int %d-%d only"
                             % (label, v, lo, hi))
    if points < len(src_fracs):
        raise ValueError("points must cover every hint")
    canvas = bundle.get("canvas") or {}
    w, h = canvas.get("w"), canvas.get("h")
    for label, v in (("canvas.w", w), ("canvas.h", h)):
        if isinstance(v, bool) or not isinstance(v, int) \
                or not 32 <= v <= 512:
            raise ValueError("%s %r; int 32-512 only"
                             % (label, v))
    bg = _colour(bundle.get("bg"), "bg")
    ink = _colour(bundle.get("ink"), "ink")
    return (src, dst, hints, src_fracs, dst_fracs,
            points, frames, w, h, bg, ink)


def hintmorph_frames(bundle):
    """مورف الحزمة المعلنة: إطارات وطرفان وفهارس
    تلميح وحقائق مقاسة."""
    spec = _spec(bundle)
    return hintmorph_morph(spec[0], spec[1], spec[5],
                           spec[6], spec[2])


def _draw_tile(spec, frame, hint_indices, bounds):
    _src, _dst, _h, _sf, _df, _p, _f, w, h, bg, ink = spec
    pixels = [[bg] * w for _ in range(h)]
    min_x, min_y, span_x, span_y = bounds
    scale = min((w - 16) / span_x, (h - 16) / span_y)

    def place(p):
        return (8 + (p[0] - min_x) * scale
                + (w - 16 - span_x * scale) / 2,
                8 + (p[1] - min_y) * scale
                + (h - 16 - span_y * scale) / 2)

    def plot(x, y, r=1):
        for py in range(int(round(y)) - r,
                        int(round(y)) + r + 1):
            for px in range(int(round(x)) - r,
                            int(round(x)) + r + 1):
                if 0 <= px < w and 0 <= py < h:
                    pixels[py][px] = ink

    placed = [place(p) for p in frame]
    for i in range(len(placed)):
        a, b = placed[i], placed[(i + 1) % len(placed)]
        steps = max(1, int(math.hypot(b[0] - a[0],
                                      b[1] - a[1]) * 2))
        for j in range(steps + 1):
            f = j / steps
            plot(a[0] + (b[0] - a[0]) * f,
                 a[1] + (b[1] - a[1]) * f, 1)
    for idx in hint_indices:
        plot(placed[idx][0], placed[idx][1], 2)
    return pixels


def _tiles(bundle):
    spec = _spec(bundle)
    sol = hintmorph_frames(bundle)
    pts = [p for frame in sol["frames"] for p in frame]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    bounds = (min(xs), min(ys),
              max(max(xs) - min(xs), 1e-9),
              max(max(ys) - min(ys), 1e-9))
    return spec, sol, [_draw_tile(spec, frame,
                                  sol["hint_indices"],
                                  bounds)
                       for frame in sol["frames"]]


def hintmorph_sheet_pixels(bundle):
    """الورقة كلها: بلاطات الإطارات جنبًا إلى جنب
    بفجوة 4 بكسلات فوق الخلفية، ونقاط التلميح
    معلّمة أكبر."""
    spec, _sol, tiles = _tiles(bundle)
    w, h, bg = spec[7], spec[8], spec[9]
    gap = 4
    width = len(tiles) * w + (len(tiles) - 1) * gap
    pixels = [[bg] * width for _ in range(h)]
    for i, tile in enumerate(tiles):
        ox = i * (w + gap)
        for y in range(h):
            pixels[y][ox:ox + w] = tile[y]
    return pixels


def _png(pixels):
    from PIL import Image
    img = Image.new("RGBA", (len(pixels[0]), len(pixels)))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def hintmorph_sheet_bytes(bundle):
    """ورقة PNG الحقيقية."""
    return _png(hintmorph_sheet_pixels(bundle))


def hintmorph_spec_text(bundle):
    """مواصفة JSON القانونية: شكلان وتلميحات ونقاط
    وإطارات ولوحة وألوان وحدود."""
    body = {key: bundle.get(key) for key in (
        "title", "from", "to", "hints", "points",
        "frames", "canvas", "bg", "ink", "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def hintmorph_measure(bundle):
    """قياسات معادة من الإطارات والورقة المرسومة
    فعلًا: عدد التلميحات وخطأ هبوطها وحصر الامتداد
    وخطأ الطرفين والتقاطعات وأرقّ مساحة وأكبر خطوة
    وحبر كل إطار."""
    spec, sol, tiles = _tiles(bundle)
    _src, _dst, _h, src_fracs, dst_fracs, points, \
        frames, w, h, bg, _ink = spec
    facts = sol["facts"]
    # حصر الامتداد مقاس: كل نقطة بين تلميحين تقع على
    # كسرها داخل الامتداد المقابل في الطرفين معًا.
    stretch_ok = 1
    src_cum = _cumulative(spec[0])
    dst_cum = _cumulative(spec[1])
    indices = sol["hint_indices"]
    count = len(indices)
    for i in range(count):
        start = indices[i]
        end = indices[(i + 1) % count] \
            if i + 1 < count else points
        nxt = (i + 1) % count
        wrap = 1.0 if nxt == 0 else 0.0
        s_gap = src_fracs[nxt] + wrap - src_fracs[i]
        d_gap = dst_fracs[nxt] + wrap - dst_fracs[i]
        span = end - start
        for j in range(span):
            f = j / span
            want_src = _point_at(
                spec[0], src_cum, src_fracs[i] + s_gap * f)
            want_dst = _point_at(
                spec[1], dst_cum, dst_fracs[i] + d_gap * f)
            if sol["source"][start + j] != want_src \
                    or sol["target"][start + j] != want_dst:
                stretch_ok = 0
    smoothstep_ok = 1
    for k, frame in enumerate(sol["frames"]):
        t = k / (frames - 1)
        eased = t * t * (3 - 2 * t)
        for p, a, b in zip(frame, sol["source"],
                           sol["target"]):
            if abs(p[0] - (a[0] + (b[0] - a[0]) * eased)) \
                    > 1e-9 \
                    or abs(p[1] - (a[1]
                                   + (b[1] - a[1]) * eased)) \
                    > 1e-9:
                smoothstep_ok = 0
    ink_counts = [sum(1 for row in tile for px in row
                      if px != bg) for tile in tiles]
    return {
        "hint_count": facts["hint_count"],
        "points": points, "frames": frames,
        "hint_error_x10000":
            int(round(facts["hint_error"] * 10000)),
        "endpoint_error_x10000":
            int(round(facts["endpoint_error"] * 10000)),
        "stretch_ok": stretch_ok,
        "smoothstep_ok": smoothstep_ok,
        "self_intersections": facts["self_intersections"],
        "area_ratio_min_x100":
            int(round(facts["area_ratio_min"] * 100)),
        "step_max_x10000":
            int(round(facts["step_max"] * 10000)),
        "ink_min": min(ink_counts), "ink_max": max(ink_counts),
        "canvas_w": w, "canvas_h": h,
        "img_w": frames * w + (frames - 1) * 4,
        "img_h": h}


def hintmorph_outputs(bundle):
    """ورقة ومواصفة، بصمات معادة من البايتات
    والنصوص الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _hintmorph_hash(
                      hintmorph_sheet_bytes(bundle).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _hintmorph_hash(
                     hintmorph_spec_text(bundle))}}


def hintmorph_compile(title, bundle):
    """تجميع العقد: تلميحات وإطارات وخطأ تلميح."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = hintmorph_measure(bundle)
    body = {"title": title, "hint_count": m["hint_count"],
            "points": m["points"], "frames": m["frames"],
            "hint_error_x10000": m["hint_error_x10000"],
            "outputs": {k: v["file"] for k, v in
                        hintmorph_outputs(bundle).items()}}
    body["compile_hash"] = _hintmorph_hash(body)
    return body


def _hintmorph_compile_bundle(b):
    return hintmorph_compile(b.get("title"), b)


def hintmorph_manifest_text(bundle):
    """بيان العقد: تلميحات وإطارات وخطأ تلميح ومخرجات."""
    compiled = _hintmorph_compile_bundle(bundle)
    outputs = hintmorph_outputs(bundle)
    lines = ["hintmorph %s" % compiled["title"],
             "hints %d points %d frames %d "
             "hint_error_x10000 %d"
             % (compiled["hint_count"], compiled["points"],
                compiled["frames"],
                compiled["hint_error_x10000"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def hintmorph_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def hintmorph_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = hintmorph_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _hintmorph_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("hintmorph-invalid-input", "error",
            "hintmorph bundle must be a dict",
            "declare a hintmorph bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("hintmorph-board-undeclared", "error",
            "hintmorph name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("hintmorph-licence", "error",
            "licence %r is not contract-only "
            "(AniCraft/Animate shape-hints model as the "
            "Pen documented it, from scratch, no host "
            "licence recorded near the code; house "
            "pattern contract-only, host editor outside, "
            "no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = hintmorph_measure(d)
        _spec(d)
    except (ValueError, TypeError, IndexError,
            KeyError, AttributeError) as exc:
        add("hintmorph-hints", "error",
            "hinted morph does not hold: %s" % exc,
            "pin hints in the same circular order on "
            "both outlines, fractions in [0, 1), same "
            "winding", "hints")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("hintmorph-measure", "error",
                "measures declare %s=%r, frames measure %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "measure")
    if m["hint_error_x10000"]:
        add("hintmorph-pinned", "error",
            "hint landing misses by %d (x10000 of the "
            "diagonal); hinted points must land exactly "
            "on their pinned targets"
            % m["hint_error_x10000"],
            "share one index per hint in both resamples",
            "pinned")
    if not m["stretch_ok"]:
        add("hintmorph-stretch", "error",
            "points between two hints leave the matching "
            "stretch; a feature would twist onto the "
            "wrong part",
            "spread each stretch only over its match",
            "stretch")
    if m["endpoint_error_x10000"]:
        add("hintmorph-endpoints", "error",
            "first/last frame sits %d (x10000 of the "
            "diagonal) from its pinned endpoint resample"
            % m["endpoint_error_x10000"],
            "start and land on the pinned resamples",
            "endpoints")
    if not m["smoothstep_ok"]:
        add("hintmorph-frames", "error",
            "frames do not ease source to target by "
            "smoothstep; the mid frame must sit halfway "
            "home",
            "ease every frame by smoothstep", "frames")
    if m["self_intersections"]:
        add("hintmorph-topology", "error",
            "%d frame edge crossing(s): the shape folds "
            "through itself" % m["self_intersections"],
            "re-pin the hints or add points", "topology")
    if m["area_ratio_min_x100"] < HINTMORPH_AREA_MIN_X100:
        add("hintmorph-topology", "error",
            "a frame keeps only %d%% of the larger "
            "endpoint area; the shape collapses "
            "mid-morph" % m["area_ratio_min_x100"],
            "keep every frame's area alive", "topology")
    limits = d.get("constraints") or {}
    floor = limits.get("min_hints")
    if floor is None or m["hint_count"] < int(floor):
        add("hintmorph-limits", "error",
            "hints %d, floor %r; too little is pinned"
            % (m["hint_count"], floor),
            "pin more features with hints", "limits")
    cap = limits.get("max_hint_error_x10000")
    if cap is None or m["hint_error_x10000"] > int(cap):
        add("hintmorph-limits", "error",
            "hint error %d, ceiling %r"
            % (m["hint_error_x10000"], cap),
            "declare a hint-error ceiling the pins meet",
            "limits")
    elif int(cap) > 10:
        add("hintmorph-loose-hint", "warning",
            "hint-error ceiling %s (x10000) allows over "
            "0.1%% of the diagonal of landing slack "
            "(%d measured); pinned means exact"
            % (cap, m["hint_error_x10000"]),
            "declare a hint-error ceiling at or under "
            "10 or accept the slack", "limits")
    floor = limits.get("min_area_ratio_x100")
    if floor is None or m["area_ratio_min_x100"] < int(floor):
        add("hintmorph-limits", "error",
            "thinnest area %d%%, floor %r"
            % (m["area_ratio_min_x100"], floor),
            "keep the thinnest frame above its floor",
            "limits")
    cap = limits.get("max_step_x10000")
    if cap is None or m["step_max_x10000"] > int(cap):
        add("hintmorph-limits", "error",
            "largest step %d (x10000), ceiling %r; a "
            "point jumps too far in one frame"
            % (m["step_max_x10000"], cap),
            "add frames so the eye can follow", "limits")
    cap = limits.get("max_self_intersections")
    if cap is None or m["self_intersections"] > int(cap):
        add("hintmorph-limits", "error",
            "self-intersections %d, ceiling %r"
            % (m["self_intersections"], cap),
            "declare a crossing ceiling the frames meet",
            "limits")
    try:
        if hintmorph_sheet_bytes(d) \
                != hintmorph_sheet_bytes(d) \
                or hintmorph_spec_text(d) \
                != hintmorph_spec_text(d):
            add("hintmorph-deterministic", "error",
                "re-morphing differs; same bundle must "
                "give same bytes",
                "make morphing and rendering deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("hintmorph-deterministic", "error",
            "bundle does not re-morph: %s" % exc,
            "morph and render locally", "deterministic")
    hintmorph_licence = d.get("hintmorph_licence") or {}
    if hintmorph_licence.get("code") != "contract-only":
        add("hintmorph-licence", "error",
            "hintmorph licence %r; contract is "
            "contract-only, no host licence was "
            "documented" % (hintmorph_licence,),
            "declare the contract-only contract",
            "licence")
    if hintmorph_licence.get("assets_bundled"):
        add("hintmorph-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = hintmorph_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("hintmorph-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sheet", "spec"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("hintmorph-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet and spec", "ship")
        elif got.get("hash") != want.get("hash"):
            add("hintmorph-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in HINTMORPH_LOCAL:
        add("hintmorph-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "morph and check locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("hintmorph-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _hintmorph_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("hintmorph-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"hint_count": compiled["hint_count"],
                 "frames": compiled["frames"],
                 "hint_error_x10000":
                     compiled["hint_error_x10000"],
                 "compile_hash": compiled["compile_hash"],
                 "hintmorph_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("hintmorph-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["hintmorph_ready"] = False
        if complete:
            if rendered != compiled:
                add("hintmorph-rendered-mismatch", "error",
                    "rendered hintmorph compile differs "
                    "from hintmorph_compile output",
                    "ship hintmorph_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in HINTMORPH_STATUSES:
        add("hintmorph-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("hintmorph-output-failed", "error",
            "hintmorph marked failed",
            "re-morph the sheet; do not ship", "ship")
    return findings, complete, verified, facts


def _hintmorph_evaluate(d):
    raw, complete, verified, facts = \
        _hintmorph_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "hintmorph-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "hintmorph-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _hintmorph_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("hintmorph bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "from",
            "to", "hints", "points", "frames", "canvas",
            "bg", "ink", "constraints", "renderer",
            "hintmorph_licence", "account", "telemetry",
            "api_key", "remote_asset", "measures",
            "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def hintmorph_plan(d):
    """تخطّط بوابة hintmorph: board/licence/title/stem/
    from/to/hints/points/frames/canvas/bg/ink/
    constraints/renderer/hintmorph_licence +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("hintmorph", _hintmorph_normalise,
                      _hintmorph_evaluate, d)


hintmorph_check = _gate_check_fn(
    "hintmorph", "a", _hintmorph_evaluate,
    "hintmorph_coverage",
    doc="تتحقق من قاموس :func:`hintmorph_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


hintmorph_report = _gate_report_fn(
    "hintmorph", hintmorph_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def hintmorph_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    hintmorph الخاصة (الكود ثم الشدة بين قوسين)."""
    result = hintmorph_check(plan)
    lines = ["hintmorph: %d error(s), %d warning(s), "
             "hintmorph_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["hintmorph_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def hintmorph_coverage():
    """ضمانات hintmorph الاثنتا عشرة، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (التلميحات كسور محيطية في [0, 1) تجري
    بنفس الترتيب الدائري على المحيطين وبنفس اتجاه
    اللف والمتقاطعة والمكررة وخارج المدى تحظر، كل
    نقطة ملمّحة تشارك فهرسًا واحدًا في العيّنتين
    وتهبط بالضبط على هدفها المثبّت وخطأ التلميح
    المقاس صفر، النقاط بين تلميحين تتوزع على
    الامتداد المقابل فقط فلا يلتوي عضو على غيره
    ومراسلة الرسّام تتجاوز أقل سفر، أول إطار هو
    عيّنة المصدر المثبّتة وآخر إطار عيّنة الهدف
    المثبّتة وخطأ الطرفين المقاس صفر، الإطارات
    تنعّم من المصدر إلى الهدف بـsmoothstep بعدد
    نقاط واحد والإطار الأوسط في منتصف الطريق، لا
    إطار يتقاطع ذاتيًا ولا إطار ينهار تحت 35٪ من
    مساحة الطرف الأكبر، عدد التلميحات وخطأ التلميح
    والطرفين والتقاطعات وأرقّ مساحة وأكبر خطوة وحبر
    الورقة مقاسة من الإطارات الحقيقية لا معلنة،
    الحدود المعلنة مقاسة والتلميحات عند أرضيتها أو
    فوقها وخطأ التلميح والتقاطعات والخطوة عند
    سقوفها أو تحتها وأرقّ مساحة عند أرضيتها أو
    فوقها، مورف الحزمة نفسها مرتين يعطي ورقة
    ومواصفة مطابقة بايتًا، عقد فقط فالقلم لم يدوّن
    رخصة مضيف لنموذج تلميحات AniCraft/Animate فلا
    رخصة تُدّعى ولا كود منسوخ، المورف والفحوص
    محليًا وبلا حساب ولا قياس ولا محرر مستضاف،
    الورقة والمواصفة تُشحنان حرفيًا مبصومتين
    والبصمات تعاد من البايتات الحقيقية)؛ محرر
    المضيف وعيناته (AniCraft/Animate، نموذج فقط
    بلا رخصة مدوّنة) تبقى خارجًا."""
    return _gate_coverage(HINTMORPH_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in HINTMORPH_GUARANTEES])


def _handler(payload):
    """حكم film.hintmorph على حزمة معلنة.

    بحمولة فيها title وfrom بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("hintmorph needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("from") is None:
            raise ValueError(
                "hintmorph needs rendered, or title+from")
        bundle["rendered"] = _hintmorph_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = hintmorph_report(hintmorph_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مورف أشكال بتلميحات شكل: التلميحات كسور محيطية في [0, 1) تجري بنفس الترتيب الدائري على المحيطين وبنفس اتجاه اللف والمتقاطعة والمكررة وخارج المدى تحظر، وكل نقطة ملمّحة تشارك فهرسًا واحدًا في العيّنتين وتهبط بالضبط على هدفها المثبّت وخطأ التلميح المقاس صفر، والنقاط بين تلميحين تتوزع على الامتداد المقابل فقط فلا يلتوي عضو على غيره ومراسلة الرسّام تتجاوز محاذاة أقل سفر، وأول إطار هو عيّنة المصدر المثبّتة وآخر إطار عيّنة الهدف المثبّتة وخطأ الطرفين المقاس صفر، والإطارات تنعّم من المصدر إلى الهدف بـsmoothstep بعدد نقاط واحد والإطار الأوسط في منتصف الطريق، ولا إطار يتقاطع ذاتيًا ولا إطار ينهار تحت 35 بالمئة من مساحة الطرف الأكبر، وعدد التلميحات وخطأ التلميح والطرفين والتقاطعات وأرقّ مساحة وأكبر خطوة وحبر الورقة مقاسة من الإطارات الحقيقية لا معلنة، والحدود المعلنة مقاسة والتلميحات عند أرضيتها أو فوقها وخطأ التلميح والتقاطعات والخطوة عند سقوفها أو تحتها وأرقّ مساحة عند أرضيتها أو فوقها، ومورف الحزمة نفسها مرتين يعطي ورقة ومواصفة مطابقة بايتًا، وعقد فقط فلا رخصة مضيف مدوّنة تُدّعى ولا كود منسوخ، والمورف والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا محرر مستضاف، والورقة والمواصفة تُشحنان حرفيًا مبصومتين والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (hintmorph shape hints morph pinned stretch smoothstep AniCraft Animate outline perimeter fractions)',
        'board{name}, licence, title, stem, from, to, hints, points, frames, canvas, bg, ink, constraints, renderer, hintmorph_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+from, accepted?'),
}


def hintmorph_demo_bundle():
    # إثبات القلم نفسه: دائرة→نجمة. الدائرة 48 نقطة
    # مركزها (160,160) ونصف قطرها 110، والنجمة 10
    # نقاط مركزها (160,160) خارجي 130 وداخلي 70 تبدأ
    # من -90 درجة بخطوة 36 درجة؛ خمسة تلميحات تثبّت
    # نقاط الدائرة عند زوايا رؤوس النجمة على الرؤوس
    # نفسها، points=64 وframes=9.
    circle = [[160 + 110 * math.cos(2 * math.pi * i / 48),
               160 + 110 * math.sin(2 * math.pi * i / 48)]
              for i in range(48)]
    star = [[160 + (130 if i % 2 == 0 else 70)
             * math.cos(-math.pi / 2 + i * math.pi / 5),
             160 + (130 if i % 2 == 0 else 70)
             * math.sin(-math.pi / 2 + i * math.pi / 5)]
            for i in range(10)]
    bundle = {
        "board": {"name": "hintmorph-moon-star-demo"},
        "licence": "contract-only",
        "title": "hintmorph-moon-star-demo",
        "stem": "hintmorph/moon-star",
        "from": circle, "to": star,
        "hints": [[0.75, 0.0], [0.95, 0.2], [0.15, 0.4],
                  [0.35, 0.6], [0.55, 0.8]],
        "points": 64, "frames": 9,
        "canvas": {"w": 160, "h": 160},
        "bg": [24, 28, 40, 255], "ink": [240, 220, 180, 255],
        "constraints": {"min_hints": 5,
                        "max_hint_error_x10000": 0,
                        "min_area_ratio_x100": 55,
                        "max_step_x10000": 1200,
                        "max_self_intersections": 0},
        "renderer": "hintmorph-local",
        "hintmorph_licence": {"code": "contract-only",
                              "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = hintmorph_measure(bundle)
    bundle["outputs"] = hintmorph_outputs(bundle)
    compiled = _hintmorph_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
