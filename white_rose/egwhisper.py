"""بوابة Whisper المصري بتوقيت كلمات (film.egwhisper).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``egwhisper`` في القلم الحي: كلمات مؤقّتة من
خلفية تعرّف كلام مصرية تُفحص محليًا — علم توجيه
``predict_timestamps`` لازم يكون شغّال وإلا التوقيتات
تتمسح، وخلطة التدريب المشرف على التوقيت معلنة
(23.4% افتراضيًا والصفر مرفوض)، وبداية/نهاية كل
كلمة مقيسة على شبكة 20ms الأصلية أبدًا لا تُقرَّب،
وكلمة سقطت محاذاتها (None, None) تحتفظ بنصها
بتقدير جيران معلَّم وتنضم لنص الإشارة المجاورة أبدًا
لا لتوقيتها، وإشارات مجمّعة من الكلمات بفجوة/مدة/
أحرف ومقاطع الخلفية الخشنة مهملة، وإملاء إملائي
مقيس (علامات تشكيل، رموز أرقام، حصة لاتينية)، وحد
متكلم واحد، وتحذير سجل غير رسمي، ورفض أغراض
قرآن/حديث/محاذاة قسرية، وVTT مؤقّت يعاد تحليله
والكلمات الساقطة في NOTE. فكرة
whisper-large-v3-ar-eg-timestamps مدروسة منها
(Apache-2.0 حسب الإدراج كما دوّنها القلم) — نموذج
فقط، لا أوزان ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.cohere`` يحكم على توقيتات أصلية
حرفي/منظَّف، و``film.jais`` مقاطع/لهجة،
و``film.subalign`` يعيد توقيت إشارات معتمدة؛ هذه
وحدها تحتفظ بكلمة سقطت محاذاتها وتجمّع الإشارات
من الكلمات وحدها بعلم توجيه وخلطة معلنة.

- :func:`egwhisper_compile` تجميع الكلمات وحقائقه
  وهاشه.
- :func:`egwhisper_png_bytes` ورقة تفريغ PNG.
- البوابة ``egwhisper_plan/check/report/text/
  coverage`` تحكم على الحزمة {film, licence, wer,
  words, predict_timestamps, timestamp_mix_pct,
  group_gap_s, max_cue_s, max_cue_chars, speakers,
  register, purpose, rendered, status, accepted}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: التوقيتات عون ملاحة فقط، أبدًا ليست
محاذاة قسرية ولا مرجعًا لنص قرآن/حديث؛ وأن
النموذج سمع الكلمات صوابًا يبقى محصورًا بـWER
المعلن وحكم الأذن.
"""

import hashlib
import io
import json
import math

from .word_caption import word_caption_parse_vtt

CAPABILITY = "film.egwhisper"

EGWHISPER_GUARANTEES = (
    ("declared", "film, licence, WER declared; weights "
     "never embedded by the gate"),
    ("routing", "predict_timestamps routing flag on and "
     "timestamp-supervised mix declared; flag off erases "
     "timestamps and blocks"),
    ("words", "word start/end on the native 20ms grid "
     "measured, never snapped; budgets refuse"),
    ("dropped", "dropped-alignment (None, None) words keep "
     "their text, are listed, and get a marked estimate"),
    ("grouping", "cues grouped from words by gap/duration/"
     "chars; coarse backend segments ignored"),
    ("output", "Imla'i orthography measured, cue VTT "
     "re-parsed, sha pinned; navigation aid only, never "
     "forced alignment or Quran/hadith authority"),
)
EGWHISPER_STATUSES = ("completed", "failed")
EGWHISPER_GRID_S = 0.02
EGWHISPER_MAX_WORDS = 5000
EGWHISPER_MIN_WORDS = 3
EGWHISPER_DEFAULT_MIX_PCT = 23.4
EGWHISPER_MIX_WARN_PCT = 10.0
EGWHISPER_WER_MAX = 30.0
EGWHISPER_WER_WARN = 20.0
EGWHISPER_DROPPED_MAX = 0.25
EGWHISPER_DROPPED_WARN = 0.10
EGWHISPER_OFFGRID_MAX = 0.25
EGWHISPER_OFFGRID_WARN = 0.05
EGWHISPER_REGISTERS = ("formal", "egyptian-formal",
                       "colloquial", "egyptian-colloquial",
                       "dialect")
