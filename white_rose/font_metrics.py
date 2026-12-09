"""قياس عرض نص (عربي/لاتيني) بخط حقيقي واختيار خط النظام (font metrics).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة فكرة
محرك Living Pen في قياس عرض الخط واختيار خط النظام حسب
السكربت/اللغة (دراسة الفكرة فقط — لا نسخ حرفي للكود ولا
استيراد من أي مستودع قديم ولا من أي ريبو آخر):

* الفكرة المدروسة: قِس النص بخط حقيقي بدل تقدير عرض
  الحرف، واختر الخط من خطوط النظام المتاحة حسب السكربت.
* هنا أعيد بناء الفكرة من الصفر: مسح خطوط النظام المحلية
  (بلا تنزيل وبلا اتصال خارجي)، وفحص دعم العربية بقراءة
  جدول cmap في ملف الخط مباشرة (stdlib فقط)، وقياس النص
  عبر PIL ImageFont (FreeType)، واختيار الخط حسب السكربت
  مع تفضيلات معلنة وfallback معلن.

المدخل:
  ``text`` — النص المراد قياسه (عربي أو لاتيني أو مختلط).
  ``font_path`` — مسار خط محدد (اختياري؛ إن لم يُعطَ
  يُختار خط حسب السكربت).
  ``size`` — حجم الخط بالبكسل (الافتراضي 64).
  ``script`` — ``'arabic'`` أو ``'latin'`` (اختياري؛ إن
  لم يُعطَ يُكتشف من النص).
  ``prefer`` — قائمة أسماء/أجزاء أسماء عائلات مفضلة
  بالترتيب (اختياري).
  ``font_dirs`` — مجلدات خطوط للفحص (اختياري؛ الافتراضي
  مسارات النظام الشائعة + مجلدات المستخدم).

الخرج:
  ``measure_text`` تعيد قاموسًا فيه العرض والارتفاع
  والـ bbox (من ``ImageFont.getbbox``) وطول السطر
  (``getlength``) والصعود/النزول (``getmetrics``) والخط
  المستخدم؛ ``measure_lines`` تقيس نصًا متعدد السطور
  سطرًا سطرًا؛ ``font_metrics_report`` يجمع الاختيار
  والقياسات في تقرير جاهز لـ JSON.

القيود:
  * stdlib + PIL فقط؛ لا تنزيل ولا اتصال خارجي ولا
    قراءة خارج مجلدات الخطوط المحلية.
  * القياس حتمي لنفس الخط والحجم والنص على نفس الجهاز؛
    قد يختلف العرض بين الأجهزة إن اختلف ملف الخط.
  * العربية تُقاس مشكَّلة (حروف متصلة) عندما تكون PIL
    مبنية مع libraqm؛ بلا raqm تُقاس الحروف منفصلة
    فتكون الأعراض تقريبية — والتقرير يعلن ذلك في حقل
    ``shaped``.
  * خط غير موجود يعيد خطأ واضحًا (FileNotFoundError)؛
    وإن لم يوجد أي خط عربي محليًا يُستخدم خط لاتيني
    كـ fallback معلن (``fallback: true`` + ملاحظة صريحة)
    ولا يفشل القياس بصمت — الحروف العربية حينها تُرسم
    كـ .notdef.
  * ملفات .ttc تُقرأ من أول خط فيها فقط.

طريقة القبول:
  الاختبارات في ``tests/test_font_metrics.py`` تثبت قياس
  نص لاتيني وعربي، واختيار الخط حسب السكربت، والنص
  الفارغ، وتحديدية القياس، والسطور المتعددة، والخط غير
  الموجود، ومسار الـ fallback المعلن، وإعادة حساب هاش
  الـ demo.
"""

import os
import struct
import subprocess

from PIL import ImageFont, features

FONT_METRICS_KIND = "white-rose-font-metrics/1"
DEFAULT_SIZE = 64

SYSTEM_FONT_DIRS = (
    "/usr/share/fonts",
    "/usr/local/share/fonts",
    os.path.expanduser("~/.fonts"),
    os.path.expanduser("~/.local/share/fonts"),
)

FONT_EXTS = (".ttf", ".otf", ".ttc")

