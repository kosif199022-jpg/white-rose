"""رندر فعلي لخطة فيلم: لقطات ← إطارات PNG ← MP4.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
القلم الحي (دراسة فقط — لا نسخ حرفي ولا استيراد):

* فكرة المراحل التسع في القلم: storyboard ثم animatic ثم
  حركة ثم إضاءة ثم رسم الإطارات ثم تجميع ثم صوت ثم تدرج
  ثم تصدير. هذه الوحدة تنفّذ مرحلتي الرسم والتصدير فقط:
  تأخذ لقطات جاهزة (خلفية لونية + عناصر) وترندرها إطارًا
  إطارًا ثم تجمّعها MP4.
* فكرة الرندر بالإطارات في القلم: كل إطار صورة كاملة
  تُرسم من الصفر ثم تُجمَّع بخط أنابيب فيديو محلي.

رسّام الضربات هنا مصغّر وأُعيد تنفيذه داخل الوحدة بـ
stdlib + PIL فقط: خلفية لونية، وضربات polyline تُكشف
تدريجيًا مع زمن اللقطة، ودوائر ومستطيلات وخطوط، ونص.
لا يستورد من ``drawing.py`` ولا من ``local_draw.py``
ولا من أي وحدة وردة أخرى — قراءة فقط للتوافق مع مفردات
الخطة (label/duration_s/fps).

النص العربي: يُرسم فقط بخط عربي حقيقي على النظام
(Noto Naskh Arabic) ومع محرك raqm في PIL للتشكيل
واتجاه RTL. إن لم يوجد خط عربي فلا يُرسم نص عربي
إطلاقًا — يُسجَّل قيدًا صريحًا ولا يُزيَّف بخط لاتيني.

الحدود بصدق: لا GPU، لا motion blur، لا توليد فيديو
بالذكاء الاصطناعي (محظور إقليميًا)، لا Blender، لا صوت
(MP4 صامت)، لا حركة كاميرا — الإطارات ثابتة والعناصر
تظهر/تُكشف فقط بتقدم زمني داخل اللقطة. إطارات PNG
حتمية؛ بايتات MP4 قد تختلف بين إصدارات ffmpeg، فهاش
الـ demo على بيانات الرندر (الخطة + هاشات الإطارات)
لا على بايتات MP4.
"""

import glob
import hashlib
import json
import math
import os
import shutil
import subprocess
from pathlib import Path

RENDER_KIND = "white-rose-film-render/1"
CAPABILITY = "render.film_render"

# حدود صريحة صغيرة: رندر محلي CPU فقط.
DEFAULT_WIDTH = 480
DEFAULT_HEIGHT = 854
MAX_WIDTH = 480
MAX_HEIGHT = 854
MIN_FPS = 1
MAX_FPS = 30
MAX_TOTAL_FRAMES = 300
MAX_SHOTS = 20
MAX_ELEMENTS_PER_SHOT = 50
MAX_RADIUS = 72

_FFMPEG_TIMEOUT_S = 120
_FFPROBE_TIMEOUT_S = 30

_ARABIC_FONT_NAMES = ("NotoNaskhArabic-Regular.ttf",
                      "NotoNaskhArabic-Bold.ttf")
_ARABIC_FONT_DIRS = ("/usr/share/fonts", "/usr/local/share/fonts")
_LATIN_FONT_NAMES = ("DejaVuSans.ttf", "LiberationSans-Regular.ttf")


def _is_arabic_text(text):
    """نص فيه حرف عربي؟ (نطاقات العربية الأساسية)."""
    return any("\u0600" <= ch <= "\u06ff"
               or "\u0750" <= ch <= "\u077f"
               or "\ufb50" <= ch <= "\ufdff"
               or "\ufe70" <= ch <= "\ufeff"
               for ch in text)


