"""بوابة إعادة محاذاة الترجمة لكل إشارة (film.subalign).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``subalign`` في القلم الحي: إشارات معتمدة مؤقّتة تقريبيًا
{start_s, end_s, text} تُعاد محاذاتها إشارةً إشارة إلى
كلمات مسموعة مؤقّتة {word, start_s, end_s} بترتيب النطق،
بدل إزاحة عامة واحدة تخفي الانجراف. المطابقة بمفتاح
عربي مطوي (``white_rose.arabic_fold`` المحلي: تشكيل
وتطويل وبدائل ألف وة/ه وى/ي وأرقام) مع خفض اللاتيني
وتحويل الترقيم لفراغ، وببرمجة ديناميكية تحفظ الترتيب:
تعظيم عدد المطابقات أولًا، ثم تفضيل الكلمة المسموعة
القريبة من نافذة إشارتها المعتمدة، ثم تخطّي المسموع
الزائد على إسقاط كلمات الإشارة. نص العرض يبقى حرفيًا
كما اعتُمد؛ الكلمة غير المسموعة تُستكمَل بين جارتيها
المطابقتين وتُعلَّم ``estimated`` ولا تُخترع مسموعة،
والمسموع الزائد يُسرَد، وحدود الإشارة المنقّحة من
كلماتها المطابقة، والتداخل يُقصّ عند المنتصف ويُقاس،
والإزاحة العامة (وسيط) وإزاحة كل إشارة والانجراف
تُعلَن لا تُخفى. المخرج إشارات منقّحة + VTT مؤقّت
بالكلمة يحفظ حدود الإشارات + هاش sha256 مثبّت على
المدخل القانوني (نصوص الإشارات ونوافذها الأصلية
والمسموع وأقصى إزاحة).

- :func:`subalign_compile` تجميع المحاذاة وحقائقها.
- :func:`subalign_png_bytes` خط زمني PNG: المعتمد رمادي
  والمنقّح أخضر وعلامات كلمات.
- البوابة ``subalign_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, cues, heard,
  max_shift_s, rendered, status, accepted} بست ضمانات:
  إعلان، إشارات، مطابقة، تنقيح، صدق، ومخرج معاد
  اشتقاقه. الإعفاءات ``accepted`` بكود دقيق + سبب
  مكتوب؛ التحذير وحده يسحب ``subalign_verified``
  وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: صدق توقيتات المسموع نفسه عمل المحاذي/ASR؛
البوابة تثبت أن المشحون هو المعاد اشتقاقه من المدخل
المعلن وأن حصة المطابقة والإزاحات داخل الحدود.
"""

import hashlib
import io
import json
import math
import statistics
import unicodedata
from functools import lru_cache

from .arabic_fold import arabic_fold

CAPABILITY = "film.subalign"

SUBALIGN_GUARANTEES = (
    ("declared", "film, aligner source and licence declared"),
    ("cues", "approved cues ordered, text untouched"),
    ("match", "cue words matched to heard words in order "
     "by folded key, match share enforced"),
    ("refine", "each cue re-timed independently from its "
     "matched words, shifts measured"),
    ("honesty", "unmatched words estimated and marked, "
     "extra heard words listed, overlaps trimmed openly"),
    ("output", "refined cues + word-timed VTT re-derived, "
     "sha pinned, done"),
)
SUBALIGN_STATUSES = ("completed", "failed")
SUBALIGN_MIN_CUES = 2
SUBALIGN_MAX_CUES = 200
SUBALIGN_MAX_WORDS = 2000
SUBALIGN_MIN_MATCH_SHARE = 0.80
SUBALIGN_MAX_SHIFT_DEFAULT = 2.5
SUBALIGN_SHIFT_WARN = 1.0

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if not math.isfinite(out):
        raise ValueError("%s must be finite" % what)
    return out


def _licence_ok(value):
    text = str(value or "").strip().lower()
    return bool(text) and any(
        text == ok or text.startswith(ok + " ")
        or text.startswith(ok + "(")
        for ok in _OK_LICENCES)


def _fold_key(word):
    """مفتاح مطابقة: طيّ عربي محلي، خفض لاتيني، ترقيم
    ورموز وفواصل إلى فراغ، وضغط الفراغات. للمطابقة فقط؛
    نص العرض لا يُمسّ."""
    folded = arabic_fold(word)["folded"].lower()
    chars = []
    for ch in folded:
        if ch.isalnum():
            chars.append(ch)
        elif unicodedata.category(ch)[0] in "PSZ":
            chars.append(" ")
        else:
            chars.append(ch)
    return " ".join("".join(chars).split())