# عينة حروف عربية يجب أن يغطيها الخط ليُعدّ داعمًا للعربية.
_ARABIC_PROBE = (0x0627, 0x0628, 0x062A, 0x062B, 0x062C, 0x062D,
                 0x0644, 0x0645, 0x0646, 0x0647, 0x0648, 0x064A)
# عينة حروف لاتينية أساسية.
_LATIN_PROBE = (0x41, 0x5A, 0x61, 0x7A, 0x30)

_ARABIC_RANGES = ((0x0600, 0x06FF), (0x0750, 0x077F),
                  (0xFB50, 0xFDFF), (0xFE70, 0xFEFF))

# تفضيلات افتراضية (تُطبَّق بعد تفضيلات المتصل إن وُجدت):
# للعربية خط نسخي أولًا، وللاتينية خط بلا تشعبات أولًا.
DEFAULT_ARABIC_PREFER = ("Noto Naskh Arabic", "Amiri",
                         "Noto Sans Arabic", "Noto Kufi Arabic",
                         "Aref Ruqaa", "Gulzar")
DEFAULT_LATIN_PREFER = ("DejaVu Sans", "Noto Sans", "Liberation Sans",
                        "DejaVu Serif", "Noto Serif")

_cmap_cache = {}


def _is_arabic_char(ch):
    code = ord(ch)
    return any(lo <= code <= hi for lo, hi in _ARABIC_RANGES)


def detect_script(text):
    """اكتشف سكربت النص: 'arabic' إن احتوى حرفًا عربيًا وإلا 'latin'."""
    if not isinstance(text, str):
        raise ValueError("font_metrics: text must be a string")
    return "arabic" if any(_is_arabic_char(ch) for ch in text) else "latin"


def _read_cmap_subtable(data, offset):
    """اقرأ جدول cmap فرعي (format 4 أو 12) وأعد دالة تغطية."""
    fmt = struct.unpack_from(">H", data, offset)[0]
    if fmt == 4:
        (length, _lang, seg_count_x2, _sr, _es, _rs) = struct.unpack_from(
            ">6H", data, offset + 2)
        seg_count = seg_count_x2 // 2
        base = offset + 14
        end_codes = struct.unpack_from(">%dH" % seg_count, data, base)
        base += 2 * seg_count + 2  # + reservedPad
        start_codes = struct.unpack_from(">%dH" % seg_count, data, base)
        base += 2 * seg_count
        id_deltas = struct.unpack_from(">%dh" % seg_count, data, base)
        base += 2 * seg_count
        id_range_offsets = struct.unpack_from(
            ">%dH" % seg_count, data, base)
        range_base = base

        def covers(code):
            for i in range(seg_count):
                if start_codes[i] <= code <= end_codes[i]:
                    if id_range_offsets[i] == 0:
                        return (code + id_deltas[i]) % 65536 != 0
                    addr = (range_base + 2 * i + id_range_offsets[i]
                            + 2 * (code - start_codes[i]))
                    if addr + 2 > len(data):
                        return False
                    glyph = struct.unpack_from(">H", data, addr)[0]
                    if glyph != 0:
                        glyph = (glyph + id_deltas[i]) % 65536
                    return glyph != 0
            return False

        return covers
    if fmt == 12:
        (_reserved, length, n_groups) = struct.unpack_from(
            ">HII", data, offset + 2)
        groups = []
        base = offset + 16
        for i in range(n_groups):
            start, end, glyph = struct.unpack_from(
                ">III", data, base + 12 * i)
            groups.append((start, end, glyph))

        def covers(code):
            for start, end, glyph in groups:
                if start <= code <= end:
                    return glyph + (code - start) != 0
            return False

        return covers
    raise ValueError("unsupported cmap format %d" % fmt)


