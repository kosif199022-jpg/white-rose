"""استيراد LRC: كلمات موقّتة بالكلمة من ملف LRC نفسه.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
القلم الحي (beat_sync: parse_lrc_text وparse_enhanced_lrc_text
والخطة والفحص والتقرير — نموذج فقط، لا نسخ حرفي ولا استيراد):

* الصيغة العادية: وسم السطر ``[mm:ss.xx]`` ثم نص السطر؛ نهاية
  السطر هي بداية السطر التالي، ونهاية السطر الأخير غير معلومة.
* الصيغة المحسّنة (enhanced LRC): وسم السطر ثم وسم زمني
  ``<mm:ss.xx>`` قبل كل كلمة؛ نهاية كل كلمة هي بداية التالية،
  ونهاية آخر كلمة في السطر هي بداية السطر التالي؛ وسطر وسمٍ
  وحيد ``[mm:ss.xx]`` في النهاية يغلق آخر كلمة، وبدونه تبقى
  بلا نهاية فتُسقَط من الأزمنة الموقّتة وتُسجَّل — لا تُخمَّن
  لها نهاية أبدًا.
* الكلمة الأقصر من 0.10 ثانية لا تُقرأ (رقم النموذج المدروس).

إضافات الوردة (موثّقة هنا لا في النموذج): سطور التعليق التي
تبدأ بـ ``#`` تُتخطَّى، والسطر العادي الذي يحمل أكثر من وسم
زمني في أوله يتكرر نصه عند كل وسم، ووسم ``[offset:...]`` يُتجاهل
ولا يُزاح به أي زمن بصمت. التشكيل العربي يُحفَظ كما هو في
الكلمات؛ لا تطبيع ولا تجريد.

المكتبة القياسية فقط. كل الأزمنة بالثواني (float)، والكلمات
في ``word_times`` قواميس ``{"word", "start", "end"}`` جاهزة
لـ JSON وللتحويل إلى مدخل ``text.kinetic_words``.
"""

MIN_WORD_S = 0.10  # الكلمة الأقصر من 0.10 ث لا تُقرأ (رقم النموذج)

LRC_KIND = "white-rose-lrc/1"

_FINDING_CODES = ("word-too-short", "time-order", "word-overlap",
                  "zero-duration", "open-final-word",
                  "plain-lrc-no-word-times", "empty-line")


def _stamp_to_seconds(stamp):
    """حوّل ``mm:ss.xx`` إلى ثوانٍ؛ خطأ في الصيغة يرفع ValueError."""
    parts = stamp.split(":")
    if len(parts) != 2:
        raise ValueError("bad timestamp %r: expected mm:ss.xx" % stamp)
    minutes, seconds = parts
    if not minutes.isdigit() or not minutes:
        raise ValueError("bad timestamp %r: minutes must be digits"
                         % stamp)
    try:
        sec = float(seconds)
    except ValueError:
        raise ValueError("bad timestamp %r: seconds must be a number"
                         % stamp)
    if sec < 0.0 or sec >= 60.0:
        raise ValueError("bad timestamp %r: seconds must be under 60"
                         % stamp)
    return round(int(minutes) * 60.0 + sec, 3)


def _read_stamp_at(text, pos):
    """اقرأ وسمًا زمنيًا يبدأ عند ``pos``.

    يعيد (ثوانٍ، موضع ما بعد الوسم) أو None إن لم يكن هنا وسم
    زمني أصلًا. وسمٌ بالشكل الصحيح وقيمة خاطئة (ثوانٍ ≥ 60)
    خطأ صريح لا نص عادي.
    """
    i = pos
    while i < len(text) and text[i].isdigit():
        i += 1
    if i == pos or i >= len(text) or text[i] != ":":
        return None
    j = i + 1
    digits = 0
    while j < len(text) and text[j].isdigit():
        j += 1
        digits += 1
    if digits == 0:
        return None
    if j < len(text) and text[j] == ".":
        k = j + 1
        frac = 0
        while k < len(text) and text[k].isdigit():
            k += 1
            frac += 1
        if frac == 0:
            return None
        j = k
    return (_stamp_to_seconds(text[pos:j]), j)


def _scan_word_tags(text):
    """ابحث عن وسوم الكلمات ``<mm:ss.xx>`` في نص سطر.

    يعيد قائمة (موضع ``<``، موضع ما بعد ``>``، ثوانٍ). ``<`` لا
    يليه وسم زمني بالشكل الصحيح يُترَك نصًا عاديًا.
    """
    tags = []
    i = 0
    while i < len(text):
        if text[i] != "<":
            i += 1
            continue
        found = _read_stamp_at(text, i + 1)
        if found is None:
            i += 1
            continue
        seconds, end = found
        if end >= len(text) or text[end] != ">":
            i += 1
            continue
        tags.append((i, end + 1, seconds))
        i = end + 1
    return tags