def _stamp(seconds):
    ms = int(round(max(0.0, float(seconds)) * 1000))
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    secs, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d.%03d" % (hours, minutes, secs, ms)


def _read_cues(cues):
    if not isinstance(cues, (list, tuple)) or not cues:
        raise ValueError("cues must be a non-empty list")
    if len(cues) > SUBALIGN_MAX_CUES:
        raise ValueError("cues %d over the %d budget"
                         % (len(cues), SUBALIGN_MAX_CUES))
    out = []
    for i, cue in enumerate(cues):
        if not isinstance(cue, dict):
            raise ValueError("cue %d must be a dict" % i)
        start = _num(cue.get("start_s"), "cue %d start_s" % i)
        end = _num(cue.get("end_s"), "cue %d end_s" % i)
        text = cue.get("text")
        if not isinstance(text, str) or not text.split():
            raise ValueError("cue %d needs non-empty text" % i)
        if start < 0 or end <= start:
            raise ValueError(
                "cue %d window %.3f..%.3f is empty/backwards"
                % (i, start, end))
        if out and start < out[-1]["end_s"]:
            raise ValueError(
                "cue %d starts %.3f before cue %d ends %.3f; "
                "approved cues must not overlap"
                % (i, start, i - 1, out[-1]["end_s"]))
        out.append({"start_s": round(start, 3),
                    "end_s": round(end, 3), "text": text,
                    "words": text.split()})
    total = sum(len(c["words"]) for c in out)
    if total > SUBALIGN_MAX_WORDS:
        raise ValueError("cue words %d over the %d budget"
                         % (total, SUBALIGN_MAX_WORDS))
    return out


def _read_heard(heard):
    if not isinstance(heard, (list, tuple)) or not heard:
        raise ValueError("heard must be a non-empty list of "
                         "timed words")
    if len(heard) > SUBALIGN_MAX_WORDS:
        raise ValueError("heard words %d over the %d budget"
                         % (len(heard), SUBALIGN_MAX_WORDS))
    out = []
    for i, word in enumerate(heard):
        if not isinstance(word, dict):
            raise ValueError("heard %d must be a dict" % i)
        text = word.get("word")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("heard %d needs a word" % i)
        start = _num(word.get("start_s"),
                     "heard %d start_s" % i)
        end = _num(word.get("end_s"), "heard %d end_s" % i)
        if start < 0 or end <= start:
            raise ValueError(
                "heard %d window %.3f..%.3f is empty/backwards"
                % (i, start, end))
        if out and start < out[-1]["start_s"]:
            raise ValueError(
                "heard %d starts before heard %d; heard "
                "words must be in spoken order" % (i, i - 1))
        out.append({"word": text.strip(),
                    "start_s": round(start, 3),
                    "end_s": round(end, 3)})
    return out


def _match(flat, spoken):
    """مطابقة تسلسل بالبرمجة الديناميكية (استدعاء ذاتي
    مذكّر): كلمة إشارة i إلى مسموعة j فقط عند اتفاق
    المفتاح المطوي؛ النتيجة {cue_index: heard_index}."""
    n, m = len(flat), len(spoken)
    cue_keys = [_fold_key(w["word"]) for w in flat]
    heard_keys = [_fold_key(w["word"]) for w in spoken]

    def nearness(i, j):
        centre = 0.5 * (flat[i]["cue_start"]
                        + flat[i]["cue_end"])
        mid = 0.5 * (spoken[j]["start_s"]
                     + spoken[j]["end_s"])
        return max(0.0, 1.0 - abs(mid - centre) / 10.0)

    @lru_cache(maxsize=None)
    def best(i, j):
        if i == n:
            return -0.05 * (m - j)
        if j == m:
            return -1.0 * (n - i)
        options = [best(i, j + 1) - 0.05,
                   best(i + 1, j) - 1.0]
        if cue_keys[i] and cue_keys[i] == heard_keys[j]:
            options.append(best(i + 1, j + 1) + 2.0
                           + nearness(i, j))
        return max(options)

    pairs, i, j = {}, 0, 0
    while i < n and j < m:
        if cue_keys[i] and cue_keys[i] == heard_keys[j] \
                and abs(best(i, j) - (best(i + 1, j + 1)
                                      + 2.0
                                      + nearness(i, j))) < 1e-9:
            pairs[i] = j
            i += 1
            j += 1
        elif abs(best(i, j) - (best(i, j + 1) - 0.05)) < 1e-9:
            j += 1
        else:
            i += 1
    return pairs


