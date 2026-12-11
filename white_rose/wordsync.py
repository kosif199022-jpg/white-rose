"""بوابة السرد المتزامن كلمةً كلمة (film.wordsync).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``wordsync`` في القلم الحي (run 124،
d11f0d9..54f51e5): كلمات نص معلنة بأزمنة هدف
وكلمات مسموعة مقاسة (ASR) بثقة، تُحاذى محليًا
بمسافة التحرير (مطابق/مستبدل/مفقود/زائد)، وخطأ
توقيت كل كلمة بالملي ثانية وتصنيفه مبكر/متأخر/
في وقته وانجراف إيقاع الكلام بين نصفي الفيلم
وميل الخطأ تُقاس، وجدول إبراز كاريوكي (الكلمة
النشطة لكل مدى إطارات) يُجمَّع وتغطيته تُقاس،
وتغطية التعليقات تُقاس، وورقة PNG وخريطة SVG
وفصول وبيان تُجمَّع حتميًا وتُهشَّم. نموذج
Dancan254/voiceover-video-skill مدروس منها
(رخصته غير موثقة، MIT حسب القائمة فقط كما دوّن
القلم؛ المضيف نفسه غير مضمّن) — عقد فقط، لا
مضيف ولا كود منسوخ، ولا يُدّعى أن ASR أو توليف
صوت حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـwordsync في الوردة):
``word_caption`` إشارات من أزمنة كلمات،
و``subalign`` محاذاة كلمات مسموعة لنص إشارة،
و``film.narrsync`` وضع لقطات توليف سطور في
فتحات صورة، و``film.voiceprof`` اتساق ملفات
صوت؛ لا شيء قبلها حاذى كلمات نص هدف بكلمات
ASR مقاسة وقاس خطأ كل كلمة وجدوَل الإبراز.

- :func:`wordsync_compile` تجميع النص والمسموع
  والمحاذاة والإبراز وقياسها.
- :func:`wordsync_at` الكلمة المبرزة عند زمن.
- :func:`wordsync_png_bytes` ورقة اتصال PNG.
- :func:`wordsync_svg_text` خريطة التزامن SVG.
- :func:`wordsync_chapters_text` فصول الأزواج.
- :func:`wordsync_manifest_text` بيان التجميع.
- البوابة ``wordsync_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, script, heard, duration_s, captions,
  tolerance_ms, max_drift_ms, fps, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات
  بكود دقيق + سبب.

حد صريح: مضيف voiceover-video-skill (رخصة غير
موثقة، عقد فقط) وأي ASR/TTS أو تصيير صوت أو
حرق تعليقات يبقون خارجًا؛ البوابة تحاذي وتقيس
وتجدوِل الإبراز وتحكم هنا محليًا.
"""

from fractions import Fraction
import hashlib
import io
import json
import math
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text
from .gate_report import \
    gate_apply_accepted as _gate_apply_accepted
from .gate_report import \
    gate_evaluate as _gate_evaluate
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "film.wordsync"

