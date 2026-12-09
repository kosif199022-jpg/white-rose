"""مطابقة خط مرجعي: أي خط يعيد شكل نص مرجعي بأفضل وجه؟ (text.font_match).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
kosif-one (دراسة فقط — لا نسخ حرفي ولا استيراد):

* النموذج المدروس: ``mm_fonts.py`` في kosif-mimic — لكل
  سطر نص: قناع حبر مرجعي (من قصاصة تحليل) يُقارن بالنص
  نفسه مرسومًا بكل وجه في مكتبة الخطوط: نسبة أبعاد،
  وتداخل متسامح (IoU)، وسماكة ضربة، وبروفايل حبر عمودي؛
  والترتيب يُكتب في المواصفة مع ورقة مقارنة.
* هنا أعيد بناء الفكرة من الصفر بالمكتبة القياسية فقط +
  PIL: القناع شبكة بايتات خالصة، والتطبيع بإعادة عيّنة
  أقرب جار، وسماكة الضربة بتحويل مسافة chamfer ثنائي
  الاتجاه (بلا cv2 وبلا scipy)، والتداخل المتسامح
  بتمديد 3×3، وارتباط البروفايل ببيرسون خالص.

ما يضيفه عن ``text.font_metrics`` (S24): تلك تقيس نصًا
بخط حقيقي وتختار خط النظام حسب السكربت والتفضيلات
بالاسم — أما هنا فالاختيار بالمظهر: أي وجه يرسم النص
نفسه الأقرب لقصاصة مرجعية (صورة PNG لحبر النص). الفجوة
هنا هي الترتيب بالمقارنة المرئية نفسها، لا فهرس الخطوط
ولا اختيارها بالاسم.

المدخل: صورة PNG مرجعية (حبر نص أسود على خلفية فاتحة)
+ النص نفسه + مسارات خطوط مرشحة. الخرج: ترتيب المرشحين
بالدرجة وأجزائها (iou, aspect, stroke, profile) + الخط
المختار + ثقة (high > 0.55، medium > 0.4).

القيود: المقارنة حتمية لنفس الخطوط والنص والصورة على
نفس الجهاز؛ قد تختلف الدرجات بين الأجهزة إن اختلفت
ملفات الخطوط. العربية تُرسم مشكَّلة عندما تكون PIL
مبنية مع libraqm (موجود محليًا)؛ بلا raqm تُرسم الحروف
منفصلة فتضعف المطابقة. خط تالف أو مفقود يُتخطَّى
ويُسجَّل في ``skipped`` لا يُفشل المطابقة كلها؛ وإن
لم يبقَ أي مرشح صالح يُرفع خطأ واضح.
"""

import hashlib
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont, features

from .font_metrics import _family_from_filename

NORM_H = 64
MAX_CANDIDATES = 24
MAX_TOP = 12
DEFAULT_SIZE = 96

CAPABILITY = "text.font_match"


def _round(x):
    return round(float(x), 6)


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and math.isfinite(float(value))