def subalign_compile(cues, heard,
                     max_shift_s=SUBALIGN_MAX_SHIFT_DEFAULT,
                     source=None):
    """أعد محاذاة إشارات معتمدة إلى كلمات مسموعة مؤقّتة،
    إشارةً إشارة. ``cues`` [{start_s, end_s, text}] و
    ``heard`` [{word, start_s, end_s}] بترتيب النطق.
    النص لا يتغير أبدًا؛ المطابقة تأخذ زمن المسموع، وغير
    المسموعة تُستكمَل بين جارتيها (أو تُنشر على نافذة
    الإشارة إن لم تطابق شيئًا) وتُعلَّم ``estimated``؛
    والمسموع الزائد يُسرَد. يرجع الإشارات المنقّحة
    بأزمنة كلماتها وإزاحة كل إشارة والإزاحة العامة
    (الوسيط) والانجراف وحصة المطابقة وقصّات التداخل
    وVTT مؤقّتًا بالكلمة وهاش sha256. الميزانيات ترفض
    أكثر من 200 إشارة / 2000 كلمة ولا تقصّ صامتًا."""
    max_shift = _num(max_shift_s, "max_shift_s")
    if max_shift <= 0:
        raise ValueError("max_shift_s must be positive")
    approved = _read_cues(cues)
    spoken = _read_heard(heard)
    flat = [{"word": word, "cue": ci,
             "cue_start": cue["start_s"],
             "cue_end": cue["end_s"]}
            for ci, cue in enumerate(approved)
            for word in cue["words"]]
    pairs = _match(flat, spoken)
    matched_heard = set(pairs.values())
    refined, estimated_total = [], 0
    cursor = 0
    for ci, cue in enumerate(approved):
        idx = list(range(cursor, cursor + len(cue["words"])))
        cursor += len(idx)
        times = {}
        for k in idx:
            if k in pairs:
                h = spoken[pairs[k]]
                times[k] = (h["start_s"], h["end_s"], False)
        known = sorted(times)
        for pos, k in enumerate(idx):
            if k in times:
                continue
            before = [q for q in known if q < k]
            after = [q for q in known if q > k]
            if before and after:
                lo_k, hi_k = before[-1], after[0]
                lo, hi = times[lo_k][1], times[hi_k][0]
                step = max(0.0, hi - lo) / (hi_k - lo_k)
                start = lo + step * (k - lo_k - 1)
                end = start + max(0.04, step)
            elif before:
                start = times[before[-1]][1] \
                    + 0.04 * (k - before[-1])
                end = start + 0.20
            elif after:
                end = times[after[0]][0] \
                    - 0.04 * (after[0] - k - 1)
                start = end - 0.20
            else:
                width = (cue["end_s"] - cue["start_s"]) \
                    / len(idx)
                start = cue["start_s"] + width * pos
                end = start + width
            if end <= start:
                end = start + 0.04
            times[k] = (round(max(0.0, start), 3),
                        round(max(0.04, end), 3), True)
            estimated_total += 1
        words = [{"word": flat[k]["word"],
                  "start_s": times[k][0],
                  "end_s": times[k][1],
                  "estimated": times[k][2],
                  "matched": k in pairs} for k in idx]
        start = words[0]["start_s"]
        end = max(w["end_s"] for w in words)
        if end <= start:
            end = round(start + 0.08, 3)
        refined.append({
            "index": ci, "text": cue["text"],
            "orig_start_s": cue["start_s"],
            "orig_end_s": cue["end_s"],
            "start_s": start, "end_s": end,
            "shift_s": round(start - cue["start_s"], 3),
            "matched_words": sum(1 for k in idx if k in pairs),
            "word_count": len(idx), "words": words})
    trims = []
    for ci in range(1, len(refined)):
        prev, cur = refined[ci - 1], refined[ci]
        if cur["start_s"] < prev["end_s"]:
            mid = round(0.5 * (cur["start_s"]
                               + prev["end_s"]), 3)
            trims.append({"cue": ci,
                          "overlap_s": round(
                              prev["end_s"] - cur["start_s"], 3),
                          "trimmed_at_s": mid})
            prev["end_s"] = mid
            cur["start_s"] = mid
            cur["shift_s"] = round(
                cur["start_s"] - cur["orig_start_s"], 3)
    shifts = [c["shift_s"] for c in refined]
    total_words, matched = len(flat), len(pairs)
    lines = ["WEBVTT", ""]
    for cue in refined:
        lines.append("%s --> %s" % (_stamp(cue["start_s"]),
                                    _stamp(cue["end_s"])))
        parts = []
        for j, w in enumerate(cue["words"]):
            if j:
                parts.append("<%s>" % _stamp(w["start_s"]))
            parts.append(w["word"])
        lines.append(" ".join(parts))
        lines.append("")
    canonical = json.dumps(
        {"cues": [{k: c[k] for k in
                   ("text", "orig_start_s", "orig_end_s")}
                  for c in refined],
         "heard": spoken, "max_shift_s": max_shift},
        sort_keys=True, ensure_ascii=False)
    return {
        "status": "completed", "source": source,
        "cue_count": len(refined), "word_count": total_words,
        "heard_count": len(spoken), "matched_words": matched,
        "match_share": round(matched / total_words, 4)
        if total_words else 0.0,
        "estimated_words": estimated_total,
        "unmatched_words": [flat[k]["word"]
                            for k in range(total_words)
                            if k not in pairs],
        "extra_heard": [spoken[j]["word"]
                        for j in range(len(spoken))
                        if j not in matched_heard],
        "unmatched_cues": [c["index"] for c in refined
                           if c["matched_words"] == 0],
        "global_offset_s": round(statistics.median(shifts), 3),
        "max_abs_shift_s": round(
            max((abs(x) for x in shifts), default=0.0), 3),
        "drift_s": round(shifts[-1] - shifts[0], 3)
        if shifts else 0.0,
        "max_shift_s": max_shift, "overlap_trims": trims,
        "cues": refined, "vtt": "\n".join(lines),
        "sha256": hashlib.sha256(
            canonical.encode("utf-8")).hexdigest(),
    }