def _font_covers(path, codepoints):
    """هل يغطي الخط كل نقاط الكود المعطاة؟ (قراءة cmap مباشرة)."""
    key = (path, tuple(codepoints))
    if key in _cmap_cache:
        return _cmap_cache[key]
    result = False
    try:
        with open(path, "rb") as fh:
            data = fh.read()
        # مجموعة TrueType: اقفز إلى أول خط فيها.
        base = 0
        if data[:4] == b"ttcf":
            (num_fonts,) = struct.unpack_from(">I", data, 8)
            if num_fonts < 1:
                raise ValueError("empty .ttc collection")
            (base,) = struct.unpack_from(">I", data, 12)
        (num_tables,) = struct.unpack_from(">H", data, base + 4)
        cmap_offset = None
        for i in range(num_tables):
            rec = base + 12 + 16 * i
            tag = data[rec:rec + 4]
            (off,) = struct.unpack_from(">I", data, rec + 8)
            if tag == b"cmap":
                cmap_offset = off
                break
        if cmap_offset is None:
            raise ValueError("no cmap table")
        (num_sub,) = struct.unpack_from(">H", data, cmap_offset + 2)
        best = None
        for i in range(num_sub):
            rec = cmap_offset + 4 + 8 * i
            platform, encoding, sub_off = struct.unpack_from(
                ">HHI", data, rec)
            cand = (platform, encoding, sub_off)
            if platform == 3 and encoding in (1, 10):
                best = cand
                break
            if platform == 0 and best is None:
                best = cand
        if best is None:
            raise ValueError("no usable cmap subtable")
        covers = _read_cmap_subtable(data, cmap_offset + best[2])
        result = all(covers(cp) for cp in codepoints)
    except (OSError, ValueError, struct.error, IndexError):
        result = False
    _cmap_cache[key] = result
    return result


def _iter_font_files(font_dirs=None):
    """اجمع ملفات الخطوط من المجلدات المعطاة (مرتبة وحتمية)."""
    dirs = font_dirs if font_dirs is not None else SYSTEM_FONT_DIRS
    found = []
    for d in dirs:
        if not d or not os.path.isdir(d):
            continue
        for root, _sub, files in os.walk(d):
            for name in sorted(files):
                if name.lower().endswith(FONT_EXTS):
                    found.append(os.path.join(root, name))
    return sorted(set(found))