def _fingerprint(inputs):
    """SHA-256 للمدخلات القانونية للخطة (فحص عبث)."""
    return hashlib.sha256(
        json.dumps(inputs, sort_keys=True).encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ أقنعة

def _tight(mask):
    """اقتطع الصفوف/الأعمدة الفارغة من قناع (قائمة صفوف بايتات)."""
    rows = [y for y, row in enumerate(mask) if any(row)]
    if not rows:
        return None
    cols = [x for x in range(len(mask[0]))
            if any(mask[y][x] for y in rows)]
    if not cols:
        return None
    y0, y1, x0, x1 = rows[0], rows[-1], cols[0], cols[-1]
    return [row[x0:x1 + 1] for row in mask[y0:y1 + 1]]


def _resize_nearest(mask, new_w, new_h):
    """أعد عيّنة قناع إلى (new_w × new_h) بأقرب جار."""
    h, w = len(mask), len(mask[0])
    out = []
    for y in range(new_h):
        sy = min(h - 1, int(y * h / new_h))
        row = mask[sy]
        out.append([row[min(w - 1, int(x * w / new_w))]
                    for x in range(new_w)])
    return out


def _dilate(mask):
    """تمديد 3×3 (max) لقناع."""
    h, w = len(mask), len(mask[0])
    out = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            best = 0
            for dy in (-1, 0, 1):
                yy = y + dy
                if 0 <= yy < h:
                    row = mask[yy]
                    for dx in (-1, 0, 1):
                        xx = x + dx
                        if 0 <= xx < w and row[xx]:
                            best = 1
                            break
                    if best:
                        break
            out[y][x] = best
    return out


def _distance_transform(mask):
    """تحويل مسافة chamfer (1، √2) بمرورين — بايثون خالصة."""
    h, w = len(mask), len(mask[0])
    big = float(h + w)
    dt = [[0.0 if mask[y][x] else big for x in range(w)]
          for y in range(h)]
    sq2 = math.sqrt(2.0)
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                best = dt[y][x]
                if x > 0:
                    best = min(best, dt[y][x - 1] + 1.0)
                if y > 0:
                    best = min(best, dt[y - 1][x] + 1.0)
                    if x > 0:
                        best = min(best, dt[y - 1][x - 1] + sq2)
                    if x < w - 1:
                        best = min(best, dt[y - 1][x + 1] + sq2)
                dt[y][x] = best
    for y in range(h - 1, -1, -1):
        for x in range(w - 1, -1, -1):
            if mask[y][x]:
                best = dt[y][x]
                if x < w - 1:
                    best = min(best, dt[y][x + 1] + 1.0)
                if y < h - 1:
                    best = min(best, dt[y + 1][x] + 1.0)
                    if x < w - 1:
                        best = min(best, dt[y + 1][x + 1] + sq2)
                    if x > 0:
                        best = min(best, dt[y + 1][x - 1] + sq2)
                dt[y][x] = best
    return dt


def _stroke_width(mask):
    """سماكة الضربة: وسيط قمم تحويل المسافة × 2 (بكسل)."""
    total = sum(sum(row) for row in mask)
    if total < 10:
        return 0.0
    dt = _distance_transform(mask)
    h, w = len(mask), len(mask[0])
    ridge = []
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            val = dt[y][x]
            top = max(dt[yy][xx]
                      for yy in range(max(0, y - 1), min(h, y + 2))
                      for xx in range(max(0, x - 1), min(w, x + 2)))
            if val >= top - 1e-3:
                ridge.append(val)
    if not ridge:
        return 0.0
    ridge.sort()
    mid = len(ridge) // 2
    med = ridge[mid] if len(ridge) % 2 else (ridge[mid - 1] + ridge[mid]) / 2
    return float(med * 2.0)


def _interp(profile, n=32):
    """أعد عيّنة بروفايل إلى n نقطة باستيفاء خطي."""
    if len(profile) == n:
        return list(profile)
    if len(profile) == 1:
        return [profile[0]] * n
    out = []
    for i in range(n):
        pos = i * (len(profile) - 1) / (n - 1)
        lo = int(math.floor(pos))
        hi = min(lo + 1, len(profile) - 1)
        f = pos - lo
        out.append(profile[lo] * (1 - f) + profile[hi] * f)
    return out


def _pearson(a, b):
    """ارتباط بيرسون — بايثون خالصة."""
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a)
                    * sum((y - mb) ** 2 for y in b))
    if den == 0:
        return 0.5
    return max(-1.0, min(1.0, num / den))


def signature(mask):
    """بصمة قناع: نسبة أبعاد + قناع مطبّع + سماكة + بروفايلات."""
    tight = _tight(mask)
    if tight is None or len(tight) < 4:
        return None
    h, w = len(tight), len(tight[0])
    nw = max(8, int(round(w * NORM_H / h)))
    norm = _resize_nearest(tight, nw, NORM_H)
    rows = [sum(row) / len(row) for row in norm]
    cols = [sum(norm[y][x] for y in range(NORM_H)) / NORM_H
            for x in range(nw)]
    return {"aspect": w / h, "norm": norm,
            "stroke": _stroke_width(tight) / h, "h": h, "w": w,
            "rows": _interp(rows), "cols": _interp(cols)}