EGWHISPER_PURPOSES = ("navigation", "captions")
_TASHKEEL = frozenset(
    chr(c) for c in range(0x064B, 0x0660)) | {
        "ٰ", "ٓ", "ٔ", "ٕ"}


def _stamp(seconds):
    total_ms = int(round(max(0.0, float(seconds)) * 1000))
    hours, rem = divmod(total_ms, 3600000)
    minutes, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return "%02d:%02d:%02d.%03d" % (hours, minutes, secs, ms)


def _number(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool) \
        and math.isfinite(value)


def egwhisper_compile(words, predict_timestamps=True,
                      timestamp_mix_pct=23.4,
                      group_gap_s=0.80, max_cue_s=7.0,
                      max_cue_chars=42, speakers=1,
                      register="formal", purpose="navigation"):
    """Compile Egyptian Whisper word timestamps, checked.

    *words* is [{word|text, start, end}] (start_s/end_s
    also accepted); a dropped-alignment word carries
    start and end both None and keeps its text -- exactly
    one None raises. Timed words must be finite, ordered
    and non-overlapping; deviation from the native 20ms
    grid is measured, never snapped. Cues are grouped
    from the words (gap, duration, chars); coarse backend
    segments are ignored. Dropped words join the
    neighbouring cue's text but never its timing, and are
    excluded from the timed VTT (listed in a NOTE and in
    ``dropped``). Raises ValueError when the routing flag
    is off, the mix is empty, speakers > 1,
    register/purpose unknown, or the purpose claims
    forced alignment / Quran / hadith authority.
    """
    if predict_timestamps is not True:
        raise ValueError(
            "predict_timestamps routing flag must be True; "
            "off erases word timestamps")
    if not _number(timestamp_mix_pct) \
            or not 0.0 < float(timestamp_mix_pct) <= 100.0:
        raise ValueError("timestamp_mix_pct must be in "
                         "(0, 100]; a zero mix erases "
                         "timestamp prediction")
    mix = float(timestamp_mix_pct)
    for name, value, lo, hi in (
            ("group_gap_s", group_gap_s, 0.0, 5.0),
            ("max_cue_s", max_cue_s, 0.5, 30.0)):
        if not _number(value) \
                or not lo <= float(value) <= hi:
            raise ValueError("%s must be %s..%s"
                             % (name, lo, hi))
    group_gap_s = float(group_gap_s)
    max_cue_s = float(max_cue_s)
    if isinstance(max_cue_chars, bool) \
            or not isinstance(max_cue_chars, int) \
            or not 8 <= max_cue_chars <= 200:
        raise ValueError("max_cue_chars must be 8..200")
    if isinstance(speakers, bool) \
            or not isinstance(speakers, int) or speakers < 1:
        raise ValueError("speakers must be a positive int")
    if speakers > 1:
        raise ValueError("one-speaker limit: %d speakers "
                         "declared" % speakers)
    register = str(register or "").strip().lower()
    if register not in EGWHISPER_REGISTERS:
        raise ValueError("unknown register %r" % (register,))
    purpose = str(purpose or "").strip().lower()
    if purpose in ("quran", "hadith", "forced-alignment",
                   "forced_alignment"):
        raise ValueError(
            "purpose %r refused: timestamps are a navigation "
            "aid, not forced alignment and not an authority "
            "for Quran/hadith text" % (purpose,))
    if purpose not in EGWHISPER_PURPOSES:
        raise ValueError("unknown purpose %r" % (purpose,))
    if not isinstance(words, (list, tuple)) \
            or len(words) < EGWHISPER_MIN_WORDS:
        raise ValueError("need at least %d words"
                         % EGWHISPER_MIN_WORDS)
    if len(words) > EGWHISPER_MAX_WORDS:
        raise ValueError("words over budget: %d" % len(words))

    records, prev_end = [], None
    off_grid, max_dev = 0, 0.0
    for i, raw in enumerate(words):
        if not isinstance(raw, dict):
            raise ValueError("word %d must be a dict" % i)
        text = raw.get("word", raw.get("text"))
        if not isinstance(text, str) or not text.strip():
            raise ValueError("word %d needs text" % i)
        text = text.strip()
        start = raw.get("start", raw.get("start_s"))
        end = raw.get("end", raw.get("end_s"))
        if (start is None) != (end is None):
            raise ValueError(
                "word %d has exactly one of start/end None; "
                "dropped alignment is (None, None)" % i)
        if start is None:
            records.append({"index": i, "word": text,
                            "start_s": None, "end_s": None,
                            "dropped": True})
            continue
        for name, value in (("start", start), ("end", end)):
            if not _number(value) or float(value) < 0.0:
                raise ValueError("word %d %s invalid"
                                 % (i, name))
        start, end = float(start), float(end)
        if end <= start:
            raise ValueError("word %d end <= start" % i)
        if prev_end is not None and start < prev_end - 1e-9:
            raise ValueError("word %d overlaps or is out of "
                             "order" % i)
        prev_end = end
        dev = max(
            abs(value - round(value / EGWHISPER_GRID_S)
                * EGWHISPER_GRID_S)
            for value in (start, end))
        max_dev = max(max_dev, dev)
        if dev > 0.001:
            off_grid += 1
        records.append({"index": i, "word": text,
                        "start_s": round(start, 6),
                        "end_s": round(end, 6),
                        "dropped": False,
                        "grid_deviation_s": round(dev, 6)})

    timed = [r for r in records if not r["dropped"]]
    dropped = [r for r in records if r["dropped"]]
    if not timed:
        raise ValueError("no timed words: every alignment "
                         "dropped")

    # Marked estimates for dropped words, from neighbours.
    dropped_list = []
    for pos, rec in enumerate(records):
        if not rec["dropped"]:
            continue
        before = next((r for r in reversed(records[:pos])
                       if not r["dropped"]), None)
        after = next((r for r in records[pos + 1:]
                      if not r["dropped"]), None)
        run = 1
        j = pos + 1
        while j < len(records) and records[j]["dropped"]:
            run += 1
            j += 1
        offset = 0
        j = pos - 1
        while j >= 0 and records[j]["dropped"]:
            offset += 1
            j -= 1
        if before is not None and after is not None:
            lo, hi = before["end_s"], after["start_s"]
            step = max(0.0, hi - lo) / (run + offset)
            est_start = lo + step * offset
            est_end = est_start + max(step, 0.02)
        elif before is not None:
            est_start = before["end_s"] + 0.20 * offset
            est_end = est_start + 0.20
        else:
            est_end = after["start_s"] - 0.20 * (run - 1)
            est_start = est_end - 0.20
        dropped_list.append({
            "index": rec["index"], "word": rec["word"],
            "estimated_start_s": round(max(0.0, est_start), 6),
            "estimated_end_s": round(max(0.0, est_end), 6),
            "estimated": True})

    # Group cues from words; backend segments ignored.
    cues, current, pending = [], [], []

    def cue_timed(group):
        return [r for r in group if not r["dropped"]]

    def flush():
        if current and cue_timed(current):
            cues.append(list(current))
        del current[:]

    for rec in records:
        if rec["dropped"]:
            if current:
                current.append(rec)
            else:
                pending.append(rec)
            continue
        if pending:
            current.extend(pending)
            del pending[:]
        group_timed = cue_timed(current)
        if group_timed:
            gap = rec["start_s"] - group_timed[-1]["end_s"]
            duration = rec["end_s"] - group_timed[0]["start_s"]
            chars = len(" ".join(r["word"]
                                 for r in current)) \
                + 1 + len(rec["word"])
            if gap > group_gap_s or duration > max_cue_s \
                    or chars > max_cue_chars:
                # Trailing dropped words stay with the cue
                # they were heard in; only the timed word
                # opens the next cue.
                flush()
        current.append(rec)
    flush()

    cue_rows = []
    for ci, group in enumerate(cues):
        group_timed = cue_timed(group)
        start = group_timed[0]["start_s"]
        end = group_timed[-1]["end_s"]
        text = " ".join(r["word"] for r in group)
        cue_rows.append({
            "index": ci, "start_s": start, "end_s": end,
            "duration_s": round(end - start, 6),
            "text": text,
            "timed_text": " ".join(r["word"]
                                   for r in group_timed),
            "word_indices": [r["index"] for r in group],
            "timed_count": len(group_timed),
            "dropped_count": len(group) - len(group_timed),
            "chars": len(text),
            "cps": round(len(text) / max(0.001, end - start),
                         4)})

    # Timed VTT: dropped words excluded, listed in a NOTE.
    vtt_lines = ["WEBVTT", ""]
    if dropped_list:
        vtt_lines.append(
            "NOTE dropped-alignment words kept in transcript, "
            "excluded from timed cues: "
            + ", ".join("%d:%s" % (d["index"], d["word"])
                        for d in dropped_list))
        vtt_lines.append("")
    for cue in cue_rows:
        vtt_lines.append("%s --> %s" % (
            _stamp(cue["start_s"]), _stamp(cue["end_s"])))
        vtt_lines.append(cue["timed_text"])
        vtt_lines.append("")
    vtt = "\n".join(vtt_lines)
    parsed = word_caption_parse_vtt(vtt)

    tashkeel_marks = sum(
        1 for r in records for ch in r["word"]
        if ch in _TASHKEEL)
    tashkeel_words = [r["word"] for r in records
                      if any(ch in _TASHKEEL
                             for ch in r["word"])]
    digit_tokens = [r["word"] for r in records
                    if any(ch.isdigit() for ch in r["word"])]
    letters = [ch for r in records for ch in r["word"]
               if ch.isalpha()]
    latin = sum(1 for ch in letters
                if ch.isascii() and ch.isalpha())

    result = {
        "model": "whisper-large-v3-ar-eg-timestamps",
        "predict_timestamps": True,
        "timestamp_mix_pct": mix,
        "grid_s": EGWHISPER_GRID_S,
        "group_gap_s": group_gap_s,
        "max_cue_s": max_cue_s,
        "max_cue_chars": max_cue_chars,
        "speakers": speakers,
        "register": register,
        "purpose": purpose,
        "words": records,
        "text": " ".join(r["word"] for r in records),
        "word_count": len(records),
        "timed_count": len(timed),
        "dropped_count": len(dropped),
        "dropped_share": round(len(dropped) / len(records), 4),
        "dropped": dropped_list,
        "off_grid_count": off_grid,
        "off_grid_share": round(off_grid / len(timed), 4),
        "max_grid_deviation_s": round(max_dev, 6),
        "cues": cue_rows,
        "cue_count": len(cue_rows),
        "segments_ignored": True,
        "duration_s": round(timed[-1]["end_s"]
                            - timed[0]["start_s"], 6),
        "tashkeel_marks": tashkeel_marks,
        "tashkeel_words": tashkeel_words,
        "tashkeel_share": round(
            len(tashkeel_words) / len(records), 4),
        "digit_tokens": digit_tokens,
        "latin_share": round(latin / len(letters), 4)
        if letters else 0.0,
        "vtt": vtt,
        "vtt_cue_count": len(parsed["cues"]),
        "vtt_parse_errors": parsed["parse_errors"],
        "weights_embedded": False,
        "is_forced_alignment": False,
        "navigation_aid_only": True,
    }
    result["sha256"] = hashlib.sha256(json.dumps(
        result, ensure_ascii=False, sort_keys=True,
    ).encode("utf-8")).hexdigest()
    return result