def find_arabic_font():
    """ابحث عن خط عربي (Noto Naskh) على النظام؛ None إن لم يوجد."""
    home = os.path.expanduser("~/.local/share/fonts")
    candidates = []
    for name in _ARABIC_FONT_NAMES:
        candidates.append(os.path.join(home, name))
    for directory in _ARABIC_FONT_DIRS:
        for name in _ARABIC_FONT_NAMES:
            candidates.extend(
                glob.glob(os.path.join(directory, "**", name),
                          recursive=True))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def _find_latin_font():
    home = os.path.expanduser("~/.local/share/fonts")
    candidates = [os.path.join(home, n) for n in _LATIN_FONT_NAMES]
    for directory in _ARABIC_FONT_DIRS:
        for name in _LATIN_FONT_NAMES:
            candidates.extend(
                glob.glob(os.path.join(directory, "**", name),
                          recursive=True))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def _parse_color(value, what):
    """لون ``#rrggbb`` أو ``#rgb`` ← (r, g, b)؛ خطأ صريح غير ذلك."""
    if not isinstance(value, str):
        raise ValueError("film_render: %s color must be a string" % what)
    hexpart = value.strip().lstrip("#")
    if len(hexpart) == 3:
        hexpart = "".join(ch * 2 for ch in hexpart)
    if len(hexpart) != 6 or any(ch not in "0123456789abcdefABCDEF"
                                for ch in hexpart):
        raise ValueError("film_render: %s color %r must be #rrggbb"
                         % (what, value))
    return (int(hexpart[0:2], 16), int(hexpart[2:4], 16),
            int(hexpart[4:6], 16))


def _number(value, what):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("film_render: %s must be a number" % what)
    return float(value)


def _point(value, width, height, what):
    if (not isinstance(value, (list, tuple)) or len(value) != 2):
        raise ValueError("film_render: %s must be [x, y]" % what)
    x = _number(value[0], what + " x")
    y = _number(value[1], what + " y")
    if not (0 <= x <= width and 0 <= y <= height):
        raise ValueError("film_render: %s (%.1f, %.1f) outside the "
                         "%dx%d frame" % (what, x, y, width, height))
    return (x, y)


def _element_time(element, duration_s, index):
    start = _number(element.get("start", 0.0),
                    "element %d start" % index)
    end = _number(element.get("end", duration_s),
                  "element %d end" % index)
    if start < 0 or end <= start or end > duration_s + 1e-9:
        raise ValueError("film_render: element %d needs 0 <= start "
                         "< end <= shot duration %.3f"
                         % (index, duration_s))
    return round(start, 3), round(end, 3)


def _normalize_element(element, width, height, duration_s, index):
    """عنصر واحد ← قاموس موحّد؛ خطأ صريح على أي بنية خاطئة."""
    if not isinstance(element, dict):
        raise ValueError("film_render: element %d must be a dict" % index)
    kind = str(element.get("type") or "").strip().lower()
    if kind not in ("stroke", "circle", "rect", "line", "text"):
        raise ValueError("film_render: element %d has unknown type %r"
                         % (index, element.get("type")))
    start, end = _element_time(element, duration_s, index)
    color = _parse_color(element.get("color", "#2c2434"),
                         "element %d" % index)
    out = {"type": kind, "color": element.get("color", "#2c2434"),
           "rgb": color, "start": start, "end": end}
    if kind == "stroke":
        raw = element.get("points")
        if not isinstance(raw, list) or len(raw) < 2:
            raise ValueError("film_render: stroke %d needs >= 2 points"
                             % index)
        out["points"] = [_point(p, width, height, "stroke %d point"
                                % index) for p in raw]
        radius = _number(element.get("radius", 4), "stroke %d radius"
                         % index)
        if not 0.5 <= radius <= MAX_RADIUS:
            raise ValueError("film_render: stroke %d radius must be "
                             "0.5..%d" % (index, MAX_RADIUS))
        out["radius"] = radius
    elif kind == "circle":
        out["center"] = _point(element.get("center"), width, height,
                               "circle %d center" % index)
        radius = _number(element.get("radius", 20), "circle %d radius"
                         % index)
        if not 0.5 <= radius <= MAX_RADIUS * 4:
            raise ValueError("film_render: circle %d radius out of "
                             "range" % index)
        out["radius"] = radius
        out["fill"] = bool(element.get("fill", True))
    elif kind == "rect":
        box = element.get("box")
        if not isinstance(box, (list, tuple)) or len(box) != 4:
            raise ValueError("film_render: rect %d needs box "
                             "[x0, y0, x1, y1]" % index)
        x0, y0 = _point(box[:2], width, height, "rect %d corner"
                        % index)
        x1, y1 = _point(box[2:], width, height, "rect %d corner"
                        % index)
        if x1 <= x0 or y1 <= y0:
            raise ValueError("film_render: rect %d box must have "
                             "x1 > x0 and y1 > y0" % index)
        out["box"] = [x0, y0, x1, y1]
        out["fill"] = bool(element.get("fill", True))
    elif kind == "line":
        out["points"] = [_point(p, width, height, "line %d point"
                                % index)
                         for p in (element.get("points") or [])]
        if len(out["points"]) != 2:
            raise ValueError("film_render: line %d needs exactly 2 "
                             "points" % index)
        width_px = _number(element.get("width", 3), "line %d width"
                           % index)
        if not 0.5 <= width_px <= MAX_RADIUS:
            raise ValueError("film_render: line %d width out of range"
                             % index)
        out["width"] = width_px
    elif kind == "text":
        text = element.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("film_render: text %d needs non-empty "
                             "text" % index)
        out["text"] = text
        out["position"] = _point(element.get("position"), width, height,
                                 "text %d position" % index)
        size = _number(element.get("size", 28), "text %d size" % index)
        if not 8 <= size <= 200:
            raise ValueError("film_render: text %d size must be 8..200"
                             % index)
        out["size"] = int(size)
        out["arabic"] = _is_arabic_text(text)
    return out


