"""فحص النص العربي وتشكيل حروفه قبل عرضه على الشاشة.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة القلم الحي
(الالتزام c6f7f6d: ‏engine/film_typography.py و‏engine/arabic_shape.py)،
لا نسخ حرفي ولا استيراد منه.

جزءان:

* ``text.arabic_copy`` — فحص مصدر النص العربي (كلمات أغنية أو دعاء)
  قبل العرض: 11 قاعدة، الأخطاء تمنع التسليم والتحذيرات لا تمنعه.
* ``text.arabic_shaping`` — مطابقة تشكيل الحروف: 11 مسبار كلمة
  (ربط الحروف، لام-ألف، تشكيل) + 4 مسبار كسر سطور، والصحة هنا
  حد أدنى لا درجة: أي مسبار فاشل يمنع التسليم.

المكتبة القياسية فقط. جدول الربط بيانات يونيكود معلنة
(أشكال العرض لكل حرف)، لا كود منقول. إعادة الترتيب المرئي
مبسطة (مقاطع اتجاه مع تجميع الحرف وحركاته) وليست خوارزمية
الاتجاه الثنائي الكاملة؛ المسبارات تقارن مجموعات أشكال العرض
لا ترتيب السلسلة، فتبقى النتيجة حاسمة رغم التبسيط.
"""
import unicodedata

TATWEEL = "\u0640"
_MAX_CHARS_PER_LINE = 42
_MAX_LAST_WORD_STRETCH = 50

# القاعدة -> (الشدة، الوصف). الأخطاء تمنع التسليم.
ARABIC_COPY_RULES = (
    ("empty-line", "error", "سطر فارغ لا يعرض شيئًا"),
    ("tatweel-in-source", "error", "التطويل للضبط عند العرض فقط، لا في المصدر"),
    ("presentation-forms", "error", "أشكال عرض جاهزة تُشكَّل مرتين؛ المصدر يبقى بالترتيب المنطقي"),
    ("letter-spacing-arabic", "error", "تباعد الحروف يكسر ربط العربية؛ المدّ يكون بالتطويل"),
    ("too-fast-to-read", "error", "السطر يختفي قبل أن يُقرأ"),
    ("mixed-digits", "warning", "أرقام غربية وعربية-مشرقية في سطر واحد"),
    ("partial-tashkeel", "warning", "بعض الكلمات مشكولة وبعضها لا في سطر واحد"),
    ("bidi-controls", "warning", "محارف تحكم اتجاه صريحة من نسخ ولصق"),
    ("western-punctuation", "warning", "ترقيم غربي ملاصق لحروف عربية"),
    ("repeated-word", "warning", "الكلمة نفسها مرتين متتاليتين"),
    ("double-space", "warning", "مسافتان أو مسافة على الطرف"),
)
_COPY_SEVERITY = {code: sev for code, sev, _ in ARABIC_COPY_RULES}