def _split_leading_line_tags(text):
    """اقرأ وسوم السطور ``[...]`` المتتالية في أول النص.

    يعيد (قائمة ثوانٍ، باقي النص). وسم بيانات ``[ti:...]`` لا
    يمر من هنا (يُفحَص قبله)؛ وسم بلا ``]`` أو بمحتوى ليس
    وسمًا زمنيًا خطأ صريح.
    """
    stamps = []
    rest = text
    while rest.startswith("["):
        close = rest.find("]")
        if close < 0:
            raise ValueError("unclosed timestamp bracket: %r" % text)
        inside = rest[1:close]
        found = _read_stamp_at(inside, 0)
        if found is None or found[1] != len(inside):
            raise ValueError("not a timestamp tag: [%s]" % inside)
        stamps.append(found[0])
        rest = rest[close + 1:]
    return stamps, rest


def _is_metadata_line(line):
    """سطر بيانات ``[ti:...]`` ونحوه: وسم حروف ثم نقطتان."""
    if not line.startswith("["):
        return False
    close = line.find("]")
    if close < 0:
        return False
    inside = line[1:close]
    if ":" not in inside:
        return False
    head = inside.split(":", 1)[0]
    return head.isalpha() and head.isascii()


def _content_lines(text):
    """سطور المحتوى: تُتخطَّى الفارغة والتعليقات ووسوم البيانات."""
    if not isinstance(text, str):
        raise ValueError("lrc: lrc_text must be a string")
    out = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            continue
        if _is_metadata_line(line):
            continue
        out.append((number, line))
    if not out:
        raise ValueError("lrc: no lyric lines found")
    return out


def _close_last_word(lines, close_s, number, raw):
    """أغلق آخر كلمة في آخر سطر بوسم وحيد؛ خطأ إن لم يوجد أو أُغلق."""
    if not lines:
        raise ValueError("lrc: closing timestamp with no previous "
                         "line (line %d): %r" % (number, raw))
    last_word = lines[-1]["words"][-1]
    if last_word["end"] is not None:
        raise ValueError("lrc: last word is already closed; extra "
                         "closing timestamp (line %d): %r"
                         % (number, raw))
    if close_s <= last_word["start"]:
        raise ValueError("lrc: closing timestamp %.3f must be after "
                         "the last word at %.3f (line %d)"
                         % (close_s, last_word["start"], number))
    last_word["end"] = close_s
    lines[-1]["end"] = close_s


def _check_increasing(value, previous, what, number):
    if previous is not None and value <= previous:
        raise ValueError("lrc: %s at %.3f is not after %.3f "
                         "(line %d); times must increase"
                         % (what, value, previous, number))


def parse_lrc_text(text):
    """حلّل LRC عاديًا → سطور ``{text, start, end, words}``.

    نهاية كل سطر هي بداية التالي، ونهاية الأخير ``None``. كلمات
    السطر مقسومة على الفراغات بلا أزمنة (``start``/``end`` هما
    ``None``) لأن الصيغة العادية لا توقّت الكلمات. سطر بلا وسم،
    أو وسم وحيد بلا نص، أو أوقات غير متزايدة: ``ValueError``.
    سطر بأكثر من وسم في أوله يتكرر نصه عند كل وسم.
    """
    lines = []
    previous_start = None
    for number, line in _content_lines(text):
        stamps, rest = _split_leading_line_tags(line)
        if not stamps:
            raise ValueError("lrc: line %d has no timestamp: %r"
                             % (number, line))
        body = rest.strip()
        if not body:
            raise ValueError("lrc: timestamp line %d has no lyric "
                             "text: %r" % (number, line))
        for start in stamps:
            _check_increasing(start, previous_start,
                              "line start", number)
            previous_start = start
            lines.append({"text": body, "start": start, "end": None,
                          "words": [{"word": w, "start": None,
                                     "end": None}
                                    for w in body.split()]})
    for i in range(len(lines) - 1):
        lines[i]["end"] = lines[i + 1]["start"]
    return lines