def film_render_plan(plan):
    """حوّل خطة رندر إلى خطة موحّدة مع عدد الإطارات.

    ``plan``: ``{"width"?, "height"?, "fps"?, "shots": [...]}``؛
    اللقطة ``{"label", "duration_s", "background"?,
    "elements"?}`` والعنصر واحد من stroke/circle/rect/line/text
    (نقاط بإحداثيات بكسل داخل الإطار، وأزمنة start/end
    بالثواني نسبةً لبداية اللقطة). الأبعاد زوجية (H.264
    yuv420p)، والافتراضي 480×854 و10 إطارات/ث، وإجمالي
    الإطارات ≤ 300.
    """
    if not isinstance(plan, dict):
        raise ValueError("film_render: plan must be a dict")
    width = plan.get("width", DEFAULT_WIDTH)
    height = plan.get("height", DEFAULT_HEIGHT)
    fps = plan.get("fps", 10)
    for name, value in (("width", width), ("height", height),
                        ("fps", fps)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("film_render: %s must be an integer" % name)
    if not 16 <= width <= MAX_WIDTH or width % 2:
        raise ValueError("film_render: width must be even, 16..%d"
                         % MAX_WIDTH)
    if not 16 <= height <= MAX_HEIGHT or height % 2:
        raise ValueError("film_render: height must be even, 16..%d"
                         % MAX_HEIGHT)
    if not MIN_FPS <= fps <= MAX_FPS:
        raise ValueError("film_render: fps must be %d..%d"
                         % (MIN_FPS, MAX_FPS))
    shots_in = plan.get("shots")
    if not isinstance(shots_in, list) or not shots_in:
        raise ValueError("film_render: at least one shot is required")
    if len(shots_in) > MAX_SHOTS:
        raise ValueError("film_render: at most %d shots" % MAX_SHOTS)
    arabic_font = find_arabic_font()
    shots = []
    total_frames = 0
    text_elements = 0
    arabic_text_elements = 0
    for i, shot in enumerate(shots_in):
        if not isinstance(shot, dict):
            raise ValueError("film_render: shot %d must be a dict" % i)
        label = str(shot.get("label") or "").strip()
        if not label:
            raise ValueError("film_render: shot %d needs a label" % i)
        duration_s = _number(shot.get("duration_s"),
                             "shot %r duration_s" % label)
        if duration_s <= 0:
            raise ValueError("film_render: shot %r needs duration_s > 0"
                             % label)
        background = _parse_color(shot.get("background", "#0f172a"),
                                  "shot %r background" % label)
        raw_elements = shot.get("elements") or []
        if not isinstance(raw_elements, list):
            raise ValueError("film_render: shot %r elements must be a "
                             "list" % label)
        if len(raw_elements) > MAX_ELEMENTS_PER_SHOT:
            raise ValueError("film_render: shot %r has more than %d "
                             "elements" % (label, MAX_ELEMENTS_PER_SHOT))
        elements = [_normalize_element(el, width, height, duration_s, j)
                    for j, el in enumerate(raw_elements)]
        for el in elements:
            if el["type"] == "text":
                text_elements += 1
                if el["arabic"]:
                    arabic_text_elements += 1
        frames = int(round(duration_s * fps))
        if frames <= 0:
            raise ValueError("film_render: shot %r is shorter than one "
                             "frame" % label)
        total_frames += frames
        shots.append({"shot": "s%02d" % (i + 1), "label": label,
                      "duration_s": round(duration_s, 3),
                      "background": shot.get("background", "#0f172a"),
                      "background_rgb": background,
                      "frames": frames, "elements": elements})
    if total_frames > MAX_TOTAL_FRAMES:
        raise ValueError("film_render: %d frames exceed the %d-frame "
                         "budget" % (total_frames, MAX_TOTAL_FRAMES))
    duration = round(sum(s["duration_s"] for s in shots), 3)
    return {"kind": RENDER_KIND, "capability": CAPABILITY,
            "width": width, "height": height, "fps": fps,
            "shots": shots, "shot_count": len(shots),
            "total_frames": total_frames, "duration_s": duration,
            "text_elements": text_elements,
            "arabic_text_elements": arabic_text_elements,
            "arabic_font": arabic_font}


# اسم قصير للباني نفسه.
plan = film_render_plan


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != RENDER_KIND
            or "shots" not in plan or "total_frames" not in plan):
        raise ValueError("not a film_render_plan dict")