def similarity(ref, cand):
    """درجة مطابقة مرشح لمرجع + أجزاؤها (0..1 لكل جزء)."""
    aspect = float(math.exp(
        -abs(math.log(ref["aspect"] / max(1e-6, cand["aspect"]))) * 5.0))
    ref_n, cand_n = ref["norm"], cand["norm"]
    rh, rw = len(ref_n), len(ref_n[0])
    cand_resized = _resize_nearest(cand_n, rw, rh)
    ref_d = _dilate(ref_n)
    cand_d = _dilate(cand_resized)
    inter = tot = 0
    for y in range(rh):
        for x in range(rw):
            r, c = ref_n[y][x], cand_resized[y][x]
            if r and cand_d[y][x]:
                inter += 1
            if c and ref_d[y][x]:
                inter += 1
            tot += r + c
    iou = inter / max(1, tot)
    prof = max(0.0, _pearson(ref["rows"], cand["rows"]))
    stroke = float(math.exp(
        -abs(math.log(max(1e-3, ref["stroke"])
                      / max(1e-3, cand["stroke"]))) * 2.5))
    score = iou ** 1.6 * aspect ** 0.7 * stroke ** 0.6 * (0.6 + 0.4 * prof)
    return score, {"iou": _round(iou), "aspect": _round(aspect),
                   "stroke": _round(stroke), "profile": _round(prof)}


# ------------------------------------------------------------------ رسم

def render_mask(text, font_path, size):
    """ارسم نصًا بخط وحوّله قناع حبر (قائمة صفوف بايتات)."""
    if not os.path.isfile(font_path):
        raise FileNotFoundError(
            "font_match: font file not found: %r" % (font_path,))
    font = ImageFont.truetype(font_path, size)
    bbox = font.getbbox(text)
    w, h = bbox[2] - bbox[0] + 16, bbox[3] - bbox[1] + 16
    img = Image.new("L", (w, h), 255)
    ImageDraw.Draw(img).text((8 - bbox[0], 8 - bbox[1]), text,
                             font=font, fill=0)
    px = img.load()
    return [[1 if px[x, y] < 128 else 0 for x in range(w)]
            for y in range(h)]


def reference_mask(reference_png):
    """اقرأ قصاصة مرجعية PNG قناع حبر (أسود < 128)."""
    if not os.path.isfile(reference_png):
        raise FileNotFoundError(
            "font_match: reference image not found: %r"
            % (reference_png,))
    img = Image.open(reference_png).convert("L")
    w, h = img.size
    px = img.load()
    return [[1 if px[x, y] < 128 else 0 for x in range(w)]
            for y in range(h)]