WORDSYNC_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(Dancan254/voiceover-video-skill MIT per listing, "
     "licence unverified; host stays outside, no code "
     "copied)"),
    ("tracked", "script and heard words carry id, label "
     "and word; duplicates, empty and unlabelled "
     "entries named"),
    ("aligned", "script words aligned to heard (ASR) "
     "words by edit-distance alignment; matched, "
     "substituted, missed and extra words measured"),
    ("timed", "per-word timing error in ms vs the "
     "declared target, early/late/on-time class, "
     "speaking-pace drift and error slope measured"),
    ("highlighted", "karaoke-style caption highlight "
     "schedule compiled: active word per frame run, "
     "highlight coverage measured"),
    ("captioned", "caption coverage of the timeline and "
     "reading speed measured; captions under half the "
     "timeline block"),
    ("rendered", "contact sheet, SVG timeline, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
WORDSYNC_STATUSES = ("completed", "failed")
WORDSYNC_MAX_ITEMS = 65536


def _num(value, what):
    """A finite JSON number as float; bool/str refuse."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _check_list(name, value):
    if value is None:
        return []
    if not isinstance(value, (list, tuple)) \
            or len(value) > WORDSYNC_MAX_ITEMS:
        raise ValueError("%s must be a list" % name)
    return value


def _text(value):
    return str(value or "").strip()


def _norm(word):
    return re.sub(r"[^\w']+", "", word.lower(),
                  flags=re.UNICODE)


def _parse_words(items, kind, start_key, end_key,
                 duration):
    rows, counts = [], {}
    for raw in items:
        if not isinstance(raw, dict):
            raise ValueError("%s word must be a dict"
                             % kind)
        wid = _text(raw.get("id"))
        if not wid:
            raise ValueError("%s word needs id" % kind)
        start = raw.get(start_key)
        end = raw.get(end_key)
        start = None if start is None else _num(
            start, start_key)
        end = None if end is None else _num(
            end, end_key)
        if start is not None and start < 0:
            raise ValueError("start_s >= 0")
        if start is not None and end is not None \
                and end <= start:
            raise ValueError("word needs start < end")
        counts[wid] = counts.get(wid, 0) + 1
        word = _text(raw.get("word"))
        row = {
            "id": wid,
            "label": _text(raw.get("label")),
            "word": word, "norm": _norm(word),
            "start_s": None if start is None
            else round(start, 6),
            "end_s": None if end is None
            else round(end, 6),
            "missing_timing": start is None
            or end is None,
            "outside": bool(
                (start is not None
                 and start >= duration)
                or (end is not None
                    and end > duration))}
        if kind == "heard":
            conf = raw.get("confidence")
            row["confidence"] = None if conf is None \
                else round(_num(conf, "confidence"), 6)
            if row["confidence"] is not None and not \
                    0.0 <= row["confidence"] <= 1.0:
                raise ValueError("confidence 0..1")
        rows.append(row)
    duplicates = sorted(k for k, v in counts.items()
                        if v > 1)
    return rows, duplicates


def _align(script_rows, heard_rows):
    """Minimize word edits, then prefer exact and closest timed matches."""
    n, m = len(script_rows), len(heard_rows)

    def timing(row):
        start, end = row["start_s"], row["end_s"]
        if row["outside"] or start is None or end is None:
            return None
        # Use integer ticks for stable comparisons at equal distances.
        # Convert as an exact ratio to avoid overflow on extreme timestamps.
        def ticks(t):
            num, den = t.as_integer_ratio()
            return round(Fraction(num * 1_000_000, den))
        return ticks(start), ticks(end)

    script_t = [timing(row) for row in script_rows]
    heard_t = [timing(row) for row in heard_rows]
    # Scores use two rows; one byte per cell retains the traceback.
    trace = [bytearray([2]) * (m+1)]
    previous = [(j,0,0,0) for j in range(m+1)]
    for i in range(1,n+1):
        current = [(i,0,0,0)]
        moves = bytearray(m+1)
        moves[0] = 1
        source, st = script_rows[i-1], script_t[i-1]
        for j in range(1,m+1):
            exact = source["norm"] == heard_rows[j-1]["norm"]
            ht = heard_t[j-1]
            timed = exact and st is not None and ht is not None
            drift = abs(st[0]-ht[0]) + abs(st[1]-ht[1]) if timed else 0
            edits, exacts, missing, error = previous[j-1]
            d = (edits+(0 if exact else 2),exacts-int(exact),
                 missing+int(exact and not timed),error+drift)
            up = previous[j]
            left = current[j-1]
            a = (up[0]+1,*up[1:])
            b = (left[0]+1,*left[1:])
            if d <= a and d <= b:
                current.append(d)
            elif a <= b:
                current.append(a)
                moves[j] = 1
            else:
                current.append(b)
                moves[j] = 2
        trace.append(moves)
        previous = current
    pairs, missed, extra = [], [], []
    i,j = n,m
    while i or j:
        step = trace[i][j]
        if step == 0:
            pairs.append((i-1,j-1))
            i -= 1
            j -= 1
        elif step == 1:
            missed.append(i-1)
            i -= 1
        else:
            extra.append(j-1)
            j -= 1
    return pairs[::-1], missed[::-1], extra[::-1], previous[m][0]


def _mean(vals):
    return sum(vals) / len(vals) if vals else None


def _union_length(spans):
    covered, current = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if current is None or start > current[1]:
            if current is not None:
                covered += current[1] - current[0]
            current = [start, end]
        else:
            current[1] = max(current[1], end)
    if current is not None:
        covered += current[1] - current[0]
    return covered


def _parse_captions(captions, duration):
    rows, spans, fast = [], [], []
    for raw in captions:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"),
                     "caption start_s")
        end = _num(raw.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError(
                "caption needs 0 <= start < end")
        text = _text(raw.get("text"))
        wps = len(text.split()) / (end - start)
        rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        spans.append((max(0.0, start),
                      min(duration, end)))
        if wps > 4.0:
            fast.append(text[:24])
    return rows, _union_length(spans), fast


def wordsync_compile(title, script, heard, duration_s,
                     captions=None, tolerance_ms=250.0,
                     max_drift_ms=500.0, fps=30):
    """Compile declared script words (target times)
    against measured heard words: edit-distance
    alignment, per-word timing error and class,
    pace drift/slope, karaoke highlight runs and
    caption coverage. Structural problems raise."""
    title = _text(title)
    if not title:
        raise ValueError("wordsync title required")
    duration = _num(duration_s, "duration_s")
    tolerance_ms = _num(tolerance_ms, "tolerance_ms")
    max_drift_ms = _num(max_drift_ms, "max_drift_ms")
    if duration <= 0 or tolerance_ms < 0 \
            or max_drift_ms < 0:
        raise ValueError("duration > 0, caps >= 0")
    if not isinstance(fps, int) \
            or isinstance(fps, bool) \
            or not 1 <= fps <= 240:
        raise ValueError("fps 1..240")
    script = _check_list("script", script)
    heard = _check_list("heard", heard)
    captions = _check_list("captions", captions)
    if len(script) * len(heard) > 1000000:
        raise ValueError("alignment too large")
    script_rows, dup_script = _parse_words(
        script, "script", "target_start_s",
        "target_end_s", duration)
    heard_rows, dup_heard = _parse_words(
        heard, "heard", "start_s", "end_s", duration)
    pairs, missed, extra, distance = _align(
        script_rows, heard_rows)
    pair_rows = []
    for si, hi in pairs:
        s, h = script_rows[si], heard_rows[hi]
        err = end_err = ratio = None
        if s["start_s"] is not None \
                and h["start_s"] is not None:
            err = (h["start_s"] - s["start_s"]) * 1000.0
        if s["end_s"] is not None \
                and h["end_s"] is not None:
            end_err = (h["end_s"] - s["end_s"]) * 1000.0
        if None not in (s["start_s"], s["end_s"],
                        h["start_s"], h["end_s"]) \
                and s["end_s"] > s["start_s"]:
            ratio = (h["end_s"] - h["start_s"]) / \
                (s["end_s"] - s["start_s"])
        cls = None
        if err is not None:
            cls = ("early" if err < -tolerance_ms else
                   "late" if err > tolerance_ms
                   else "on_time")
        pair_rows.append({
            "script_id": s["id"], "heard_id": h["id"],
            "word": s["word"], "heard_word": h["word"],
            "matched": s["norm"] == h["norm"],
            "target_start_s": s["start_s"],
            "target_end_s": s["end_s"],
            "heard_start_s": h["start_s"],
            "heard_end_s": h["end_s"],
            "error_ms": None if err is None
            else round(err, 6),
            "end_error_ms": None if end_err is None
            else round(end_err, 6),
            "span_ratio": None if ratio is None
            else round(ratio, 6),
            "class": cls,
            "confidence": h["confidence"]})
    errors = [p["error_ms"] for p in pair_rows
              if p["error_ms"] is not None]
    half = duration / 2.0
    first = [p["error_ms"] for p in pair_rows
             if p["error_ms"] is not None
             and p["target_start_s"] is not None
             and p["target_start_s"] < half]
    second = [p["error_ms"] for p in pair_rows
              if p["error_ms"] is not None
              and p["target_start_s"] is not None
              and p["target_start_s"] >= half]
    drift = None
    if first and second:
        drift = _mean(second) - _mean(first)
    slope = None
    pts = [(p["target_start_s"], p["error_ms"])
           for p in pair_rows
           if p["error_ms"] is not None
           and p["target_start_s"] is not None]
    if len(pts) >= 2:
        mx = _mean([x for x, _ in pts])
        my = _mean([y for _, y in pts])
        den = sum((x - mx) ** 2 for x, _ in pts)
        if den > 0:
            slope = sum((x - mx) * (y - my)
                        for x, y in pts) / den * 60.0
    highlights = []
    for p in pair_rows:
        if p["heard_start_s"] is None \
                or p["heard_end_s"] is None:
            continue
        lo = max(0.0, p["heard_start_s"])
        hi = min(duration, p["heard_end_s"])
        if hi <= lo:
            continue
        highlights.append({
            "word_id": p["script_id"], "word": p["word"],
            "start_s": round(lo, 6),
            "end_s": round(hi, 6),
            "frame_start": int(math.floor(lo * fps)),
            "frame_end": max(
                int(math.floor(lo * fps)),
                int(math.ceil(hi * fps)) - 1)})
    highlights.sort(key=lambda r: (r["start_s"],
                                   r["word_id"]))
    runs = []
    for row in highlights:
        if runs and runs[-1]["word_id"] == row["word_id"] \
                and row["frame_start"] \
                <= runs[-1]["frame_end"] + 1:
            runs[-1]["frame_end"] = max(
                runs[-1]["frame_end"], row["frame_end"])
            runs[-1]["end_s"] = max(runs[-1]["end_s"],
                                    row["end_s"])
        else:
            runs.append(dict(row))
    covered_h = _union_length(
        [(r["start_s"], r["end_s"]) for r in highlights])
    frame_union, current = [], None
    for lo, hi in sorted(
            (r["frame_start"], r["frame_end"])
            for r in runs):
        if current is None or lo > current[1] + 1:
            if current is not None:
                frame_union.append(tuple(current))
            current = [lo, hi]
        else:
            current[1] = max(current[1], hi)
    if current is not None:
        frame_union.append(tuple(current))
    caption_rows, covered, fast_captions = \
        _parse_captions(captions, duration)
    starts = [r["start_s"] for r in heard_rows
              if r["start_s"] is not None]
    overlaps = [[a["id"], b["id"]]
                for i, a in enumerate(heard_rows)
                for b in heard_rows[i + 1:]
                if None not in (a["start_s"], a["end_s"],
                                b["start_s"], b["end_s"])
                and a["start_s"] < b["end_s"]
                and b["start_s"] < a["end_s"]]
    script_span = None
    timed_s = [r for r in script_rows
               if r["start_s"] is not None
               and r["end_s"] is not None]
    if timed_s:
        script_span = max(r["end_s"] for r in timed_s) \
            - min(r["start_s"] for r in timed_s)
    n, m = len(script_rows), len(heard_rows)
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "tolerance_ms": round(tolerance_ms, 6),
        "max_drift_ms": round(max_drift_ms, 6),
        "fps": fps,
        "script": script_rows, "heard": heard_rows,
        "pairs": pair_rows, "captions": caption_rows,
        "highlight_runs": runs,
        "stats": {
            "script_words": n, "heard_words": m,
            "pairs": len(pair_rows),
            "matched": sum(1 for p in pair_rows
                           if p["matched"]),
            "substituted": [p["script_id"]
                            for p in pair_rows
                            if not p["matched"]],
            "missed": [script_rows[k]["id"]
                       for k in missed],
            "extra": [heard_rows[k]["id"] for k in extra],
            "edit_distance": distance,
            "accuracy": round(
                sum(1 for p in pair_rows if p["matched"])
                / n, 6) if n else None,
            "early": [p["script_id"] for p in pair_rows
                      if p["class"] == "early"],
            "late": [p["script_id"] for p in pair_rows
                     if p["class"] == "late"],
            "on_time": sum(1 for p in pair_rows
                           if p["class"] == "on_time"),
            "mean_error_ms": None if not errors else
            round(_mean(errors), 6),
            "mean_abs_error_ms": None if not errors else
            round(_mean([abs(e) for e in errors]), 6),
            "max_abs_error_ms": None if not errors else
            round(max(abs(e) for e in errors), 6),
            "drift_ms": None if drift is None
            else round(drift, 6),
            "drift_over": bool(drift is not None
                               and abs(drift)
                               > max_drift_ms),
            "slope_ms_per_min": None if slope is None
            else round(slope, 6),
            "target_wpm": round(n / duration * 60.0, 6),
            "heard_wpm": round(m / duration * 60.0, 6),
            "pace_ratio": round(m / n, 6) if n else None,
            "duplicate_script": dup_script,
            "duplicate_heard": dup_heard,
            "outside": [r["id"] for r in
                        script_rows + heard_rows
                        if r["outside"]],
            "missing_timing": [r["id"] for r in
                               script_rows + heard_rows
                               if r["missing_timing"]],
            "unlabelled": [r["id"] for r in
                           script_rows + heard_rows
                           if not r["label"]],
            "empty_word": [r["id"] for r in
                           script_rows + heard_rows
                           if not r["word"]],
            "low_confidence": [
                r["id"] for r in heard_rows
                if r["confidence"] is not None
                and r["confidence"] < 0.5],
            "highlight_coverage": round(
                covered_h / duration, 6),
            "highlight_script_coverage": None
            if not script_span else round(
                covered_h / script_span, 6),
            "highlight_frames": sum(
                hi - lo + 1 for lo, hi in frame_union),
            "total_frames": int(math.ceil(duration
                                          * fps)),
            "caption_coverage": round(covered / duration,
                                      6),
            "fast_captions": fast_captions,
            "overlaps": overlaps,
            "out_of_order": sum(
                1 for a, b in zip(starts, starts[1:])
                if b < a),
            "duplicate_starts": len(starts)
            - len(set(starts)),
            "no_script": not script_rows,
            "no_heard": not heard_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def wordsync_at(title, script, heard, duration_s,
                time_s, **kwargs):
    """Active highlighted word at one time (or None in
    a gap); out-of-range refused."""
    req = wordsync_compile(title, script, heard,
                           duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for row in req["highlight_runs"]:
        if row["start_s"] <= t < row["end_s"]:
            active = row
            break
    pair = None
    if active is not None:
        for row in req["pairs"]:
            if row["script_id"] == active["word_id"]:
                pair = row
                break
    return {"t": round(t, 6),
            "frame": int(t * req["fps"]),
            "word_id": None if active is None
            else active["word_id"],
            "word": None if active is None
            else active["word"],
            "error_ms": None if pair is None
            else pair["error_ms"],
            "class": None if pair is None
            else pair["class"]}


def wordsync_chapters_text(title, script, heard,
                           duration_s, **kwargs):
    """One chapter line per aligned word pair."""
    req = wordsync_compile(title, script, heard,
                           duration_s, **kwargs)
    rows = ["word %.3f..%.3f %s %s heard %s "
            "error %sms %s"
            % (p["target_start_s"] or 0.0,
               p["target_end_s"] or 0.0,
               p["script_id"], p["word"],
               p["heard_word"], p["error_ms"],
               p["class"]) for p in req["pairs"]]
    rows += ["missed %s" % wid
             for wid in req["stats"]["missed"]]
    rows += ["extra %s" % wid
             for wid in req["stats"]["extra"]]
    return "\n".join(rows) + ("\n" if rows else "")


def wordsync_manifest_text(title, script, heard,
                           duration_s, **kwargs):
    """Word-synced narration manifest."""
    req = wordsync_compile(title, script, heard,
                           duration_s, **kwargs)
    st = req["stats"]
    rows = ["# wordsync %s %.3fs %d script %d heard "
            "matched %d missed %d extra %d "
            "mean-abs-error %sms drift %sms "
            "highlight %.0f%% captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["script_words"], st["heard_words"],
               st["matched"], len(st["missed"]),
               len(st["extra"]), st["mean_abs_error_ms"],
               st["drift_ms"],
               100 * st["highlight_coverage"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for p in req["pairs"]:
        rows.append(
            "word %s %s target %s..%s heard %s %s..%s "
            "error %sms end-error %sms span-ratio %s %s"
            % (p["script_id"], p["word"],
               p["target_start_s"], p["target_end_s"],
               p["heard_word"], p["heard_start_s"],
               p["heard_end_s"], p["error_ms"],
               p["end_error_ms"], p["span_ratio"],
               p["class"]))
    for run in req["highlight_runs"]:
        rows.append(
            "highlight %s %s %.3f..%.3f frames %d..%d"
            % (run["word_id"], run["word"],
               run["start_s"], run["end_s"],
               run["frame_start"], run["frame_end"]))
    for cap in req["captions"]:
        rows.append("caption %.3f..%.3f %s"
                    % (cap["start_s"], cap["end_s"],
                       cap["text"]))
    rows.append("missed %s extra %s substituted %s "
                "early %s late %s"
                % (st["missed"], st["extra"],
                   st["substituted"], st["early"],
                   st["late"]))
    return "\n".join(rows) + "\n"


def wordsync_png_bytes(title, script, heard,
                       duration_s, **kwargs):
    """Contact sheet: script/heard/error/highlight."""
    from PIL import Image, ImageDraw
    req = wordsync_compile(title, script, heard,
                           duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "wordsync %s: %d script %d heard "
              "matched %d missed %d extra %d"
              % (req["title"], st["script_words"],
                 st["heard_words"], st["matched"],
                 len(st["missed"]), len(st["extra"])),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 130 + t / total * 920

    for name, y in (("script", 70), ("heard", 170),
                    ("error", 270), ("highlight", 370)):
        draw.text((30, y + 8), name,
                  fill=(180, 180, 195))
        draw.line([130, y + 18, 1050, y + 18],
                  fill=(70, 76, 96))
    for r in req["script"]:
        if r["start_s"] is None or r["end_s"] is None:
            continue
        draw.rectangle([x_of(r["start_s"]), 70,
                        x_of(r["end_s"]), 116],
                       outline=(95, 209, 201), width=2)
        draw.text((x_of(r["start_s"]) + 4, 74),
                  "%s %s" % (r["id"], r["word"][:12]),
                  fill=(180, 240, 230))
        draw.text((x_of(r["start_s"]) + 4, 90),
                  "target %.2fs" % r["start_s"],
                  fill=(160, 220, 210))
    for r in req["heard"]:
        if r["start_s"] is None or r["end_s"] is None:
            continue
        draw.rectangle([x_of(r["start_s"]), 170,
                        x_of(r["end_s"]), 216],
                       outline=(150, 190, 255), width=2)
        draw.text((x_of(r["start_s"]) + 4, 174),
                  "%s %s" % (r["id"], r["word"][:12]),
                  fill=(190, 215, 255))
        draw.text((x_of(r["start_s"]) + 4, 190),
                  "heard %.2fs" % r["start_s"],
                  fill=(170, 195, 240))
    for p in req["pairs"]:
        if p["target_start_s"] is None \
                or p["target_end_s"] is None:
            continue
        colour = (120, 220, 140) \
            if p["class"] == "on_time" \
            else (240, 140, 140)
        draw.rectangle([x_of(p["target_start_s"]), 270,
                        x_of(p["target_end_s"]), 316],
                       outline=colour, width=2)
        draw.text((x_of(p["target_start_s"]) + 4, 274),
                  "%s %s" % (p["script_id"], p["class"]),
                  fill=(200, 245, 210))
        draw.text((x_of(p["target_start_s"]) + 4, 290),
                  "error %sms" % (p["error_ms"],),
                  fill=(180, 230, 195))
    for run in req["highlight_runs"]:
        draw.rectangle([x_of(run["start_s"]), 370,
                        x_of(run["end_s"]), 400],
                       outline=(200, 120, 220), width=1)
        draw.text((x_of(run["start_s"]) + 4, 378),
                  run["word"][:16], fill=(225, 190, 245))
    notes = [
        "accuracy %s mean |error| %sms max %sms "
        "on-time %d early %s late %s"
        % (st["accuracy"], st["mean_abs_error_ms"],
           st["max_abs_error_ms"], st["on_time"],
           st["early"] or "none", st["late"] or "none"),
        "drift %sms slope %sms/min pace target %.0fwpm "
        "heard %.0fwpm"
        % (st["drift_ms"], st["slope_ms_per_min"],
           st["target_wpm"], st["heard_wpm"]),
        "missed %s extra %s substituted %s "
        "highlight %.0f%% captions %.0f%%"
        % (st["missed"] or "none", st["extra"] or "none",
           st["substituted"] or "none",
           100 * st["highlight_coverage"],
           100 * st["caption_coverage"]),
        "rows = script / heard / error / highlight; "
        "red error = early or late",
        "wordsync sha %s" % req["sha256"][:16]]
    y = 450
    for note in notes:
        draw.text((90, y), note, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def wordsync_svg_text(title, script, heard,
                      duration_s, **kwargs):
    """Word-sync timeline as SVG."""
    req = wordsync_compile(title, script, heard,
                           duration_s, **kwargs)
    st = req["stats"]
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 40 + t / total * 1020

    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="1100" height="420">',
             '<rect width="1100" height="420" '
             'fill="#181820"/>',
             '<text x="40" y="30" fill="#f0f0f5" '
             'font-size="16">wordsync %s: %d script, '
             '%d heard, matched %d</text>'
             % (req["title"], st["script_words"],
                st["heard_words"], st["matched"])]
    for r in req["script"]:
        if r["start_s"] is None or r["end_s"] is None:
            continue
        parts.append(
            '<rect x="%.1f" y="60" width="%.1f" '
            'height="44" fill="none" stroke="#5fd1c9"/>'
            '<text x="%.1f" y="86" fill="#b4f0e6" '
            'font-size="11">%s %s</text>'
            % (x_of(r["start_s"]),
               x_of(r["end_s"]) - x_of(r["start_s"]),
               x_of(r["start_s"]) + 4, r["id"],
               r["word"][:16]))
    for p in req["pairs"]:
        if p["heard_start_s"] is None \
                or p["heard_end_s"] is None:
            continue
        parts.append(
            '<rect x="%.1f" y="140" width="%.1f" '
            'height="44" fill="none" stroke="#96beff"/>'
            '<text x="%.1f" y="166" fill="#c3d9ff" '
            'font-size="11">%s %s</text>'
            '<rect x="%.1f" y="230" width="%.1f" '
            'height="44" fill="none" stroke="#78dc8c"/>'
            '<text x="%.1f" y="256" fill="#c8f5d2" '
            'font-size="11">%s error %sms</text>'
            % (x_of(p["heard_start_s"]),
               x_of(p["heard_end_s"])
               - x_of(p["heard_start_s"]),
               x_of(p["heard_start_s"]) + 4,
               p["heard_id"], p["heard_word"][:16],
               x_of(p["heard_start_s"]),
               x_of(p["heard_end_s"])
               - x_of(p["heard_start_s"]),
               x_of(p["heard_start_s"]) + 4,
               p["script_id"], p["error_ms"]))
    for run in req["highlight_runs"]:
        parts.append(
            '<rect x="%.1f" y="310" width="%.1f" '
            'height="28" fill="#c878dc"/><text x="%.1f" '
            'y="328" fill="#142018" font-size="11">'
            '%s</text>'
            % (x_of(run["start_s"]),
               x_of(run["end_s"]) - x_of(run["start_s"]),
               x_of(run["start_s"]) + 4,
               run["word"][:20]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">wordsync %s: accuracy %s, '
        'mean |error| %sms, drift %sms, '
        'highlight %.0f%%</text>'
        % (req["title"], st["accuracy"],
           st["mean_abs_error_ms"], st["drift_ms"],
           100 * st["highlight_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "tolerance_ms": d.get("tolerance_ms", 250.0),
            "max_drift_ms": d.get("max_drift_ms", 500.0),
            "fps": d.get("fps", 30)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not _text(board.get("name")):
        add("wordsync-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = _text(d.get("licence")).lower()
    if licence != "contract-only":
        add("wordsync-licence", "error",
            "licence %r is not contract-only "
            "(Dancan254/voiceover-video-skill MIT per "
            "listing, licence unverified; host outside, "
            "no code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = wordsync_compile(
            d.get("title"), d.get("script"),
            d.get("heard"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("wordsync-invalid-input", "error", str(exc),
            "declare script/heard the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"script_words": st["script_words"],
                 "heard_words": st["heard_words"],
                 "matched": st["matched"],
                 "mean_abs_error_ms":
                 st["mean_abs_error_ms"],
                 "drift_ms": st["drift_ms"],
                 "sha256": proof["sha256"]}
        if st["no_script"]:
            add("wordsync-no-script", "error",
                "no script words declared",
                "declare the script words", "tracked")
        if st["no_heard"]:
            add("wordsync-no-heard", "error",
                "no heard words declared",
                "declare the measured ASR words",
                "tracked")
        if st["duplicate_script"] \
                or st["duplicate_heard"]:
            add("wordsync-duplicate-id", "error",
                "duplicate id(s) script %s heard %s"
                % (st["duplicate_script"],
                   st["duplicate_heard"]),
                "one id per word", "tracked")
        if st["outside"]:
            add("wordsync-outside", "error",
                "word(s) %s outside the timeline"
                % (st["outside"],),
                "keep spans inside the duration",
                "tracked")
        if st["missing_timing"]:
            add("wordsync-missing-timing", "error",
                "word(s) %s lack target or measured "
                "timing" % (st["missing_timing"],),
                "time every script and heard word",
                "timed")
        if st["caption_coverage"] < 0.5:
            add("wordsync-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("wordsync-unlabelled", "warning",
                "unlabelled word(s) %s"
                % (st["unlabelled"],),
                "label every word", "tracked")
        if st["empty_word"]:
            add("wordsync-empty-word", "warning",
                "word(s) %s have empty text"
                % (st["empty_word"],),
                "write every word", "tracked")
        if st["early"]:
            add("wordsync-early", "warning",
                "word(s) %s spoken early past %.0fms"
                % (st["early"], proof["tolerance_ms"]),
                "hold narration to the target times",
                "timed")
        if st["late"]:
            add("wordsync-late", "warning",
                "word(s) %s spoken late past %.0fms"
                % (st["late"], proof["tolerance_ms"]),
                "hold narration to the target times",
                "timed")
        if st["missed"]:
            add("wordsync-missed", "warning",
                "script word(s) %s never heard"
                % (st["missed"],),
                "re-voice the missed words", "aligned")
        if st["extra"]:
            add("wordsync-extra", "warning",
                "heard word(s) %s not in the script"
                % (st["extra"],),
                "cut or script the extra words",
                "aligned")
        if st["substituted"]:
            add("wordsync-substituted", "warning",
                "word(s) %s heard as a different word"
                % (st["substituted"],),
                "re-voice substituted words", "aligned")
        if st["drift_over"]:
            add("wordsync-drift", "warning",
                "speaking-pace drift %sms between film "
                "halves past %.0fms"
                % (st["drift_ms"], proof["max_drift_ms"]),
                "hold one pace across the film", "timed")
        if st["low_confidence"]:
            add("wordsync-low-confidence", "warning",
                "heard word(s) %s under 0.5 ASR "
                "confidence" % (st["low_confidence"],),
                "re-check low-confidence words",
                "aligned")
        if st["highlight_coverage"] < 0.5:
            add("wordsync-highlight-gap", "warning",
                "highlight covers only %.0f%% of the "
                "timeline"
                % (100 * st["highlight_coverage"]),
                "highlight the spoken words",
                "highlighted")
        if st["overlaps"]:
            add("wordsync-overlap", "warning",
                "overlapping heard pair(s) %s"
                % (st["overlaps"],),
                "separate overlapping words", "tracked")
        if st["fast_captions"]:
            add("wordsync-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("wordsync-out-of-order", "warning",
                "%d heard word(s) out of time order"
                % st["out_of_order"],
                "sort the heard list", "tracked")
        if st["duplicate_starts"]:
            add("wordsync-duplicate-start", "warning",
                "%d duplicate heard start(s)"
                % st["duplicate_starts"],
                "one word per start", "tracked")
        if complete:
            if rendered != proof:
                add("wordsync-rendered-mismatch",
                    "error",
                    "rendered wordsync compile differs "
                    "from wordsync_compile output",
                    "ship wordsync_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in WORDSYNC_STATUSES:
        add("wordsync-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("wordsync-output-failed", "error",
            "wordsync marked failed",
            "recompile the sync; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "wordsync", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "wordsync",
        ("board", "licence", "title", "script",
         "heard", "duration_s"),
        _compile_kwargs)


def wordsync_plan(d):
    """Plan the wordsync gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "script", "heard", "duration_s", "captions",
    "tolerance_ms", "max_drift_ms", "fps",
    "rendered": <wordsync_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("wordsync", _normalise,
                      _evaluate, d)


def wordsync_check(plan):
    """Validate a :func:`wordsync_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("wordsync", "a", _evaluate,
                       wordsync_coverage, plan)


def wordsync_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(wordsync_check,
                        wordsync_text, plan)


def wordsync_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("wordsync", wordsync_check, plan)


def wordsync_coverage():
    """The seven wordsync guarantees, all enforced,
    plus honest pipeline coverage: this module
    aligns declared script words to measured ASR
    timings, measures timing error, drift and the
    highlight schedule itself; the
    voiceover-video-skill host (MIT per listing,
    licence unverified, contract only), any
    ASR/TTS, audio rendering, caption burn-in and
    host file write stay outside."""
    return _gate_coverage(WORDSYNC_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered",
         "script/heard declared"),
        ("aligned", "covered",
         "edit-distance missed/extra/substituted"),
        ("timed", "covered",
         "error ms, early/late, pace drift"),
        ("highlighted", "covered",
         "active-word frame runs, coverage"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    script, heard, duration_s} فيُجمَّع البناء
    هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "wordsync needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("script") is None \
                or bundle.get("heard") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "wordsync needs rendered, or title+"
                "script+heard+duration_s")
        bundle["rendered"] = wordsync_compile(
            bundle["title"], bundle["script"],
            bundle["heard"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = wordsync_report(wordsync_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة السرد المتزامن كلمةً كلمة: كلمات نص "
        "معلنة بأزمنة هدف وكلمات مسموعة مقاسة بثقة "
        "تُحاذى بمسافة التحرير، وخطأ توقيت كل كلمة "
        "بالملي ثانية وتصنيفه مبكر/متأخر/في وقته "
        "والمفقود والزائد والمستبدل وانجراف إيقاع "
        "الكلام وميل الخطأ تُقاس، وجدول إبراز "
        "كاريوكي بالكلمة النشطة لكل مدى إطارات "
        "يُجمَّع، وناقص التوقيت وخارج الخط يحظران، "
        "وتغطية التعليقات تُقاس، وورقة PNG وخريطة "
        "SVG وفصول وبيان قبل الشحن (wordsync word "
        "sync script heard alignment error drift "
        "karaoke highlight)",
        "board{name}, licence, title, script, "
        "heard, duration_s, captions?, "
        "tolerance_ms?, max_drift_ms?, fps?, "
        "rendered? | title+script+heard+duration_s, "
        "accepted?"),
}