def film_render_check(plan):
    """افحص خطة رندر؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل.

    نص عربي بلا خط عربي على النظام خطأ (لا يُزيَّف بخط
    لاتيني)؛ لقطة بلا عناصر تحذير (إطار بلون الخلفية فقط)؛
    إجمالي إطارات قريب من الحد تحذير.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    if plan.get("arabic_text_elements") and not plan.get("arabic_font"):
        add("arabic-font-missing", "error",
            "%d Arabic text element(s) but no Arabic font "
            "(Noto Naskh) found on this system"
            % plan["arabic_text_elements"],
            "install Noto Naskh Arabic or drop the Arabic text — "
            "never render Arabic with a Latin font")
    for shot in plan["shots"]:
        if not shot.get("elements"):
            add("shot-no-elements", "warning",
                "shot %s %r has no elements — background colour only"
                % (shot["shot"], shot["label"]),
                "add at least one stroke, shape or text element, or "
                "keep it as a deliberate pause")
    if plan["total_frames"] > MAX_TOTAL_FRAMES - 50:
        add("near-frame-budget", "warning",
            "%d frames is near the %d-frame budget"
            % (plan["total_frames"], MAX_TOTAL_FRAMES),
            "shorten shots or lower fps")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def film_render_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + نص، جاهز لـ JSON."""
    _require_plan(plan)
    check = film_render_check(plan)
    result = {"capability": CAPABILITY, "kind": RENDER_KIND,
              "width": plan["width"], "height": plan["height"],
              "fps": plan["fps"], "shot_count": plan["shot_count"],
              "total_frames": plan["total_frames"],
              "duration_s": plan["duration_s"],
              "text_elements": plan["text_elements"],
              "arabic_text_elements": plan["arabic_text_elements"],
              "arabic_font": plan["arabic_font"],
              "errors": check["errors"], "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "shots": plan["shots"]}
    result["text"] = film_render_text(plan)
    return result


def film_render_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    _require_plan(plan)
    check = film_render_check(plan)
    status = ("جاهزة للرندر" if check["ok"]
              else "%d خطأ — ممنوعة الرندر" % check["errors"])
    font = ("خط عربي: %s" % os.path.basename(plan["arabic_font"])
            if plan.get("arabic_font") else "لا خط عربي على النظام")
    lines = ["رندر فيلم: %dx%d / %d fps / %d لقطة / %d إطار / %s ث — "
             "%s — %s"
             % (plan["width"], plan["height"], plan["fps"],
                plan["shot_count"], plan["total_frames"],
                plan["duration_s"], status, font)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- رسّام الإطارات

def _progress(time_s, start, end):
    if time_s <= start:
        return 0.0
    if time_s >= end:
        return 1.0
    return (time_s - start) / (end - start)


def _stroke_points_upto(points, progress):
    """نقاط الضربة حتى نسبة ``progress`` من طولها الكلي."""
    if progress <= 0:
        return [points[0]]
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    total = sum(lengths)
    if total <= 0:
        return [points[0]]
    keep = total * progress
    out = [points[0]]
    for (a, b), length in zip(zip(points, points[1:]), lengths):
        if keep <= 0:
            break
        step = min(length, keep)
        t = step / length if length else 0
        out.append((a[0] + (b[0] - a[0]) * t,
                    a[1] + (b[1] - a[1]) * t))
        keep -= step
    return out


def _draw_element(draw, element, time_s, fonts):
    """ارسم عنصرًا واحدًا عند زمن اللقطة ``time_s``."""
    progress = _progress(time_s, element["start"], element["end"])
    if progress <= 0:
        return
    kind = element["type"]
    rgb = element["rgb"]
    if kind == "stroke":
        pts = _stroke_points_upto(element["points"], progress)
        if len(pts) >= 2:
            draw.line(pts, fill=rgb, width=max(1, int(round(
                element["radius"] * 2))), joint="curve")
        r = element["radius"]
        for x, y in pts:
            draw.ellipse([x - r, y - r, x + r, y + r], fill=rgb)
    elif kind == "circle":
        cx, cy = element["center"]
        r = element["radius"] * progress
        if r < 0.5:
            return
        box = [cx - r, cy - r, cx + r, cy + r]
        if element["fill"]:
            draw.ellipse(box, fill=rgb)
        else:
            draw.ellipse(box, outline=rgb, width=3)
    elif kind == "rect":
        x0, y0, x1, y1 = element["box"]
        px0 = x0 + (x1 - x0) * (1 - progress) / 2
        px1 = x1 - (x1 - x0) * (1 - progress) / 2
        py0 = y0 + (y1 - y0) * (1 - progress) / 2
        py1 = y1 - (y1 - y0) * (1 - progress) / 2
        if px1 <= px0 or py1 <= py0:
            return
        if element["fill"]:
            draw.rectangle([px0, py0, px1, py1], fill=rgb)
        else:
            draw.rectangle([px0, py0, px1, py1], outline=rgb, width=3)
    elif kind == "line":
        (ax, ay), (bx, by) = element["points"]
        ex = ax + (bx - ax) * progress
        ey = ay + (by - ay) * progress
        draw.line([(ax, ay), (ex, ey)], fill=rgb,
                  width=max(1, int(round(element["width"]))))
        r = element["width"] / 2
        draw.ellipse([ax - r, ay - r, ax + r, ay + r], fill=rgb)
        draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=rgb)
    elif kind == "text":
        # النص يظهر كاملًا عند بدايته (لا كشف تدريجي للحروف).
        size = element["size"]
        key = (element["arabic"], size)
        if key not in fonts["cache"]:
            path = (fonts["arabic_path"] if element["arabic"]
                    else fonts["latin_path"])
            if path is None:
                fonts["cache"][key] = None
            else:
                try:
                    from PIL import ImageFont
                    fonts["cache"][key] = ImageFont.truetype(
                        path, size,
                        layout_engine=ImageFont.Layout.RAQM)
                except Exception:
                    fonts["cache"][key] = None
        use = fonts["cache"][key]
        if use is None:
            return
        x, y = element["position"]
        draw.text((x, y), element["text"], font=use, fill=rgb,
                  anchor="mm")


def _load_fonts(plan):
    """خطوط PIL: عربي (Naskh + raqm) ولَاتيني؛ None للناقص."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise ValueError("film_render: Pillow is required to render "
                         "frames") from exc
    arabic_path = plan.get("arabic_font")
    latin_path = _find_latin_font()
    raqm_ok = True
    try:
        probe = ImageFont.truetype(
            arabic_path, 24,
            layout_engine=ImageFont.Layout.RAQM) if arabic_path else None
    except Exception:
        raqm_ok = False
        probe = None
    if arabic_path and not raqm_ok:
        raise ValueError("film_render: Arabic font found but PIL "
                         "raqm shaping is unavailable — Arabic text "
                         "cannot be shaped correctly")
    return {"arabic_path": arabic_path, "latin_path": latin_path,
            "cache": {}, "Image": Image, "ImageDraw": ImageDraw}


def render_frames(plan, out_dir):
    """ارسم كل إطارات الخطة PNG في ``out_dir``؛ يعيد تقرير الإطارات.

    أسماء حتمية ``frame_0001.png``...؛ بايتات PNG حتمية لنفس
    الخطة (لا عشوائية ولا زمن في المحتوى).
    """
    _require_plan(plan)
    check = film_render_check(plan)
    if not check["ok"]:
        raise ValueError("film_render: plan failed check: %s"
                         % "; ".join(f["message"]
                                     for f in check["findings"]
                                     if f["severity"] == "error"))
    from PIL import Image, ImageDraw  # noqa: F401  (verified in _load_fonts)
    fonts = _load_fonts(plan)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    width, height, fps = plan["width"], plan["height"], plan["fps"]
    frame_files = []
    frame_sha256 = []
    index = 0
    for shot in plan["shots"]:
        for fi in range(shot["frames"]):
            index += 1
            time_s = fi / fps
            image = Image.new("RGB", (width, height),
                              shot["background_rgb"])
            draw = ImageDraw.Draw(image)
            for element in shot["elements"]:
                _draw_element(draw, element, time_s, fonts)
            name = "frame_%04d.png" % index
            path = out / name
            image.save(path, format="PNG")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            frame_files.append(name)
            frame_sha256.append(digest)
    return {"frames_dir": str(out), "frame_count": index,
            "frame_files": frame_files, "frame_sha256": frame_sha256,
            "width": width, "height": height, "fps": fps,
            "duration_s": plan["duration_s"]}


def _run(cmd, timeout, what):
    try:
        done = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout)
    except FileNotFoundError as exc:
        raise ValueError("film_render: %s is not on PATH" % cmd[0]
                         ) from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("film_render: %s timed out" % what) from exc
    if done.returncode != 0:
        raise ValueError("film_render: %s failed: %s"
                         % (what, done.stderr.strip()[:300]))
    return done


def probe_mp4(path):
    """افحص MP4 بـ ffprobe؛ يعيد أبعاد/fps/إطارات/كودك/مدة."""
    done = _run(["ffprobe", "-v", "error", "-show_format",
                 "-show_streams", "-of", "json", str(path)],
                _FFPROBE_TIMEOUT_S, "ffprobe")
    try:
        data = json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("film_render: ffprobe output is not JSON"
                         ) from exc
    streams = data.get("streams") or []
    video = [s for s in streams if s.get("codec_type") == "video"]
    if len(streams) != 1 or len(video) != 1:
        raise ValueError("film_render: expected exactly 1 video stream, "
                         "got %d streams" % len(streams))
    stream = video[0]
    rate = stream.get("r_frame_rate") or "0/1"
    try:
        num, den = rate.split("/")
        fps = float(num) / float(den) if float(den) else 0.0
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    return {"codec": stream.get("codec_name"),
            "width": int(stream.get("width", 0)),
            "height": int(stream.get("height", 0)),
            "fps": fps,
            "frames": int(stream.get("nb_frames") or 0),
            "duration_s": float((data.get("format") or {}).get(
                "duration") or 0.0),
            "audio": len(streams) != len(video)}


def assemble_mp4(plan, frames_dir, out_path):
    """جمّع إطارات PNG إلى MP4 صامت (libx264) وتحقق منه بـ ffprobe."""
    _require_plan(plan)
    frames = Path(frames_dir)
    pattern = frames / "frame_%04d.png"
    if not list(frames.glob("frame_*.png")):
        raise ValueError("film_render: no frames in %s" % frames_dir)
    if shutil.which("ffmpeg") is None:
        raise ValueError("film_render: ffmpeg is not on PATH")
    out = Path(out_path)
    if out.exists():
        raise ValueError("film_render: output %s already exists" % out)
    if out.suffix.lower() != ".mp4":
        raise ValueError("film_render: output must be an .mp4 file")
    out.parent.mkdir(parents=True, exist_ok=True)
    _run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
          "-framerate", str(plan["fps"]), "-i", str(pattern),
          "-an", "-c:v", "libx264", "-threads", "1",
          "-pix_fmt", "yuv420p", "-crf", "18",
          "-movflags", "+faststart", str(out)],
         _FFMPEG_TIMEOUT_S, "ffmpeg assemble")
    probe = probe_mp4(out)
    if (probe["width"], probe["height"],
            probe["frames"]) != (plan["width"], plan["height"],
                                 plan["total_frames"]):
        raise ValueError("film_render: MP4 verify failed — probe "
                         "%dx%d %d frames, expected %dx%d %d frames"
                         % (probe["width"], probe["height"],
                            probe["frames"], plan["width"],
                            plan["height"], plan["total_frames"]))
    if abs(probe["fps"] - plan["fps"]) > 0.01:
        raise ValueError("film_render: MP4 fps %.3f, expected %d"
                         % (probe["fps"], plan["fps"]))
    return {"mp4": str(out), "probe": probe}


def render_data_hash(plan, frames_report):
    """هاش حتمي لبيانات الرندر (الخطة + هاشات الإطارات).

    لا يُحسب على بايتات MP4 لأنها قد تختلف بين إصدارات
    ffmpeg؛ هذا الهاش هو ما يثبت أن إعادة الرندر مطابقة.
    """
    payload = {"kind": RENDER_KIND, "width": plan["width"],
               "height": plan["height"], "fps": plan["fps"],
               "shots": [{k: v for k, v in shot.items()
                          if k != "background_rgb"}
                         for shot in plan["shots"]],
               "frame_sha256": frames_report["frame_sha256"]}
    blob = json.dumps(payload, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def film_render(plan, out_dir, mp4_path=None):
    """خط الأنابيب الكامل: خطة ← إطارات PNG ← MP4 ← تحقق ffprobe.

    ``out_dir`` مجلد الإطارات، و``mp4_path`` ملف MP4 (افتراضي
    ``out_dir``/film.mp4). يعيد تقريرًا فيه الخطة والإطارات
    والـ probe وهاش بيانات الرندر الحتمي.
    """
    built = film_render_plan(plan) if not (
        isinstance(plan, dict) and plan.get("kind") == RENDER_KIND) \
        else plan
    _require_plan(built)
    frames = render_frames(built, out_dir)
    mp4 = mp4_path or str(Path(out_dir) / "film.mp4")
    assembled = assemble_mp4(built, out_dir, mp4)
    result = film_render_report(built)
    result["frames"] = frames
    result["mp4"] = assembled["mp4"]
    result["probe"] = assembled["probe"]
    result["render_data_sha256"] = render_data_hash(built, frames)
    return result


# ---------------------------------------------------------- ربط السجل

def _film_render_handler(payload):
    if not isinstance(payload, dict) or "plan" not in payload:
        raise ValueError("film_render needs {'plan': {...}, "
                         "'out_dir': ...}")
    if "out_dir" not in payload:
        raise ValueError("film_render needs 'out_dir'")
    return film_render(payload["plan"], payload["out_dir"],
                       payload.get("mp4"))


HANDLERS = {CAPABILITY: _film_render_handler}
INFO = {
    CAPABILITY: ("رندر لقطات خطة فيلم إلى إطارات PNG وجمّعها MP4 "
                 "صامت بـ ffmpeg المحلي", "plan, out_dir, mp4?"),
}