def match_fonts(reference_png, text, font_paths, size=DEFAULT_SIZE,
                top=6):
    """طابق نصًا مرجعيًا مع خطوط مرشحة ورتّبها.

    يعيد ``{"text", "reference", "size", "shaped",
    "candidates": [...], "chosen", "confidence", "skipped"}`` —
    كل مرشح ``{"family", "file", "path", "score", "parts"}``.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("font_match: text must be a non-empty string")
    if not isinstance(font_paths, (list, tuple)) or not font_paths:
        raise ValueError("font_match: font_paths must be a non-empty "
                         "list")
    if len(font_paths) > MAX_CANDIDATES:
        raise ValueError("font_match: at most %d candidates"
                         % MAX_CANDIDATES)
    size = int(size)
    if size <= 0:
        raise ValueError("font_match: size must be positive")
    top = int(top)
    if not 1 <= top <= MAX_TOP:
        raise ValueError("font_match: top must be in 1..%d" % MAX_TOP)
    ref = signature(reference_mask(reference_png))
    if ref is None:
        raise ValueError("font_match: reference image has no ink")
    scored = []
    skipped = []
    for path in font_paths:
        try:
            cand = signature(render_mask(text, path, size))
        except (OSError, ValueError):
            skipped.append(str(path))
            continue
        if cand is None:
            skipped.append(str(path))
            continue
        score, parts = similarity(ref, cand)
        scored.append({"family": _family_from_filename(path),
                       "file": os.path.basename(path),
                       "path": str(path), "score": _round(score),
                       "parts": parts})
    if not scored:
        raise ValueError("font_match: no candidate font could render "
                         "the text (skipped %d)" % len(skipped))
    scored.sort(key=lambda c: -c["score"])
    ranked = scored[:top]
    best = ranked[0]["score"]
    confidence = "high" if best > 0.55 else (
        "medium" if best > 0.4 else "low")
    return {"text": text, "reference": str(reference_png),
            "size": size, "shaped": bool(features.check("raqm")),
            "candidates": ranked, "chosen": ranked[0]["path"],
            "chosen_family": ranked[0]["family"],
            "confidence": confidence, "skipped": skipped}


# ------------------------------------------------------------------ الخطة

def font_match_plan(reference_png, text, font_paths,
                    size=DEFAULT_SIZE, top=6):
    """خطط مطابقة خط: تحقق من المدخلات وبصمها.

    ``reference_png`` مسار قصاصة مرجعية؛ ``text`` النص
    نفسه؛ ``font_paths`` مسارات خطوط مرشحة. خطة فيها
    ``ok`` خطأ تسمّي المدخل المكسور بدل أن ترفع.
    """
    errors = []
    plan = {"ok": False, "errors": errors, "kind": "font_match"}
    if not isinstance(reference_png, str) or not reference_png:
        errors.append("reference_png must be a path string")
        return plan
    if not os.path.isfile(reference_png):
        errors.append("reference_png not found: %r" % (reference_png,))
        return plan
    if not isinstance(text, str) or not text.strip():
        errors.append("text must be a non-empty string")
        return plan
    if not isinstance(font_paths, (list, tuple)) or not font_paths:
        errors.append("font_paths must be a non-empty list")
        return plan
    if len(font_paths) > MAX_CANDIDATES:
        errors.append("font_paths: at most %d candidates"
                      % MAX_CANDIDATES)
        return plan
    if not _number(size) or int(size) <= 0:
        errors.append("size must be a positive integer")
        return plan
    if not _number(top) or not 1 <= int(top) <= MAX_TOP:
        errors.append("top must be in 1..%d" % MAX_TOP)
        return plan
    inputs = {"reference_png": reference_png, "text": text,
              "font_paths": [str(p) for p in font_paths],
              "size": int(size), "top": int(top)}
    plan.update({"ok": True, "fingerprint": _fingerprint(inputs),
                 "kind": "font_match", "local_only": True,
                 "paid_routes": False})
    plan.update(inputs)
    return plan


# اسم قصير للباني نفسه.
plan = font_match_plan


def _plan_inputs(plan):
    return {"reference_png": plan["reference_png"], "text": plan["text"],
            "font_paths": plan["font_paths"], "size": plan["size"],
            "top": plan["top"]}


def _validate_plan(plan):
    """ارفع ValueError ما لم تكن الخطة سليمة ومطابقة لبصمتها."""
    if not isinstance(plan, dict) or plan.get("kind") != "font_match":
        raise ValueError("not a font_match plan dict")
    if not plan.get("ok") or "fingerprint" not in plan:
        errors = plan.get("errors") or ["font match plan not ok"]
        raise ValueError("font match plan not ok: " + "; ".join(errors))
    expect = font_match_plan(**_plan_inputs(plan))
    if not expect["ok"] or expect["fingerprint"] != plan["fingerprint"]:
        raise ValueError(
            "font match plan fingerprint mismatch: the embedded "
            "inputs do not match the plan")
    return plan


# ------------------------------------------------------------------ الحلّ

def font_match_solve(plan):
    """شغّل المطابقة وأعد الترتيب + هاشه."""
    _validate_plan(plan)
    result = match_fonts(plan["reference_png"], plan["text"],
                         plan["font_paths"], plan["size"], plan["top"])
    canonical = json.dumps(result["candidates"],
                           sort_keys=True).encode("utf-8")
    return {"kind": "font_match_result", "capability": CAPABILITY,
            "text": result["text"],
            "reference": result["reference"],
            "size": result["size"], "shaped": result["shaped"],
            "candidates": result["candidates"],
            "chosen": result["chosen"],
            "chosen_family": result["chosen_family"],
            "confidence": result["confidence"],
            "skipped": result["skipped"],
            "match_sha256": hashlib.sha256(canonical).hexdigest()}


# اسم قصير للحالّ نفسه.
solve = font_match_solve


# ------------------------------------------------------------------ الفحص

def _finding(code, severity, message, hint=""):
    return {"code": code, "severity": severity, "message": message,
            "hint": hint}


def font_match_check(plan, result=None):
    """افحص مطابقة: ترتيب تنازلي، درجات في [0, 1]، مختار موجود."""
    _validate_plan(plan)
    if result is None:
        result = font_match_solve(plan)
    findings = []
    worst = {}

    def note(code, severity, message, hint=""):
        if code not in worst:
            worst[code] = _finding(code, severity, message, hint)

    scores = [c["score"] for c in result["candidates"]]
    if not scores:
        note("font-match-empty", "error", "no candidates ranked",
             "give at least one readable font")
    if scores != sorted(scores, reverse=True):
        note("font-match-unsorted", "error",
             "candidates are not ranked best-first",
             "sort by score descending")
    for c in result["candidates"]:
        if not 0.0 <= c["score"] <= 1.0:
            note("font-match-score-range", "error",
                 "%s scored %.4f outside 0..1"
                 % (c["family"], c["score"]),
                 "clamp the similarity score")
        for part in ("iou", "aspect", "stroke", "profile"):
            if part not in c["parts"] \
                    or not 0.0 <= c["parts"][part] <= 1.0:
                note("font-match-part-range", "error",
                     "%s part %s missing or outside 0..1"
                     % (c["family"], part),
                     "every part must be a 0..1 score")
    if result["chosen"] not in [c["path"]
                                for c in result["candidates"]]:
        note("font-match-chosen-missing", "error",
             "chosen font is not among the ranked candidates",
             "choose the top-ranked candidate")
    findings = list(worst.values())
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "chosen_family": result["chosen_family"],
            "confidence": result["confidence"],
            "candidates": len(result["candidates"])}


def font_match_report(plan):
    """تقرير كامل: حلّ + فحص + نص."""
    result = font_match_solve(plan)
    check = font_match_check(plan, result)
    report = {"capability": CAPABILITY,
              "kind": "font_match_report",
              "text_value": result["text"],
              "reference": result["reference"],
              "size": result["size"], "shaped": result["shaped"],
              "candidates": result["candidates"],
              "chosen": result["chosen"],
              "chosen_family": result["chosen_family"],
              "confidence": result["confidence"],
              "skipped": result["skipped"],
              "match_sha256": result["match_sha256"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "findings": check["findings"],
              "ok": check["ok"] and bool(plan.get("ok"))}
    report["text"] = font_match_text(plan, result, check)
    return report


def font_match_text(plan, result=None, check=None):
    """سطر ملخص + سطر لكل مرشح وملاحظة."""
    if result is None:
        result = font_match_solve(plan)
    if check is None:
        check = font_match_check(plan, result)
    ok = check["ok"] and bool(plan.get("ok"))
    lines = ["مطابقة خط: نص %r في %d مرشحًا، المختار %s "
             "(%.3f، ثقة %s)، %d خطأ — %s"
             % (result["text"], len(result["candidates"]),
                result["chosen_family"],
                result["candidates"][0]["score"],
                result["confidence"], check["errors"],
                "يُسلَّم" if ok else "ممنوع التسليم")]
    for c in result["candidates"]:
        lines.append("  %s: %.3f (iou %.3f، aspect %.3f، stroke %.3f، "
                     "profile %.3f)"
                     % (c["family"], c["score"], c["parts"]["iou"],
                        c["parts"]["aspect"], c["parts"]["stroke"],
                        c["parts"]["profile"]))
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _font_match_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("font_match needs a dict payload")
    spec = payload.get("spec", payload)
    if not isinstance(spec, dict):
        raise ValueError("font_match spec must be a dict")
    if spec.get("kind") == "font_match" and spec.get("ok"):
        spec = _plan_inputs(spec)
    return font_match_report(font_match_plan(**spec))


HANDLERS = {CAPABILITY: _font_match_handler}
INFO = {
    CAPABILITY: ("طابق نصًا مرجعيًا مع خطوط مرشحة: ارسم النص "
                 "بكل وجه وقارن نسبة الأبعاد والتداخل وسماكة "
                 "الضربة وبروفايل الحبر",
                 "reference_png, text, font_paths[], size?, top?"),
}