def parse_enhanced_lrc_text(text):
    """حلّل LRC محسّنًا → سطور بأزمنة كل كلمة.

    كل كلمة ``{word, start, end}``؛ نهاية آخر كلمة في السطر هي
    بداية السطر التالي، ونهاية آخر كلمة في الملف ``None`` ما لم
    يغلقها سطر وسمٍ وحيد. سطر بلا وسوم كلمات، أو نص قبل أول
    وسم كلمة، أو وسم كلمة بلا نص، أو أوقات غير متزايدة، أو
    كلمة تبدأ قبل وسم سطرها، أو وسم سطر مكرر: ``ValueError``.
    """
    lines = []
    previous_word_start = None
    for number, line in _content_lines(text):
        stamps, rest = _split_leading_line_tags(line)
        if not stamps:
            raise ValueError("lrc: line %d has no timestamp: %r"
                             % (number, line))
        if not rest.strip():
            if len(stamps) != 1:
                raise ValueError("lrc: closing line %d must carry "
                                 "exactly one timestamp: %r"
                                 % (number, line))
            _close_last_word(lines, stamps[0], number, line)
            continue
        if len(stamps) > 1:
            raise ValueError("lrc: repeated line tags belong to plain "
                             "LRC, not enhanced LRC (line %d): %r"
                             % (number, line))
        start = stamps[0]
        _check_increasing(start, previous_word_start,
                          "line start", number)
        tags = _scan_word_tags(rest)
        if not tags:
            raise ValueError("lrc: line %d has no word timestamps "
                             "(use plain LRC for untimed lines): %r"
                             % (number, line))
        if rest[:tags[0][0]].strip():
            raise ValueError("lrc: text before the first word "
                             "timestamp (line %d): %r" % (number, line))
        words = []
        for i, (open_pos, close_pos, wstart) in enumerate(tags):
            if words:
                _check_increasing(wstart, words[-1]["start"],
                                  "word start", number)
            elif wstart < start:
                raise ValueError("lrc: first word at %.3f starts "
                                 "before its line at %.3f (line %d)"
                                 % (wstart, start, number))
            seg_end = (tags[i + 1][0] if i + 1 < len(tags)
                       else len(rest))
            word = rest[close_pos:seg_end].strip()
            if not word:
                raise ValueError("lrc: word timestamp with no word "
                                 "text (line %d): %r" % (number, line))
            words.append({"word": word, "start": wstart, "end": None})
            previous_word_start = wstart
        for i in range(len(words) - 1):
            words[i]["end"] = words[i + 1]["start"]
        lines.append({"text": " ".join(w["word"] for w in words),
                      "start": start, "end": None, "words": words})
    for i in range(len(lines) - 1):
        lines[i]["end"] = lines[i + 1]["start"]
        lines[i]["words"][-1]["end"] = lines[i + 1]["start"]
    return lines


def _looks_enhanced(text):
    """ملف محسّن إن حمل أي سطر محتوى وسم كلمة ``<mm:ss.xx>``."""
    return any(_scan_word_tags(line)
               for _, line in _content_lines(text))


def lrc_plan(lrc_text):
    """حلّل نص LRC (عادي أو محسّن — يُكتشَف تلقائيًا) إلى خطة.

    ``word_times`` قواميس ``{word, start, end}`` للكلمات الموقّتة
    فقط؛ الكلمة الأخيرة المفتوحة (بلا نهاية) تُسقَط منها ويُعَدّ
    عددها في ``dropped_open_words`` — لا تُخمَّن لها نهاية.
    في الصيغة العادية كل الكلمات بلا أزمنة (``untimed_words``).
    """
    enhanced = _looks_enhanced(lrc_text)
    lines = (parse_enhanced_lrc_text(lrc_text) if enhanced
             else parse_lrc_text(lrc_text))
    word_times = []
    dropped = 0
    untimed = 0
    for line in lines:
        for w in line["words"]:
            if w["start"] is None:
                untimed += 1
            elif w["end"] is None:
                dropped += 1
            else:
                word_times.append({"word": w["word"],
                                   "start": w["start"],
                                   "end": w["end"]})
    timed_ends = [w["end"] for w in word_times]
    line_ends = [ln["end"] for ln in lines if ln["end"] is not None]
    known = timed_ends + line_ends
    return {"kind": LRC_KIND,
            "mode": "enhanced" if enhanced else "plain",
            "lines": lines, "word_times": word_times,
            "dropped_open_words": dropped,
            "untimed_words": untimed,
            "line_count": len(lines),
            "word_count": sum(len(ln["words"]) for ln in lines),
            "timed_words": len(word_times),
            "duration_s": round(max(known), 3) if known else None}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != LRC_KIND
            or "lines" not in plan or "word_times" not in plan):
        raise ValueError("not an lrc_plan dict")