_BIDI_CONTROLS = frozenset("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
_WESTERN_PUNCT = frozenset(",.?;:")
_ARABIC_INDIC_DIGITS = frozenset("٠١٢٣٤٥٦٧٨٩")
_EXTENDED_ARABIC_INDIC_DIGITS = frozenset("۰۱۲۳۴۵۶۷۸۹")

# الحرف -> (منفصل، نهائي، ابتدائي، وسطي)؛ None = الصورة غير موجودة.
_FORMS = {
    0x0621: (0xFE80, None, None, None),
    0x0622: (0xFE81, 0xFE82, None, None),
    0x0623: (0xFE83, 0xFE84, None, None),
    0x0624: (0xFE85, 0xFE86, None, None),
    0x0625: (0xFE87, 0xFE88, None, None),
    0x0626: (0xFE89, 0xFE8A, 0xFE8B, 0xFE8C),
    0x0627: (0xFE8D, 0xFE8E, None, None),
    0x0628: (0xFE8F, 0xFE90, 0xFE91, 0xFE92),
    0x0629: (0xFE93, 0xFE94, None, None),
    0x062A: (0xFE95, 0xFE96, 0xFE97, 0xFE98),
    0x062B: (0xFE99, 0xFE9A, 0xFE9B, 0xFE9C),
    0x062C: (0xFE9D, 0xFE9E, 0xFE9F, 0xFEA0),
    0x062D: (0xFEA1, 0xFEA2, 0xFEA3, 0xFEA4),
    0x062E: (0xFEA5, 0xFEA6, 0xFEA7, 0xFEA8),
    0x062F: (0xFEA9, 0xFEAA, None, None),
    0x0630: (0xFEAB, 0xFEAC, None, None),
    0x0631: (0xFEAD, 0xFEAE, None, None),
    0x0632: (0xFEAF, 0xFEB0, None, None),
    0x0633: (0xFEB1, 0xFEB2, 0xFEB3, 0xFEB4),
    0x0634: (0xFEB5, 0xFEB6, 0xFEB7, 0xFEB8),
    0x0635: (0xFEB9, 0xFEBA, 0xFEBB, 0xFEBC),
    0x0636: (0xFEBD, 0xFEBE, 0xFEBF, 0xFEC0),
    0x0637: (0xFEC1, 0xFEC2, 0xFEC3, 0xFEC4),
    0x0638: (0xFEC5, 0xFEC6, 0xFEC7, 0xFEC8),
    0x0639: (0xFEC9, 0xFECA, 0xFECB, 0xFECC),
    0x063A: (0xFECD, 0xFECE, 0xFECF, 0xFED0),
    0x0641: (0xFED1, 0xFED2, 0xFED3, 0xFED4),
    0x0642: (0xFED5, 0xFED6, 0xFED7, 0xFED8),
    0x0643: (0xFED9, 0xFEDA, 0xFEDB, 0xFEDC),
    0x0644: (0xFEDD, 0xFEDE, 0xFEDF, 0xFEE0),
    0x0645: (0xFEE1, 0xFEE2, 0xFEE3, 0xFEE4),
    0x0646: (0xFEE5, 0xFEE6, 0xFEE7, 0xFEE8),
    0x0647: (0xFEE9, 0xFEEA, 0xFEEB, 0xFEEC),
    0x0648: (0xFEED, 0xFEEE, None, None),
    0x0649: (0xFEEF, 0xFEF0, None, None),
    0x064A: (0xFEF1, 0xFEF2, 0xFEF3, 0xFEF4),
    # حروف فارسية/أردية تظهر غالبًا في العناوين بالحرف العربي
    0x0671: (0xFB50, 0xFB51, None, None),
    0x0679: (0xFB66, 0xFB67, 0xFB68, 0xFB69),
    0x067E: (0xFB56, 0xFB57, 0xFB58, 0xFB59),
    0x0686: (0xFB7A, 0xFB7B, 0xFB7C, 0xFB7D),
    0x0688: (0xFB88, 0xFB89, None, None),
    0x0691: (0xFB8C, 0xFB8D, None, None),
    0x0698: (0xFB8A, 0xFB8B, None, None),
    0x06A4: (0xFB6A, 0xFB6B, 0xFB6C, 0xFB6D),
    0x06A9: (0xFB8E, 0xFB8F, 0xFB90, 0xFB91),
    0x06AF: (0xFB92, 0xFB93, 0xFB94, 0xFB95),
    0x06BA: (0xFB9E, 0xFB9F, None, None),
    0x06BE: (0xFBAA, 0xFBAB, 0xFBAC, 0xFBAD),
    0x06C1: (0xFBA6, 0xFBA7, 0xFBA8, 0xFBA9),
    0x06CC: (0xFBFC, 0xFBFD, 0xFBFE, 0xFBFF),
    0x06D2: (0xFBAE, 0xFBAF, None, None),
}
_LAM = 0x0644
_LAM_ALEF = {0x0622: (0xFEF5, 0xFEF6), 0x0623: (0xFEF7, 0xFEF8),
             0x0625: (0xFEF9, 0xFEFA), 0x0627: (0xFEFB, 0xFEFC)}
_ZWJ, _ZWNJ = 0x200D, 0x200C
_MIRROR = {"(": ")", ")": "(", "[": "]", "]": "[",
           "{": "}", "}": "{", "«": "»", "»": "«"}


def _is_arabic_letter(ch):
    cp = ord(ch)
    return ((0x0620 <= cp <= 0x06FF or 0x0750 <= cp <= 0x077F
             or 0x08A0 <= cp <= 0x08FF)
            and unicodedata.category(ch) == "Lo")


def _is_arabic_script(ch):
    return ("\u0600" <= ch <= "\u06ff" or "\u0750" <= ch <= "\u077f"
            or "\u08a0" <= ch <= "\u08ff")


def _is_diacritic(ch):
    return "\u064b" <= ch <= "\u0655" or ch == "\u0670"


def _has_presentation_form(text):
    return any("\ufb50" <= ch <= "\ufdff" or "\ufe70" <= ch <= "\ufeff"
               for ch in text)


def read_time_s(word_count):
    """زمن القراءة: ‏max(1.5, كلمات × 0.35 + 0.5)‏ ثانية."""
    return max(1.5, float(word_count) * 0.35 + 0.5)


# ---------------------------------------------------------- فحص النص

def _copy_line_findings(text, index, duration_s):
    """ملاحظات سطر واحد؛ duration_s‏ None يتخطى قاعدة زمن القراءة."""
    findings = []

    def add(code, message, hint):
        findings.append({"line": index, "code": code,
                         "severity": _COPY_SEVERITY[code],
                         "message": message, "hint": hint})

    if not text.strip():
        add("empty-line", "السطر %d فارغ" % index,
            "احذف السطر الفارغ أو املأه")
        return findings
    if text != text.strip() or "  " in text:
        add("double-space", "السطر %d فيه مسافتان أو مسافة على الطرف" % index,
            "وحّد المسافات ولا تترك مسافة في البداية أو النهاية")
    if TATWEEL in text:
        word = next((w for w in text.split() if TATWEEL in w), text)
        add("tatweel-in-source",
            "تطويل في %r في السطر %d" % (word, index),
            "احذف التطويل من المصدر؛ الضبط يضيفه عند العرض")
    if _has_presentation_form(text):
        add("presentation-forms",
            "أشكال عرض جاهزة في السطر %d" % index,
            "أعد كتابة السطر بالترتيب المنطقي؛ العارض يشكّله")
    words = text.split()
    for i, word in enumerate(words):
        if i and word == words[i - 1]:
            add("repeated-word",
                "%r مكررة في السطر %d" % (word, index),
                "احذف الكلمة المكررة")
            break
    has_arabic_digits = any(ch in _ARABIC_INDIC_DIGITS
                            or ch in _EXTENDED_ARABIC_INDIC_DIGITS
                            for ch in text)
    has_western_digits = any(ch.isascii() and ch.isdigit() for ch in text)
    if has_arabic_digits and has_western_digits:
        add("mixed-digits",
            "أرقام غربية وعربية-مشرقية في السطر %d" % index,
            "اختر نمط أرقام واحدًا للسطر")
    vocalised = [w for w in words if any(_is_diacritic(ch) for ch in w)]
    if vocalised and len(vocalised) < len(words):
        add("partial-tashkeel",
            "%d من %d كلمات مشكولة في السطر %d"
            % (len(vocalised), len(words), index),
            "شكّل السطر كله أو اتركه كله بلا تشكيل")
    if any(ch in _BIDI_CONTROLS for ch in text):
        add("bidi-controls",
            "محارف تحكم اتجاه في السطر %d" % index,
            "احذف محارف التحكم؛ العارض يرتب المقاطع")
    for i, ch in enumerate(text):
        if ch in _WESTERN_PUNCT:
            before = text[i - 1] if i else ""
            after = text[i + 1] if i + 1 < len(text) else ""
            if _is_arabic_script(before) or _is_arabic_script(after):
                add("western-punctuation",
                    "%r ملاصقة لعربية في السطر %d" % (ch, index),
                    "استخدم ، للفاصلة و؟ للاستفهام و؛ للفاصلة المنقوطة")
                break
    if duration_s is not None:
        need = read_time_s(len(words))
        if float(duration_s) < need:
            add("too-fast-to-read",
                "السطر %d يحتاج %.1f ث لقراءته، وعلى الشاشة %.1f ث"
                % (index, need, float(duration_s)),
                "أطل مدة السطر أو قسّمه")
    return findings


def arabic_copy_plan(lines, letter_spacing_px=0.0):
    """افحص سطور نص عربي قبل عرضها.

    ``lines`` قائمة نصوص أو قواميس ‏{"text": ..., "duration_s": ...}‏
    (‏start_s‏/‏end_s‏ يشتقان المدة أيضًا). ‏letter_spacing_px‏ إعداد
    العرض للكتلة كلها: أي تباعد موجب على نص عربي خطأ. نص أو قاموس
    واحد يُقبل كسطر واحد.
    """
    if isinstance(lines, (str, dict)):
        lines = [lines]
    if letter_spacing_px is None:
        letter_spacing_px = 0.0
    spacing = float(letter_spacing_px)
    if spacing < 0:
        raise ValueError("letter_spacing_px must be >= 0")
    rows, findings = [], []
    for i, raw in enumerate(lines):
        if isinstance(raw, dict):
            text = str(raw.get("text", ""))
            duration = raw.get("duration_s")
            if duration is None and raw.get("start_s") is not None \
                    and raw.get("end_s") is not None:
                duration = float(raw["end_s"]) - float(raw["start_s"])
        else:
            text, duration = str(raw), None
        row_findings = _copy_line_findings(text, i, duration)
        rows.append({"index": i, "text": text, "words": text.split(),
                     "duration_s": duration,
                     "read_time_s": read_time_s(len(text.split())),
                     "findings": row_findings})
        findings.extend(row_findings)
    if spacing > 0 and any(any(_is_arabic_letter(ch) for ch in row["text"])
                           for row in rows):
        findings.append({"line": None, "code": "letter-spacing-arabic",
                         "severity": "error",
                         "message": "تباعد حروف %.1f بكسل على نص عربي"
                         % spacing,
                         "hint": "اجعل التباعد صفرًا ومدّ بالتطويل"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"kind": "arabic_copy", "letter_spacing_px": spacing,
            "lines": rows, "findings": findings,
            "errors": errors, "warnings": warnings, "ok": errors == 0}


def arabic_copy_check(plan):
    """تحقق من قاموس ‏arabic_copy_plan‏؛ يعيد نتيجة البوابة."""
    if not isinstance(plan, dict) or plan.get("kind") != "arabic_copy":
        raise ValueError("not an arabic_copy_plan dict")
    findings = plan.get("findings", [])
    errors = sum(1 for f in findings if f.get("severity") == "error")
    warnings = sum(1 for f in findings if f.get("severity") == "warning")
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings}


def arabic_copy_report(plan):
    """نتيجة البوابة + عدد كل قاعدة لخطة فحص نص واحدة."""
    result = arabic_copy_check(plan)
    by_rule = {}
    for f in result["findings"]:
        by_rule[f["code"]] = by_rule.get(f["code"], 0) + 1
    result["by_rule"] = by_rule
    result["text"] = arabic_copy_text(plan)
    return result


def arabic_copy_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    result = arabic_copy_check(plan)
    lines = ["فحص النص العربي: %d خطأ، %d تحذير — %s"
             % (result["errors"], result["warnings"],
                "يسلَّم" if result["ok"] else "ممنوع التسليم")]
    for f in result["findings"]:
        where = "السطر %d" % f["line"] if f["line"] is not None else "الخطة"
        lines.append("%s [%s] %s" % (where, f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- التشكيل

def _joining_kind(ch):
    """نوع ربط الحرف: D يربط الطرفين، R يربط السابق فقط،
    C موصول، T شفاف (تشكيل)، U غير رابط."""
    cp = ord(ch)
    forms = _FORMS.get(cp)
    if forms is not None:
        if forms[2] is not None:
            return "D"
        if forms[1] is not None:
            return "R"
        return "U"
    if cp in (ord(TATWEEL), _ZWJ):
        return "C"
    if cp == _ZWNJ:
        return "U"
    cat = unicodedata.category(ch)
    if cat in ("Mn", "Me") or (cat == "Cf" and cp != _ZWNJ):
        return "T"
    return "U"


def _shape_logical(text):
    """حوّل النص المنطقي إلى أشكال عرض متصلة (قبل إعادة الترتيب).

    يمر مرتين: الأولى تحسب لكل حرف هل يربط السابق واللاحق
    (متخطية التشكيل)، والثانية تختار الصورة وتدمج لام-ألف.
    التشكيل يبقى مع حرفه؛ الحروف العربية بلا صور في الجدول
    تُسجَّل غير مدعومة.
    """
    chars = list(text)
    kinds = [_joining_kind(c) for c in chars]
    n = len(chars)
    joins_left = [False] * n
    joins_right = [False] * n
    for i in range(n):
        if kinds[i] not in ("D", "R"):
            continue
        p = i - 1
        while p >= 0 and kinds[p] == "T":
            p -= 1
        if p >= 0 and kinds[p] in ("D", "C") and kinds[i] in ("R", "D"):
            joins_left[i] = True
        if kinds[i] == "D":
            q = i + 1
            while q < n and kinds[q] == "T":
                q += 1
            if q < n and kinds[q] in ("R", "D", "C"):
                joins_right[i] = True
    out, unsupported, skip = [], set(), set()
    for i, ch in enumerate(chars):
        if i in skip:
            continue
        cp = ord(ch)
        forms = _FORMS.get(cp)
        if forms is None:
            if _is_arabic_letter(ch):
                unsupported.add("U+%04X" % cp)
            out.append(ch)
            continue
        if cp == _LAM:
            q = i + 1
            while q < n and kinds[q] == "T":
                q += 1
            if q < n and ord(chars[q]) in _LAM_ALEF:
                iso, fin = _LAM_ALEF[ord(chars[q])]
                out.append(chr(fin if joins_left[i] else iso))
                out.extend(chars[i + 1:q])  # تشكيل اللام يبقى مع الرباط
                skip.add(q)
                continue
        iso, fin, ini, med = forms
        if joins_left[i] and joins_right[i] and med:
            form = med
        elif joins_left[i] and fin:
            form = fin
        elif joins_right[i] and ini:
            form = ini
        else:
            form = iso
        out.append(chr(form))
    return "".join(out), sorted(unsupported)


def _reorder_visual(joined):
    """أعد ترتيب النص المشكّل للعرض (مقاطع اتجاه مبسطة).

    الحرف وحركاته عنقود واحد لا ينفصل. في فقرة عربية تُعكَس
    المقاطع العربية وتُعكَس ترتيب المقاطع نفسها؛ المقاطع
    اللاتينية تبقى بترتيب قراءتها، والأقواس تُعكَس في المقاطع
    العربية. ليس خوارزمية اتجاه كاملة: لا تضمينات صريحة.
    """
    clusters = []
    for ch in joined:
        if clusters and unicodedata.category(ch) in ("Mn", "Me"):
            clusters[-1].append(ch)
        else:
            clusters.append([ch])

    def strong(ch):
        return unicodedata.bidirectional(ch)

    para_rtl = True
    for cluster in clusters:
        b = strong(cluster[0])
        if b == "L":
            para_rtl = False
            break
        if b in ("R", "AL"):
            break
    if not para_rtl:
        return joined
    runs = []
    for cluster in clusters:
        b = strong(cluster[0])
        cls = "R" if b in ("R", "AL") else ("L" if b == "L" else "N")
        if runs and runs[-1][0] == cls:
            runs[-1][1].append(cluster)
        else:
            runs.append([cls, [cluster]])
    for i, (cls, _) in enumerate(runs):
        if cls == "N":
            runs[i][0] = runs[i - 1][0] if i else "R"
    out = []
    for cls, group in reversed(runs):
        if cls == "R":
            group = list(reversed(group))
        for cluster in group:
            for ch in cluster:
                if cls == "R":
                    ch = _MIRROR.get(ch, ch)
                out.append(ch)
    return "".join(out)


def is_shaped(text):
    """صحيح إذا كان النص يحمل أشكال عرض فعلًا (مشكَّل مسبقًا)."""
    return isinstance(text, str) and any(
        0xFB50 <= ord(c) <= 0xFDFF or 0xFE70 <= ord(c) <= 0xFEFF
        for c in text)


def needs_shaping(text):
    """صحيح إذا كان في النص حروف يمين-ليسار غير مشكَّلة بعد."""
    if not isinstance(text, str) or not text or is_shaped(text):
        return False
    return any(unicodedata.bidirectional(c) in ("R", "AL") for c in text)


def shape(text, direction="auto"):
    """شكّل نصًا منطقيًا لعارض بلا مشكّل.

    يعيد ‏{"visual": str, "changed": bool, "unsupported": [...]}‏.
    نص مشكَّل مسبقًا يعاد كما هو ولا يُشكَّل مرتين أبدًا.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    if direction not in ("auto", "rtl", "ltr"):
        raise ValueError("direction must be 'auto', 'rtl' or 'ltr'")
    if not text or is_shaped(text) or not needs_shaping(text):
        return {"visual": text, "changed": False, "unsupported": []}
    logical = unicodedata.normalize("NFC", text)
    joined, unsupported = _shape_logical(logical)
    visual = _reorder_visual(joined) if direction != "ltr" else joined
    return {"visual": visual, "changed": visual != text,
            "unsupported": unsupported}


def wrap_lines(text, max_chars=_MAX_CHARS_PER_LINE):
    """قسّم نص تعليق إلى سطور بحد أقصى ‏max_chars‏ حرفًا.

    الكلمات لا تُقسَّم أبدًا. الكلمة الأخيرة وحدها في سطر
    تلتحق بالسطر السابق إذا بقي السطر الممدود ضمن ~50 حرفًا.
    """
    words = str(text).split()
    if not words:
        return []
    lines = []
    cur = words[0]
    for word in words[1:]:
        if len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    if (len(lines) >= 2 and len(lines[-1].split()) == 1
            and len(lines[-2]) + 1 + len(lines[-1])
            <= _MAX_LAST_WORD_STRETCH):
        lines[-2] = lines[-2] + " " + lines[-1]
        lines.pop()
    return lines


# مسبارات الكلمات: الصور المتوقعة مجموعة نقاط كود، تحققنا منها
# يدويًا بقواعد الربط في يونيكود: سلام (سين ابتدائية + لام-ألف
# نهائية + ميم منفصلة)، كتاب، رأيت (راء وألف يربطان السابق فقط)،
# بسم، الله، محمد، بيت، قلب، لا (رباط لام-ألف منفصل)، السلام
# (رباط لام-ألف نهائي)، مُحَمَّد (يحتفظ بالحركات الأربع).
ARABIC_SHAPING_WORD_PROBES = (
    {"word": "سلام", "kind": "joining",
     "forms": frozenset({0xFEB3, 0xFEFC, 0xFEE1})},
    {"word": "كتاب", "kind": "joining",
     "forms": frozenset({0xFEDB, 0xFE98, 0xFE8E, 0xFE8F})},
    {"word": "رأيت", "kind": "joining",
     "forms": frozenset({0xFEAD, 0xFE83, 0xFEF3, 0xFE96})},
    {"word": "بسم", "kind": "joining",
     "forms": frozenset({0xFE91, 0xFEB4, 0xFEE2})},
    {"word": "الله", "kind": "joining",
     "forms": frozenset({0xFE8D, 0xFEDF, 0xFEE0, 0xFEEA})},
    {"word": "محمد", "kind": "joining",
     "forms": frozenset({0xFEE3, 0xFEA4, 0xFEE4, 0xFEAA})},
    {"word": "بيت", "kind": "joining",
     "forms": frozenset({0xFE91, 0xFEF4, 0xFE96})},
    {"word": "قلب", "kind": "joining",
     "forms": frozenset({0xFED7, 0xFEE0, 0xFE90})},
    {"word": "لا", "kind": "lam_alef",
     "forms": frozenset({0xFEFB}), "ligature": 0xFEFB},
    {"word": "السلام", "kind": "lam_alef",
     "forms": frozenset({0xFE8D, 0xFEDF, 0xFEB4, 0xFEFC, 0xFEE1}),
     "ligature": 0xFEFC},
    {"word": "مُحَمَّد", "kind": "tashkeel",
     "forms": frozenset({0xFEE3, 0xFEA4, 0xFEE4, 0xFEAA}),
     "diacritics": 4},
)

# مسبارات كسر السطور: اللف المتوقع محسوب يدويًا من قواعد
# ‏wrap_lines‏ المعلنة (ملاءمة جشعة، الكلمات لا تُقسَّم، الكلمة
# الأخيرة وحدها تلتحق بالسابق ضمن ~50 حرفًا).
ARABIC_SHAPING_LINE_BREAK_PROBES = (
    {"text": "السلام عليكم ورحمة الله وبركاته", "max_chars": 20,
     "lines": ["السلام عليكم ورحمة", "الله وبركاته"]},
    {"text": "السلام عليكم ورحمة الله وبركاته", "max_chars": 10,
     "lines": ["السلام", "عليكم", "ورحمة الله وبركاته"]},
    {"text": "بسم الله الرحمن الرحيم", "max_chars": 42,
     "lines": ["بسم الله الرحمن الرحيم"]},
    {"text": "", "max_chars": 20, "lines": []},
)

ARABIC_SHAPING_TARGETS = {
    "pass_rate": 1.0,
    "max_unsupported": 0,
    "word_probes": len(ARABIC_SHAPING_WORD_PROBES),
    "line_break_probes": len(ARABIC_SHAPING_LINE_BREAK_PROBES),
    "reference_line_breaks": (19346, 19346),
    "reference_word_breaks": (1944, 1944),
    "reference_sentence_breaks": (512, 512),
    "reference": "harfara/harfara (MIT)، مقارَن بـ HarfBuzz",
}

_SHAPING_CODES = {
    "joining-form": "error",
    "lam-alef-ligature": "error",
    "tashkeel-lost": "error",
    "unsupported-codepoint": "error",
    "double-shape": "error",
    "line-break-count": "error",
    "line-break-content": "error",
}


def _probe_forms(visual):
    """نقاط كود أشكال العرض في نص مشكَّل."""
    return sorted({ord(ch) for ch in visual
                   if 0xFB50 <= ord(ch) <= 0xFDFF
                   or 0xFE70 <= ord(ch) <= 0xFEFF})


def _probe_diacritics(text):
    return sum(1 for ch in text if _is_diacritic(ch))


def _word_probe_row(probe, index):
    """مرّر مسبار كلمة واحدة في ‏shape‏؛ يعيد صفّه."""
    word = probe["word"]
    shaped = shape(word)
    visual = shaped["visual"]
    actual_forms = _probe_forms(visual)
    expected_forms = sorted(probe["forms"])
    row = {"index": index, "kind": probe["kind"], "word": word,
           "expected_forms": ["U+%04X" % cp for cp in expected_forms],
           "actual_forms": ["U+%04X" % cp for cp in actual_forms],
           "unsupported": list(shaped["unsupported"]),
           "findings": []}
    if probe["kind"] == "tashkeel":
        row["diacritics_expected"] = probe["diacritics"]
        row["diacritics_actual"] = _probe_diacritics(visual)
    if probe["kind"] == "lam_alef":
        row["ligature"] = "U+%04X" % probe["ligature"]

    def add(code, message, hint):
        row["findings"].append(
            {"probe": index, "code": code,
             "severity": _SHAPING_CODES[code],
             "message": message, "hint": hint})

    if actual_forms != expected_forms:
        add("joining-form",
            "%r شُكّلت إلى %s، والمتوقع %s"
            % (word, ", ".join("U+%04X" % cp for cp in actual_forms)
               or "لا شيء",
               ", ".join("U+%04X" % cp for cp in expected_forms)),
            "راجع جدول الربط؛ المسبار متحقق منه بقواعد يونيكود")
    unshaped = [ch for ch in visual if _is_arabic_letter(ch)]
    if unshaped:
        add("joining-form",
            "%r تترك حروفًا منطقية بلا تشكيل: %s"
            % (word, ", ".join("U+%04X" % ord(ch) for ch in unshaped)),
            "كل حرف عربي يجب أن يصل إلى صورة عرض")
    if probe["kind"] == "lam_alef" \
            and chr(probe["ligature"]) not in visual:
        add("lam-alef-ligature",
            "%r بلا رباط لام-ألف U+%04X"
            % (word, probe["ligature"]),
            "لام + ألف يجب أن تندمجا في رباط واحد")
    if probe["kind"] == "tashkeel" \
            and row["diacritics_actual"] != probe["diacritics"]:
        add("tashkeel-lost",
            "%r تحتفظ بـ %d من %d حركات"
            % (word, row["diacritics_actual"], probe["diacritics"]),
            "التشكيل يركب مع حرفه في التشكيل")
    if shaped["unsupported"]:
        add("unsupported-codepoint",
            "%r فيها نقاط كود غير مدعومة: %s"
            % (word, ", ".join(shaped["unsupported"])),
            "أضف صور الربط الناقصة إلى الجدول أو ارفض الحرف")
    reshaped = shape(visual)
    if reshaped["changed"] or reshaped["visual"] != visual:
        add("double-shape",
            "%r تُشكَّل مرتين: التمريرة الثانية تغيّر الناتج"
            % word,
            "تشكيل نص مشكَّل يجب أن يكون بلا أثر")
    row["passed"] = not row["findings"]
    return row


def _break_probe_row(probe, index):
    """مرّر مسبار كسر سطر واحد في ‏wrap_lines‏؛ يعيد صفّه."""
    actual = wrap_lines(probe["text"], probe["max_chars"])
    expected = list(probe["lines"])
    row = {"index": index, "text": probe["text"],
           "max_chars": probe["max_chars"],
           "expected_lines": expected, "actual_lines": actual,
           "findings": []}

    def add(code, message, hint):
        row["findings"].append(
            {"probe": index, "code": code,
             "severity": _SHAPING_CODES[code],
             "message": message, "hint": hint})

    if len(actual) != len(expected):
        add("line-break-count",
            "%d سطرًا لـ %r عند %d حرفًا، والمتوقع %d"
            % (len(actual), probe["text"], probe["max_chars"],
               len(expected)),
            "راجع wrap_lines؛ اللف المتوقع محسوب من قواعده المعلنة")
    elif actual != expected:
        add("line-break-content",
            "لفّ %r عند %d حرفًا هو %r، والمتوقع %r"
            % (probe["text"], probe["max_chars"], actual, expected),
            "كلمة انتقلت للسطر الخطأ؛ راجع الملاءمة الجشعة وقاعدة الكلمة الأخيرة")
    split = [w for line in actual for w in line.split()
             if w not in probe["text"].split()]
    if split:
        add("line-break-content",
            "اللفّ يقسم كلمة: %r" % split[0],
            "الكلمات لا تُقسَّم أبدًا عبر السطور")
    row["passed"] = not row["findings"]
    return row


def _normalise_forms(forms):
    if isinstance(forms, (set, frozenset)):
        return frozenset(forms)
    if isinstance(forms, (list, tuple)):
        return frozenset(forms)
    return forms


def arabic_shaping_conformance_plan(word_probes=None,
                                     line_break_probes=None):
    """شغّل مشكّل الوردة البيضاء على مجموعة مطابقة التشكيل.

    المسبارات الافتراضية هي المجموعة الثابتة المتحقق منها؛
    يمكن تمرير مسبارات أخرى بالشكل نفسه (مسبار الكلمة يحتاج
    ‏word‏ و‏kind‏ و‏forms‏؛ لام-ألف يحتاج ‏ligature‏ أيضًا،
    والتشكيل يحتاج ‏diacritics‏؛ مسبار الكسر يحتاج ‏text‏
    و‏max_chars‏ و‏lines‏). كل ملاحظة خطأ: الصحة حد أدنى،
    فالخطة لا تُسلَّم إلا بنجاح كل المسبارات.
    """
    if word_probes is None:
        word_probes = ARABIC_SHAPING_WORD_PROBES
    if line_break_probes is None:
        line_break_probes = ARABIC_SHAPING_LINE_BREAK_PROBES
    word_rows, findings = [], []
    for i, probe in enumerate(word_probes):
        if not isinstance(probe, dict) or not isinstance(
                probe.get("word"), str) or not probe["word"]:
            raise ValueError("word probe %d needs a non-empty 'word'" % i)
        if probe.get("kind") not in ("joining", "lam_alef", "tashkeel"):
            raise ValueError(
                "word probe %d kind must be joining, lam_alef or "
                "tashkeel" % i)
        forms = _normalise_forms(probe.get("forms"))
        if not isinstance(forms, frozenset) or not forms \
                or not all(isinstance(cp, int) for cp in forms):
            raise ValueError(
                "word probe %d needs 'forms' as a non-empty set of "
                "code points" % i)
        probe = dict(probe, forms=forms)
        if probe["kind"] == "lam_alef" \
                and not isinstance(probe.get("ligature"), int):
            raise ValueError(
                "lam_alef probe %d needs an int 'ligature'" % i)
        if probe["kind"] == "tashkeel" \
                and not isinstance(probe.get("diacritics"), int):
            raise ValueError(
                "tashkeel probe %d needs an int 'diacritics'" % i)
        row = _word_probe_row(probe, i)
        word_rows.append(row)
        findings.extend(row["findings"])
    break_rows = []
    for i, probe in enumerate(line_break_probes):
        if not isinstance(probe, dict) or not isinstance(
                probe.get("text"), str) \
                or not isinstance(probe.get("max_chars"), int) \
                or probe["max_chars"] <= 0 \
                or not isinstance(probe.get("lines"), (list, tuple)):
            raise ValueError(
                "line-break probe %d needs 'text', a positive "
                "'max_chars' and a 'lines' list" % i)
        row = _break_probe_row(probe, i)
        break_rows.append(row)
        findings.extend(row["findings"])
    passed = sum(1 for r in word_rows + break_rows if r["passed"])
    total = len(word_rows) + len(break_rows)
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"kind": "arabic_shaping_conformance",
            "targets": dict(ARABIC_SHAPING_TARGETS),
            "word_probes": word_rows,
            "line_break_probes": break_rows,
            "findings": findings,
            "probes": total, "passed": passed,
            "errors": errors, "warnings": 0,
            "ok": errors == 0 and total > 0}


def arabic_shaping_conformance_check(plan):
    """تحقق من قاموس ‏arabic_shaping_conformance_plan‏."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "arabic_shaping_conformance":
        raise ValueError("not an arabic_shaping_conformance_plan dict")
    findings = plan.get("findings", [])
    errors = sum(1 for f in findings if f.get("severity") == "error")
    warnings = sum(1 for f in findings
                   if f.get("severity") == "warning")
    return {"ok": errors == 0 and plan.get("probes", 0) > 0,
            "errors": errors, "warnings": warnings,
            "probes": plan.get("probes", 0),
            "passed": plan.get("passed", 0),
            "findings": findings}


def arabic_shaping_conformance_report(plan):
    """نتيجة البوابة + عدد كل رمز + الأرقام المرجعية لخطة واحدة."""
    result = arabic_shaping_conformance_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["reference"] = {
        "harfara_line_breaks": "%d/%d"
        % ARABIC_SHAPING_TARGETS["reference_line_breaks"],
        "harfara_word_breaks": "%d/%d"
        % ARABIC_SHAPING_TARGETS["reference_word_breaks"],
        "harfara_sentence_breaks": "%d/%d"
        % ARABIC_SHAPING_TARGETS["reference_sentence_breaks"],
        "source": ARABIC_SHAPING_TARGETS["reference"]}
    result["text"] = arabic_shaping_conformance_text(plan)
    return result


def arabic_shaping_conformance_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    result = arabic_shaping_conformance_check(plan)
    lines = ["مطابقة التشكيل العربي: %d/%d مسبارًا ناجحًا، %d خطأ — %s"
             % (result["passed"], result["probes"], result["errors"],
                "يسلَّم" if result["ok"] else "ممنوع التسليم")]
    for f in result["findings"]:
        lines.append("المسبار %d [%s] %s"
                     % (f["probe"], f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _copy_handler(payload):
    if not isinstance(payload, dict) or "lines" not in payload:
        raise ValueError("arabic_copy needs {'lines': [...]}")
    if not isinstance(payload["lines"], list):
        raise ValueError("lines must be a list")
    return arabic_copy_report(
        arabic_copy_plan(payload["lines"],
                         payload.get("letter_spacing_px", 0.0)))


def _shaping_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("arabic_shaping needs an object payload")
    word_probes = payload.get("word_probes")
    break_probes = payload.get("line_break_probes")
    if word_probes is not None:
        word_probes = [dict(p, forms=_normalise_forms(p.get("forms")))
                       if isinstance(p, dict) else p
                       for p in word_probes]
    return arabic_shaping_conformance_report(
        arabic_shaping_conformance_plan(word_probes, break_probes))


HANDLERS = {"text.arabic_copy": _copy_handler,
            "text.arabic_shaping": _shaping_handler}
INFO = {
    "text.arabic_copy": ("افحص نصًا عربيًا قبل عرضه — 11 قاعدة نسخ",
                         "lines[], letter_spacing_px?"),
    "text.arabic_shaping": ("طابق تشكيل الحروف العربية وكسر السطور — 11 مسبار كلمة + 4 مسبار سطر",
                            "word_probes[]?, line_break_probes[]?"),
}