def _family_names():
    """خريطة مسار -> عائلة الخط من fc-list إن وُجد، وإلا فارغة."""
    mapping = {}
    try:
        proc = subprocess.run(
            ["fc-list", ":", "file", "family"],
            capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return mapping
    if proc.returncode != 0:
        return mapping
    for line in proc.stdout.splitlines():
        if ":" not in line:
            continue
        path, _, fams = line.partition(":")
        path = path.strip()
        fams = fams.strip()
        if path and fams:
            mapping[path] = fams.split(",")[0].strip()
    return mapping


def _family_from_filename(path):
    """اشتق اسم عائلة تقريبي من اسم الملف عند غياب fc-list."""
    stem = os.path.splitext(os.path.basename(path))[0]
    for sep in ("-Regular", "-Bold", "-Medium", "-Light", "-Thin",
                "-Black", "-Italic", "-SemiBold", "-ExtraBold",
                "-ExtraLight", "-Condensed", "-SemiCondensed"):
        if stem.endswith(sep):
            stem = stem[: -len(sep)]
            break
    return stem


def list_fonts(font_dirs=None):
    """اسرد الخطوط المحلية مع دعمها للعربية واللاتينية.

    كل خط ``{"path", "family", "supports_arabic",
    "supports_latin"}`` مرتبًا بالعائلة ثم المسار.
    """
    families = _family_names()
    out = []
    for path in _iter_font_files(font_dirs):
        out.append({
            "path": path,
            "family": families.get(path, _family_from_filename(path)),
            "supports_arabic": _font_covers(path, _ARABIC_PROBE),
            "supports_latin": _font_covers(path, _LATIN_PROBE),
        })
    out.sort(key=lambda f: (f["family"].lower(), f["path"]))
    return out


def _prefer_rank(font, prefer):
    """رتبة الخط ضمن التفضيلات (0 أولًا) أو None إن لم يطابق."""
    if not prefer:
        return None
    hay = (font["family"] + " " + os.path.basename(font["path"])).lower()
    for rank, want in enumerate(prefer):
        if str(want).lower() in hay:
            return rank
    return None


_WEIGHT_WORDS = ("bold", "italic", "oblique", "medium", "light",
                  "thin", "black", "semibold", "extrabold",
                  "extralight", "condensed", "demibold", "heavy")


def _weight_rank(font):
    """رتبة وزن الخط: Regular (أو بلا وزن في الاسم) أولًا."""
    base = os.path.basename(font["path"]).lower()
    if "regular" in base:
        return 0
    if not any(w in base for w in _WEIGHT_WORDS):
        return 0
    return 1


def _pick(fonts, prefer):
    """اختر أول خط مطابق للتفضيلات ثم Regular ثم الأبجدي، أو None."""
    if not fonts:
        return None
    if prefer:
        ranked = [(r, f) for f in fonts
                  if (r := _prefer_rank(f, prefer)) is not None]
        if ranked:
            ranked.sort(key=lambda rf: (rf[0], _weight_rank(rf[1]),
                                        rf[1]["family"].lower(),
                                        rf[1]["path"]))
            return ranked[0][1]
    ordered = sorted(fonts, key=lambda f: (_weight_rank(f),
                                           f["family"].lower(),
                                           f["path"]))
    return ordered[0]


def choose_font(script="arabic", prefer=None, font_dirs=None):
    """اختر خطًا محليًا حسب السكربت مع fallback معلن.

    يعيد ``{"family", "path", "script", "fallback",
    "fallback_note"}``؛ إن لم يوجد خط عربي يُختار خط
    لاتيني مع ``fallback: true`` وملاحظة صريحة. إن لم
    يوجد أي خط أصلًا يُرفع ValueError واضح.
    """
    if script not in ("arabic", "latin"):
        raise ValueError("font_metrics: script must be 'arabic' or "
                         "'latin', got %r" % (script,))
    fonts = list_fonts(font_dirs)
    if not fonts:
        raise ValueError("font_metrics: no font files found in %s"
                         % (font_dirs if font_dirs is not None
                            else list(SYSTEM_FONT_DIRS),))
    if script == "arabic":
        arabic = [f for f in fonts if f["supports_arabic"]]
        picked = _pick(arabic, list(prefer or []) + list(
            DEFAULT_ARABIC_PREFER))
        if picked is not None:
            return {"family": picked["family"], "path": picked["path"],
                    "script": "arabic", "fallback": False,
                    "fallback_note": None}
        latin = _pick([f for f in fonts if f["supports_latin"]],
                      list(prefer or []) + list(DEFAULT_LATIN_PREFER))
        if latin is None:
            latin = fonts[0]
        return {"family": latin["family"], "path": latin["path"],
                "script": "arabic", "fallback": True,
                "fallback_note": (
                    "no Arabic font found locally; Latin fallback "
                    "%s used — Arabic glyphs will render as .notdef"
                    % latin["family"])}
    latin = _pick([f for f in fonts if f["supports_latin"]],
                  list(prefer or []) + list(DEFAULT_LATIN_PREFER))
    picked = latin if latin is not None else fonts[0]
    return {"family": picked["family"], "path": picked["path"],
            "script": "latin", "fallback": False,
            "fallback_note": None}


def _load_font(path, size):
    """حمّل خط PIL؛ مسار مفقود أو تالف يعيد خطأ واضحًا."""
    if not path or not os.path.isfile(path):
        raise FileNotFoundError(
            "font_metrics: font file not found: %r" % (path,))
    try:
        if path.lower().endswith(".ttc"):
            return ImageFont.truetype(path, size, index=0)
        return ImageFont.truetype(path, size)
    except OSError as exc:
        raise ValueError("font_metrics: cannot load font %r: %s"
                         % (path, exc))


def _check_size(size):
    try:
        size = int(size)
    except (TypeError, ValueError):
        raise ValueError("font_metrics: size must be a positive integer, "
                         "got %r" % (size,))
    if size <= 0:
        raise ValueError("font_metrics: size must be positive, got %d"
                         % size)
    return size


def measure_text(text, font_path=None, size=DEFAULT_SIZE, script=None,
                 prefer=None, font_dirs=None, font_family=None):
    """قِس نصًا بخط حقيقي؛ يعيد العرض والارتفاع والـ bbox.

    ``{"text", "width", "height", "bbox": [x0, y0, x1, y1],
    "length", "ascent", "descent", "size", "font_path",
    "font_family", "fallback"}`` — العرض/الارتفاع من
    ``getbbox``، والطول من ``getlength``. النص الفارغ
    عرضه وارتفاعه 0.
    """
    if not isinstance(text, str):
        raise ValueError("font_metrics: text must be a string")
    size = _check_size(size)
    script = script or detect_script(text)
    if script not in ("arabic", "latin"):
        raise ValueError("font_metrics: script must be 'arabic' or "
                         "'latin', got %r" % (script,))
    chosen = None
    if font_path is None:
        chosen = choose_font(script, prefer=prefer, font_dirs=font_dirs)
        font_path = chosen["path"]
    font = _load_font(font_path, size)
    ascent, descent = font.getmetrics()
    family = font_family or (chosen["family"] if chosen
                            else _family_from_filename(font_path))
    if text == "":
        return {"text": "", "width": 0, "height": 0,
                "bbox": [0, 0, 0, 0], "length": 0.0,
                "ascent": ascent, "descent": descent, "size": size,
                "font_path": font_path, "font_family": family,
                "fallback": bool(chosen and chosen["fallback"])}
    bbox = font.getbbox(text)
    return {"text": text, "width": bbox[2] - bbox[0],
            "height": bbox[3] - bbox[1],
            "bbox": [bbox[0], bbox[1], bbox[2], bbox[3]],
            "length": round(font.getlength(text), 3),
            "ascent": ascent, "descent": descent, "size": size,
            "font_path": font_path, "font_family": family,
            "fallback": bool(chosen and chosen["fallback"])}


def measure_lines(text, font_path=None, size=DEFAULT_SIZE, script=None,
                  prefer=None, font_dirs=None, font_family=None):
    """قِس نصًا متعدد السطور سطرًا سطرًا.

    يعيد ``{"lines": [...], "line_count", "max_width",
    "total_height", "size", "font_path", "font_family",
    "fallback"}``؛ ``total_height`` مجموع ارتفاع السطر
    (ascent + descent) لكل سطر.
    """
    if not isinstance(text, str):
        raise ValueError("font_metrics: text must be a string")
    size = _check_size(size)
    script = script or detect_script(text)
    chosen = None
    if font_path is None:
        chosen = choose_font(script, prefer=prefer, font_dirs=font_dirs)
        font_path = chosen["path"]
    family = font_family or (chosen["family"] if chosen else None)
    lines = []
    for line in text.split("\n"):
        lines.append(measure_text(line, font_path=font_path, size=size,
                                  script=script, font_family=family))
    line_height = lines[0]["ascent"] + lines[0]["descent"] if lines else 0
    return {"lines": lines,
            "line_count": len(lines),
            "max_width": max((ln["width"] for ln in lines), default=0),
            "total_height": line_height * len(lines),
            "size": size, "font_path": font_path,
            "font_family": (family or _family_from_filename(font_path)),
            "fallback": bool(chosen and chosen["fallback"])}


def font_metrics_report(text, size=DEFAULT_SIZE, script=None,
                        prefer=None, font_dirs=None):
    """تقرير كامل: الخط المختار ومساره وحجم الخط وقياسات كل سطر."""
    if not isinstance(text, str):
        raise ValueError("font_metrics: text must be a string")
    size = _check_size(size)
    script = script or detect_script(text)
    fonts = list_fonts(font_dirs)
    chosen = choose_font(script, prefer=prefer, font_dirs=font_dirs)
    measured = measure_lines(text, font_path=chosen["path"], size=size,
                             script=script,
                             font_family=chosen["family"])
    return {"capability": "text.font_metrics",
            "kind": FONT_METRICS_KIND,
            "text": text,
            "script": script,
            "size": size,
            "font_family": chosen["family"],
            "font_path": chosen["path"],
            "fallback": chosen["fallback"],
            "fallback_note": chosen["fallback_note"],
            "shaped": bool(features.check("raqm")),
            "arabic_font_available": any(
                f["supports_arabic"] for f in fonts),
            "fonts_found": len(fonts),
            "lines": measured["lines"],
            "line_count": measured["line_count"],
            "max_width": measured["max_width"],
            "total_height": measured["total_height"]}


# ---------------------------------------------------------- ربط السجل

def _font_metrics_handler(payload):
    if not isinstance(payload, dict) or "text" not in payload:
        raise ValueError("font_metrics needs {'text': ...}")
    return font_metrics_report(
        payload["text"], payload.get("size", DEFAULT_SIZE),
        payload.get("script"), payload.get("prefer"),
        payload.get("font_dirs"))


HANDLERS = {"text.font_metrics": _font_metrics_handler}
INFO = {
    "text.font_metrics": ("قياس عرض نص (عربي/لاتيني) بخط حقيقي "
                          "واختيار خط النظام حسب السكربت",
                          "text, size?, script?, prefer?, font_dirs?"),
}