def subalign_png_bytes(cues, heard,
                       max_shift_s=SUBALIGN_MAX_SHIFT_DEFAULT,
                       source=None):
    """بايتات PNG لخط زمني: أشرطة الإشارات المعتمدة
    (رمادي) مقابل المنقّحة (أخضر) وعلامات بدء الكلمات
    (مطابقة خضراء داكنة، مقدّرة برتقالية)، فتُرى حركة
    كل إشارة لا تُدّعى فقط. حتمية لنفس المدخل."""
    from PIL import Image, ImageDraw
    compiled = subalign_compile(cues, heard,
                                max_shift_s=max_shift_s,
                                source=source)
    rows = compiled["cues"]
    end = max([c["orig_end_s"] for c in rows]
              + [c["end_s"] for c in rows] + [1.0])
    width, row_h = 900, 34
    img = Image.new("RGB", (width, 56 + row_h * len(rows)),
                    (245, 243, 238))
    draw = ImageDraw.Draw(img)
    draw.text((16, 12),
              "subalign: %d cues, matched %d/%d (%.0f%%), "
              "offset %+.2fs, max shift %.2fs, drift %+.2fs"
              % (compiled["cue_count"],
                 compiled["matched_words"],
                 compiled["word_count"],
                 100 * compiled["match_share"],
                 compiled["global_offset_s"],
                 compiled["max_abs_shift_s"],
                 compiled["drift_s"]), fill=(40, 40, 40))
    x0, x1 = 90, width - 30

    def px(t):
        return x0 + (x1 - x0) * t / end

    for i, cue in enumerate(rows):
        y = 48 + i * row_h
        draw.text((16, y + 4), "cue %d" % (i + 1),
                  fill=(40, 40, 40))
        draw.rectangle([px(cue["orig_start_s"]), y,
                        px(cue["orig_end_s"]), y + 10],
                       fill=(170, 170, 170))
        draw.rectangle([px(cue["start_s"]), y + 14,
                        px(cue["end_s"]), y + 24],
                       fill=(46, 160, 67))
        for w in cue["words"]:
            colour = (20, 90, 40) if w["matched"] \
                else (200, 120, 30)
            draw.line([px(w["start_s"]), y + 14,
                       px(w["start_s"]), y + 24], fill=colour)
        draw.text((x1 - 70, y + 4), "%+.2fs" % cue["shift_s"],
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
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    complete = True
    facts = {k: rendered.get(k) for k in (
        "cue_count", "word_count", "matched_words",
        "match_share", "estimated_words", "global_offset_s",
        "max_abs_shift_s", "drift_s", "sha256")}
    if not str(film.get("name", "") or "").strip():
        add("subalign-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("subalign-source-undeclared", "error",
            "aligner source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("subalign-licence-unknown", "error",
            "aligner licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the aligner",
            "declared")
        complete = False
    cues_in = d.get("cues") if isinstance(d, dict) else None
    if isinstance(cues_in, (list, tuple)) \
            and len(cues_in) < SUBALIGN_MIN_CUES:
        add("subalign-too-few-cues", "error",
            "only %d cue(s); per-cue re-alignment needs "
            "at least %d" % (len(cues_in), SUBALIGN_MIN_CUES),
            "align a real cue list", "cues")
        complete = False
    try:
        proof = subalign_compile(
            cues_in, d.get("heard"),
            max_shift_s=d.get(
                "max_shift_s", SUBALIGN_MAX_SHIFT_DEFAULT),
            source=source)
    except (ValueError, TypeError, ImportError) as exc:
        proof = None
        add("subalign-invalid-input", "error", str(exc),
            "fix the cues/heard words inside the "
            "sub-align contract", "cues")
        complete = False
    if proof is not None:
        if rendered.get("sha256") != proof["sha256"]:
            add("subalign-rendered-mismatch", "error",
                "shipped alignment is not the re-derived "
                "per-cue re-alignment",
                "ship subalign_compile(...) verbatim",
                "output")
            complete = False
        elif any(rendered.get(key) != proof[key]
                 for key in ("cue_count", "word_count",
                             "matched_words", "match_share",
                             "estimated_words",
                             "global_offset_s",
                             "max_abs_shift_s", "drift_s",
                             "cues", "vtt")):
            add("subalign-measured-mismatch", "error",
                "shipped alignment facts differ from the "
                "re-derived measurements",
                "ship the measured facts verbatim",
                "output")
            complete = False
        if proof["match_share"] < SUBALIGN_MIN_MATCH_SHARE:
            add("subalign-match-share-low", "error",
                "only %.0f%% of cue words matched heard "
                "words (min %.0f%%); unmatched: %s"
                % (100 * proof["match_share"],
                   100 * SUBALIGN_MIN_MATCH_SHARE,
                   proof["unmatched_words"][:8]),
                "the heard transcript does not carry this "
                "text; re-transcribe or fix the cues",
                "match")
            complete = False
        if proof["unmatched_cues"]:
            add("subalign-cue-unmatched", "error",
                "cue(s) %s matched no heard word at all"
                % proof["unmatched_cues"],
                "a cue with no heard word is a wrong "
                "transcript, not a timing fix", "match")
            complete = False
        if proof["max_abs_shift_s"] > proof["max_shift_s"]:
            add("subalign-shift-too-far", "error",
                "a cue moved %.2fs, over the declared "
                "max %.2fs"
                % (proof["max_abs_shift_s"],
                   proof["max_shift_s"]),
                "declare a larger max honestly or check "
                "the audio is the same take", "refine")
            complete = False
        elif proof["max_abs_shift_s"] > SUBALIGN_SHIFT_WARN:
            add("subalign-shift-large", "warning",
                "a cue moved %.2fs; per-cue refinement "
                "this large usually means a different cut"
                % proof["max_abs_shift_s"],
                "confirm the audio matches the cues",
                "refine")
        if proof["estimated_words"]:
            add("subalign-estimated-words", "warning",
                "%d cue word(s) were not heard and are "
                "interpolated (marked estimated): %s"
                % (proof["estimated_words"],
                   proof["unmatched_words"][:8]),
                "listen to those words before shipping",
                "honesty")
        if proof["extra_heard"]:
            add("subalign-extra-heard", "warning",
                "%d heard word(s) are in no cue: %s"
                % (len(proof["extra_heard"]),
                   proof["extra_heard"][:8]),
                "speech the captions never show; add a "
                "cue or confirm it is filler", "honesty")
        if proof["overlap_trims"]:
            add("subalign-overlap-trimmed", "warning",
                "%d refined cue overlap(s) trimmed at "
                "the midpoint: %s"
                % (len(proof["overlap_trims"]),
                   proof["overlap_trims"][:4]),
                "check the join reads cleanly", "honesty")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in SUBALIGN_STATUSES:
            add("subalign-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("subalign-output-failed", "error",
                "the per-cue re-alignment job failed",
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
                "code": "subalign-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "subalign-accept-unknown-code",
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
        raise ValueError("subalign bundle must be a dict")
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
            "cues": d.get("cues"), "heard": d.get("heard"),
            "max_shift_s": d.get(
                "max_shift_s", SUBALIGN_MAX_SHIFT_DEFAULT),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def subalign_plan(d):
    """خطّط بوابة إعادة المحاذاة لكل إشارة. ``d`` هي
    {"film": {"name"}, "source": {"engine", "licence"},
    "cues": [{start_s, end_s, text}], "heard": [{word,
    start_s, end_s}], "max_shift_s", "rendered":
    <مخرج subalign_compile>, "status", "accepted":
    [...]}. الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا
    (حصة المطابقة وإزاحات كل إشارة وصدق المقدّر والهاش
    معاد اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "subalign", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "subalign_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "subalign_verified": verified, "facts": facts})
    return normalised


def subalign_check(plan):
    """تحقق من قاموس :func:`subalign_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "subalign":
        raise ValueError("not a subalign_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "subalign_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "subalign_verified": verified, "facts": facts,
            "coverage": subalign_coverage()}


def subalign_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = subalign_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = subalign_text(plan)
    return result


def subalign_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = subalign_check(plan)
    lines = ["subalign: %d error(s), %d warning(s), "
             "subalign_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["subalign_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def subalign_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    subalign_compile تطابق حقًا بمفتاح مطوي وتعيد توقيت
    كل إشارة وتعلّم المقدّر وتسرّد المسموع الزائد
    وتصدر VTT مؤقّتًا بالكلمة؛ صدق توقيتات المسموع نفسه
    يبقى عمل المحاذي/ASR."""
    pipeline = [
        ("declared", "covered",
         "film and aligner declared"),
        ("cues", "covered",
         "approved text byte-identical"),
        ("match", "covered",
         "folded-key DP match in order, share enforced"),
        ("refine", "covered",
         "per-cue shift/offset/drift measured"),
        ("honesty", "covered",
         "estimated marked, extra heard listed, "
         "trims measured"),
        ("output", "covered", "VTT re-derived, sha pinned"),
    ]
    return {"total": len(SUBALIGN_GUARANTEES),
            "enforced": len(SUBALIGN_GUARANTEES),
            "guarantees": [g[0]
                           for g in SUBALIGN_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {cues, heard, max_shift_s?, film,
    source} فيُجمَّع المخرج هنا (mode: "measure")؛ بمخرج
    جاهز تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("subalign needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("cues") or not bundle.get("heard"):
            raise ValueError(
                "subalign needs rendered, or cues and heard")
        bundle["rendered"] = subalign_compile(
            bundle["cues"], bundle["heard"],
            max_shift_s=bundle.get(
                "max_shift_s", SUBALIGN_MAX_SHIFT_DEFAULT),
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = subalign_report(subalign_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة إعادة محاذاة الترجمة لكل إشارة: إشارات "
        "معتمدة تُعاد محاذاتها إشارةً إشارة إلى كلمات "
        "مسموعة مؤقّتة بمطابقة مفتاح عربي مطوي وبرمجة "
        "ديناميكية تحفظ الترتيب وتفضّل القرب من نافذة "
        "الإشارة، والنص المعتمد حرفي لا يُمسّ، وغير "
        "المسموع مستكمَل معلَّم estimated والمسموع الزائد "
        "مسرد والتداخل مقصوص عند المنتصف مقاسًا، مع "
        "إزاحة عامة وانجراف وVTT مؤقّت بالكلمة وهاش "
        "مثبّت — بدل إزاحة عامة واحدة تخفي الانجراف",
        "film{name}, source{engine,licence}, "
        "cues[{start_s,end_s,text}], "
        "heard[{word,start_s,end_s}], max_shift_s?, "
        "rendered? | cues+heard, accepted?"),
}