def egwhisper_png_bytes(words, **kwargs):
    """Transcript sheet: cues on the timeline, dropped
    words as hollow markers at their marked estimate."""
    from PIL import Image, ImageDraw

    req = egwhisper_compile(words, **kwargs)
    width, height = 960, 420
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((40, 12),
              "eg-whisper: %d word(s), %d timed, %d dropped, "
              "%d cue(s)" % (req["word_count"],
                             req["timed_count"],
                             req["dropped_count"],
                             req["cue_count"]),
              fill=(235, 235, 240))
    draw.text((40, 36),
              "predict_timestamps on, mix %.1f%%, 20ms grid, "
              "off-grid %.0f%%" % (req["timestamp_mix_pct"],
                                   100 * req["off_grid_share"]),
              fill=(180, 180, 195))
    span = max(req["cues"][-1]["end_s"], 0.001)
    y = 80
    for cue in req["cues"][:8]:
        x0 = 40 + int(760 * cue["start_s"] / span)
        x1 = 40 + int(760 * cue["end_s"] / span)
        draw.rectangle([x0, y, max(x1, x0 + 8), y + 18],
                       fill=(90, 200, 140))
        draw.text((820, y), "%.2f-%.2fs"
                  % (cue["start_s"], cue["end_s"]),
                  fill=(180, 180, 195))
        y += 28
    for drop in req["dropped"][:8]:
        x = 40 + int(760 * drop["estimated_start_s"] / span)
        draw.rectangle([x, y, x + 10, y + 14],
                       outline=(230, 170, 90), width=2)
        draw.text((x + 16, y),
                  "dropped #%d est %.2fs"
                  % (drop["index"],
                     drop["estimated_start_s"]),
                  fill=(230, 170, 90))
        y += 24
    draw.text((40, height - 44),
              "navigation aid only sha256 %s"
              % req["sha256"][:16],
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("egwhisper-film-undeclared", "error",
            "film name not declared",
            "declare film {name}")

    licence = str(d.get("licence") or "").strip().lower()
    if licence != "apache-2.0":
        add("egwhisper-licence", "error",
            "licence %r is not the declared Apache-2.0"
            % (d.get("licence"),),
            "declare the model licence; weights stay "
            "outside the Pen")

    wer = d.get("wer")
    if wer is None:
        add("egwhisper-wer-undeclared", "warning",
            "backend WER not declared",
            "declare the Egyptian test WER", "declared")
    elif not isinstance(wer, (int, float)) \
            or isinstance(wer, bool) or wer < 0:
        add("egwhisper-wer-invalid", "error",
            "WER %r invalid" % (wer,),
            "declare a numeric WER", "declared")
    elif wer > EGWHISPER_WER_MAX:
        add("egwhisper-wer-high", "error",
            "WER %.2f over %.1f" % (wer, EGWHISPER_WER_MAX),
            "pick a stronger backend", "declared")
    elif wer > EGWHISPER_WER_WARN:
        add("egwhisper-wer-warn", "warning",
            "WER %.2f over %.1f" % (wer, EGWHISPER_WER_WARN),
            "check the transcript by ear", "declared")

    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = egwhisper_compile(
            d.get("words"),
            predict_timestamps=d.get("predict_timestamps"),
            timestamp_mix_pct=d.get("timestamp_mix_pct"),
            group_gap_s=d.get("group_gap_s"),
            max_cue_s=d.get("max_cue_s"),
            max_cue_chars=d.get("max_cue_chars"),
            speakers=d.get("speakers"),
            register=d.get("register"),
            purpose=d.get("purpose"))
    except (ValueError, TypeError) as exc:
        add("egwhisper-invalid-input", "error", str(exc),
            "supply word timestamps with the routing flag "
            "on, one speaker, navigation purpose", "words")
        proof = None

    if proof is not None:
        facts = {k: proof[k] for k in (
            "word_count", "timed_count", "dropped_count",
            "dropped_share", "cue_count", "off_grid_share",
            "tashkeel_marks", "digit_tokens", "sha256")}
        if proof["timestamp_mix_pct"] < EGWHISPER_MIX_WARN_PCT:
            add("egwhisper-mix-low", "warning",
                "timestamp-supervised mix %.1f%% under %.1f%%"
                % (proof["timestamp_mix_pct"],
                   EGWHISPER_MIX_WARN_PCT),
                "thin mix risks erased timestamp prediction",
                "routing")
        if proof["dropped_share"] > EGWHISPER_DROPPED_MAX:
            add("egwhisper-dropped-high", "error",
                "dropped share %.2f over %.2f"
                % (proof["dropped_share"],
                   EGWHISPER_DROPPED_MAX),
                "too many words lost alignment; re-run or "
                "pick another backend", "dropped")
        elif proof["dropped_share"] > EGWHISPER_DROPPED_WARN:
            add("egwhisper-dropped-warn", "warning",
                "dropped share %.2f over %.2f; text kept, "
                "times estimated"
                % (proof["dropped_share"],
                   EGWHISPER_DROPPED_WARN),
                "check dropped words by ear", "dropped")
        if proof["off_grid_share"] > EGWHISPER_OFFGRID_MAX:
            add("egwhisper-offgrid-high", "error",
                "off-grid share %.2f over %.2f on the 20ms "
                "grid" % (proof["off_grid_share"],
                          EGWHISPER_OFFGRID_MAX),
                "times do not look like this backend's "
                "native output", "words")
        elif proof["off_grid_share"] > EGWHISPER_OFFGRID_WARN:
            add("egwhisper-offgrid-warn", "warning",
                "off-grid share %.2f over %.2f"
                % (proof["off_grid_share"],
                   EGWHISPER_OFFGRID_WARN),
                "measured, never snapped; check the source",
                "words")
        if proof["tashkeel_marks"]:
            add("egwhisper-tashkeel", "warning",
                "%d tashkeel mark(s) in %d word(s); Imla'i "
                "without tashkeel expected"
                % (proof["tashkeel_marks"],
                   len(proof["tashkeel_words"])),
                "strip tashkeel or check the source",
                "output")
        if proof["digit_tokens"]:
            add("egwhisper-digits", "warning",
                "digit token(s) %r; numerals as Arabic "
                "words expected" % (proof["digit_tokens"],),
                "expand numerals to Arabic words", "output")
        if proof["register"] not in ("formal",
                                     "egyptian-formal"):
            add("egwhisper-register", "warning",
                "register %r is not the formal register "
                "this backend was trained on"
                % (proof["register"],),
                "expect weaker transcripts on dialect",
                "declared")
        if proof["vtt_parse_errors"]:
            add("egwhisper-vtt-broken", "error",
                "cue VTT does not re-parse: %r"
                % (proof["vtt_parse_errors"],),
                "ship egwhisper_compile(...) verbatim",
                "output")
        if complete:
            if rendered != proof:
                add("egwhisper-rendered-mismatch", "error",
                    "rendered transcript differs from "
                    "egwhisper_compile output",
                    "ship egwhisper_compile(...) verbatim",
                    "output")
            else:
                verified = True

    status = d.get("status", "completed")
    if status not in EGWHISPER_STATUSES:
        add("egwhisper-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "output")
    elif status == "failed":
        add("egwhisper-output-failed", "error",
            "transcription marked failed",
            "re-run; do not ship a failed transcript",
            "output")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "egwhisper-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "egwhisper-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r" % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("egwhisper bundle must be a dict")
    return {"film": d.get("film"),
            "licence": d.get("licence"),
            "wer": d.get("wer"),
            "words": d.get("words"),
            "predict_timestamps": True
            if d.get("predict_timestamps") is None
            else d.get("predict_timestamps"),
            "timestamp_mix_pct": EGWHISPER_DEFAULT_MIX_PCT
            if d.get("timestamp_mix_pct") is None
            else d.get("timestamp_mix_pct"),
            "group_gap_s": 0.80
            if d.get("group_gap_s") is None
            else d.get("group_gap_s"),
            "max_cue_s": 7.0
            if d.get("max_cue_s") is None
            else d.get("max_cue_s"),
            "max_cue_chars": 42
            if d.get("max_cue_chars") is None
            else d.get("max_cue_chars"),
            "speakers": 1 if d.get("speakers") is None
            else d.get("speakers"),
            "register": d.get("register") or "formal",
            "purpose": d.get("purpose") or "navigation",
            "rendered": d.get("rendered"),
            "status": d.get("status", "completed"),
            "accepted": d.get("accepted") or []}


def egwhisper_plan(d):
    """Plan the Egyptian Whisper word-timestamp gate.

    ``d`` is {"film": {"name"}, "licence", "wer", "words",
    "predict_timestamps", "timestamp_mix_pct",
    "group_gap_s", "max_cue_s", "max_cue_chars",
    "speakers", "register", "purpose", "rendered":
    <egwhisper_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification (compile + sha
    re-derived)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "egwhisper", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "egwhisper_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "egwhisper_verified": verified,
        "facts": facts})
    return normalised


def egwhisper_check(plan):
    """Validate an :func:`egwhisper_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "egwhisper":
        raise ValueError("not an egwhisper_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "egwhisper_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "egwhisper_verified": verified,
            "facts": facts,
            "coverage": egwhisper_coverage()}


def egwhisper_report(plan):
    """Gate result + per-code counts for one job."""
    result = egwhisper_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = egwhisper_text(plan)
    return result


def egwhisper_text(plan):
    """One-line summary + one line per finding."""
    result = egwhisper_check(plan)
    lines = ["egwhisper: %d error(s), %d warning(s), "
             "egwhisper_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["egwhisper_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def egwhisper_coverage():
    """The six egwhisper guarantees, all enforced, plus
    honest pipeline coverage: the gate validates routing,
    20ms word times, dropped words and grouping itself;
    the model weights stay outside, no audio is
    transcribed or claimed, and timestamps stay a
    navigation aid -- never forced alignment."""
    return {"total": len(EGWHISPER_GUARANTEES),
            "enforced": len(EGWHISPER_GUARANTEES),
            "guarantees": [g[0] for g in EGWHISPER_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence, WER"},
                {"stage": "routing", "status": "covered",
                 "note": "flag on, mix declared"},
                {"stage": "words", "status": "covered",
                 "note": "20ms grid measured"},
                {"stage": "dropped", "status": "covered",
                 "note": "text kept, estimate marked"},
                {"stage": "grouping", "status": "covered",
                 "note": "cues from words, segments ignored"},
                {"stage": "output", "status": "covered",
                 "note": "Imla'i measured, VTT, sha"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, wer, words, ...}
    فيُجمَّع هنا (mode: "measure")؛ بلا مخرج وبلا
    كلمات تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("egwhisper needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("words"):
            raise ValueError(
                "egwhisper needs rendered, or words")
        bundle["rendered"] = egwhisper_compile(
            bundle["words"],
            predict_timestamps=bundle.get(
                "predict_timestamps", True),
            timestamp_mix_pct=bundle.get(
                "timestamp_mix_pct",
                EGWHISPER_DEFAULT_MIX_PCT),
            group_gap_s=bundle.get("group_gap_s", 0.80),
            max_cue_s=bundle.get("max_cue_s", 7.0),
            max_cue_chars=bundle.get("max_cue_chars", 42),
            speakers=bundle.get("speakers", 1),
            register=bundle.get("register", "formal"),
            purpose=bundle.get("purpose", "navigation"))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = egwhisper_report(egwhisper_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة Whisper المصري بتوقيت كلمات: علم توجيه "
        "predict_timestamps شغّال وخلطة توقيت معلنة "
        "وشبكة 20ms مقيسة أبدًا لا تُقرَّب وكلمة سقطت "
        "محاذاتها تحتفظ بنصها بتقدير معلَّم وإشارات "
        "مجمّعة من الكلمات وإملاء إملائي مقيس وعون "
        "ملاحة فقط — تحكم على نتيجة ASR المصري نفسه "
        "قبل الشحن",
        "film{name}, licence, wer?, words[], "
        "predict_timestamps?, timestamp_mix_pct?, "
        "group_gap_s?, max_cue_s?, max_cue_chars?, "
        "speakers?, register?, purpose?, "
        "rendered? | words, accepted?"),
}