def lrc_check(plan):
    """افحص خطة LRC؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل.

    كل كلمة موقّتة أقصر من 0.10 ث خطأ، وكل مخالفة ترتيب أو
    تداخل أو مدة صفر خطأ، والكلمة الأخيرة المفتوحة تحذير،
    والصيغة العادية تحذير (كلماتها بلا توقيت كلمة-بكلمة).
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint, line=None):
        findings.append({"line": line, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    cursor = None
    for li, line in enumerate(plan["lines"]):
        if not line.get("text"):
            add("empty-line", "error",
                "line %d has no text" % li,
                "give the line lyric text or drop it", li)
        if line.get("start") is None:
            add("time-order", "error",
                "line %d has no start time" % li,
                "every LRC line needs a [mm:ss.xx] tag", li)
            continue
        if cursor is not None and line["start"] <= cursor:
            add("time-order", "error",
                "line %d starts at %.3f, not after %.3f"
                % (li, line["start"], cursor),
                "re-time the lines so times strictly increase", li)
        if (line.get("end") is not None
                and line["end"] <= line["start"]):
            add("zero-duration", "error",
                "line %d ends at %.3f, not after its start %.3f"
                % (li, line["end"], line["start"]),
                "the next line must start after this one", li)
        cursor = line["start"]  # نهاية السطر = بداية التالي
        # بالتعريف، فالترتيب يُقاس ببدايات السطور لا بنهاياتها
        for w in line.get("words", []):
            if w.get("start") is None:
                continue
            if w.get("end") is not None and w["end"] <= w["start"]:
                add("zero-duration", "error",
                    "word %r ends at %.3f, not after its start %.3f"
                    % (w["word"], w["end"], w["start"]),
                    "re-time the word so end > start", li)
    for w in plan["word_times"]:
        span = float(w["end"]) - float(w["start"])
        if span < MIN_WORD_S:
            add("word-too-short", "error",
                "word %r lasts %.3fs, under %.2fs — too fast to read"
                % (w["word"], span, MIN_WORD_S),
                "re-time the word or merge it with the next word")
    ordered = [(w["start"], w["end"]) for w in plan["word_times"]]
    for a, b in zip(ordered, ordered[1:]):
        if b[0] < a[1]:
            add("word-overlap", "error",
                "word at %.3f starts before the previous word ends "
                "at %.3f" % (b[0], a[1]),
                "word times must not overlap", None)
            break
    if plan.get("dropped_open_words"):
        add("open-final-word", "warning",
            "%d final word(s) have no end time and were dropped "
            "from the timed words" % plan["dropped_open_words"],
            "end the file with a lone [mm:ss.xx] line to close "
            "the last word")
    if plan.get("mode") == "plain":
        add("plain-lrc-no-word-times", "warning",
            "plain LRC: %d word(s) have line times only, no "
            "per-word timing" % plan.get("untimed_words", 0),
            "use enhanced LRC (<mm:ss.xx> per word) for "
            "word-by-word timing")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def lrc_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + سطور وكلمات، جاهز لـ JSON."""
    _require_plan(plan)
    check = lrc_check(plan)
    result = {"capability": "edit.lrc_import",
              "kind": LRC_KIND, "mode": plan["mode"],
              "line_count": plan["line_count"],
              "word_count": plan["word_count"],
              "timed_words": plan["timed_words"],
              "dropped_open_words": plan["dropped_open_words"],
              "untimed_words": plan["untimed_words"],
              "duration_s": plan["duration_s"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "lines": plan["lines"],
              "word_times": plan["word_times"]}
    result["text"] = lrc_text(plan)
    return result


def lrc_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = lrc_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["LRC (%s): %d سطر، %d كلمة (%d موقّتة)، %s"
             % (plan["mode"], plan["line_count"], plan["word_count"],
                plan["timed_words"], status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def lrc_to_kinetic_lines(plan):
    """حوّل خطة LRC إلى مدخل ``text.kinetic_words``.

    كل سطر يحمل كلماته الموقّتة ``{"w", "start", "end"}``؛ سطر
    بلا كلمات موقّتة (الصيغة العادية) لا يدخل — توقيت الكلمة
    لا يُخمَّن من زمن السطر.
    """
    _require_plan(plan)
    out = []
    for line in plan["lines"]:
        timed = [{"w": w["word"], "start": w["start"], "end": w["end"]}
                 for w in line["words"]
                 if w["start"] is not None and w["end"] is not None]
        if timed:
            out.append({"line": line["text"], "words": timed})
    return out


# ---------------------------------------------------------- ربط السجل

def _lrc_handler(payload):
    if not isinstance(payload, dict) or "lrc_text" not in payload:
        raise ValueError("lrc_import needs {'lrc_text': ...}")
    if not isinstance(payload["lrc_text"], str):
        raise ValueError("lrc_text must be a string")
    return lrc_report(lrc_plan(payload["lrc_text"]))


HANDLERS = {"edit.lrc_import": _lrc_handler}
INFO = {
    "edit.lrc_import": ("استورد كلمات موقّتة بالكلمة من LRC — سطور "
                        "وأوقات كلمات من الملف نفسه", "lrc_text"),
}
