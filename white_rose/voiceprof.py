"""بوابة اتساق ملفات الصوت (film.voiceprof).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``voiceprof`` في القلم الحي (run 123،
06c7319..64f1a48، هبطت كاملة أثناء دفعة
narrsync فضُمّنت بالترتيب): ملفات صوت معلنة
لكل راوٍ (هدف حدة Hz وسرعة كلام wpm وعلو
LUFS ولغة وسماحيات) وسطور مقاسة (حدة وسرعة
وعلو لكل سطر) تُجمَّع محليًا: انحراف كل سطر
عن هدف ملفه (حدة بأنصاف النغمات وسرعة بالنسبة
وعلو بوحدات LU) وضربات السماحية واتساق كل
ملف وانجراف النصف الأول مقابل الثاني والتبديلات
وحصة الملف المهيمن تُقاس، والمجهول ملفه وخارج
الخط وناقص القياس يحظرون، وخارج السماحية
والانجراف يحذّران، وتغطية التعليقات تُقاس،
وورقة PNG وخريطة SVG وفصول وبيان تُجمَّع
حتميًا وتُهشَّم. نموذج s1dashu/animated-voiceover
مدروس منها (رخصته غير موثقة كما دوّن القلم؛
المضيف نفسه غير مضمّن) — عقد فقط، لا مضيف
ولا كود منسوخ، ولا يُدّعى أن توليف أو تحليل
صوت حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـvoiceprof في الوردة):
``film.narrsync`` وضع لقطات التوليف في فتحات
الصورة والانجراف والجدولة، و``retake`` تجميع
لقطات سطر واحد، و``subalign`` محاذاة كلمات؛
لا شيء قبلها قارن قياسات صوت كل سطر بملف
راوٍ معلن وسماحياته واتساقه عبر الفيلم.

- :func:`voiceprof_compile` تجميع الملفات
  والسطور والانحرافات والاتساق وقياسها.
- :func:`voiceprof_at` السطر المقاس عند زمن.
- :func:`voiceprof_png_bytes` ورقة اتصال PNG.
- :func:`voiceprof_svg_text` خريطة الملفات SVG.
- :func:`voiceprof_chapters_text` فصول السطور.
- :func:`voiceprof_manifest_text` بيان التجميع.
- البوابة ``voiceprof_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, profiles, lines, duration_s, captions,
  max_switches, max_pitch_drift,
  max_rate_drift_pct, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق
  + سبب.

حد صريح: مضيف animated-voiceover (رخصة غير
موثقة، عقد فقط) وأي توليف TTS أو تحليل صوت
يبقون خارجًا؛ البوابة تجمّع وتقارن وتحكم هنا
محليًا.
"""

import hashlib
import io
import json
import math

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

CAPABILITY = "film.voiceprof"

VOICEPROF_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(s1dashu/animated-voiceover licence unverified; "
     "host stays outside, no code copied)"),
    ("tracked", "voice profiles and measured lines carry "
     "id and label; duplicates, empty and unlabelled "
     "entries named"),
    ("measured", "every line carries measured pitch, "
     "speaking rate and loudness; deviation from its "
     "declared profile target measured per dimension"),
    ("consistent", "pitch deviation in semitones, rate "
     "deviation in percent and loudness deviation in LU "
     "checked against per-profile tolerances; "
     "consistency score per profile measured"),
    ("stable", "first-half vs second-half pitch/rate "
     "drift per profile, profile switches and dominant "
     "profile share measured across the film"),
    ("captioned", "caption coverage of the timeline and "
     "reading speed measured; captions under half the "
     "timeline block"),
    ("rendered", "contact sheet, SVG timeline, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
VOICEPROF_STATUSES = ("completed", "failed")
VOICEPROF_MAX_ITEMS = 65536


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
            or len(value) > VOICEPROF_MAX_ITEMS:
        raise ValueError("%s must be a list" % name)
    return value


def _text(value):
    return str(value or "").strip()


def _mean(values):
    return sum(values) / len(values) if values else None


def _parse_profiles(profiles):
    rows, counts = [], {}
    for raw in profiles:
        if not isinstance(raw, dict):
            raise ValueError("profile must be a dict")
        pid = _text(raw.get("id"))
        pitch = _num(raw.get("target_pitch_hz"),
                     "target_pitch_hz")
        rate = _num(raw.get("target_rate_wpm"),
                    "target_rate_wpm")
        loud = _num(raw.get("target_loudness_lufs"),
                    "target_loudness_lufs")
        tol_p = _num(raw.get("tol_pitch_semitones", 1.0),
                     "tol_pitch_semitones")
        tol_r = _num(raw.get("tol_rate_pct", 10.0),
                     "tol_rate_pct")
        tol_l = _num(raw.get("tol_loudness_lu", 2.0),
                     "tol_loudness_lu")
        if not pid or pitch <= 0 or rate <= 0 \
                or min(tol_p, tol_r, tol_l) < 0:
            raise ValueError(
                "profile needs id, pitch/rate "
                "> 0, tolerances >= 0")
        counts[pid] = counts.get(pid, 0) + 1
        rows.append({
            "id": pid,
            "label": _text(raw.get("label")),
            "language": _text(raw.get("language")),
            "target_pitch_hz": round(pitch, 6),
            "target_rate_wpm": round(rate, 6),
            "target_loudness_lufs": round(loud, 6),
            "tol_pitch_semitones": round(tol_p, 6),
            "tol_rate_pct": round(tol_r, 6),
            "tol_loudness_lu": round(tol_l, 6)})
    duplicates = sorted(k for k, v in counts.items()
                        if v > 1)
    by_id = {}
    for row in rows:
        by_id.setdefault(row["id"], row)
    return rows, duplicates, by_id


def _deviations(prof, meas):
    dev_p = dev_r = dev_l = None
    ok_p = ok_r = ok_l = None
    if prof is not None:
        if meas["pitch_hz"] is not None:
            dev_p = 12.0 * math.log2(
                meas["pitch_hz"]
                / prof["target_pitch_hz"])
            ok_p = abs(dev_p) <= \
                prof["tol_pitch_semitones"]
        if meas["rate_wpm"] is not None:
            dev_r = (meas["rate_wpm"]
                     / prof["target_rate_wpm"]
                     - 1.0) * 100.0
            ok_r = abs(dev_r) <= prof["tol_rate_pct"]
        if meas["loudness_lufs"] is not None:
            dev_l = (meas["loudness_lufs"]
                     - prof["target_loudness_lufs"])
            ok_l = abs(dev_l) <= prof["tol_loudness_lu"]
    return dev_p, dev_r, dev_l, ok_p, ok_r, ok_l


def _parse_lines(lines, duration, by_profile):
    rows, counts = [], {}
    for raw in lines:
        if not isinstance(raw, dict):
            raise ValueError("line must be a dict")
        lid = _text(raw.get("id"))
        start = _num(raw.get("start_s"), "start_s")
        end = _num(raw.get("end_s"), "end_s")
        if not lid or end <= start or start < 0:
            raise ValueError(
                "line needs id and 0 <= start < end")
        meas = {}
        for key in ("pitch_hz", "rate_wpm",
                    "loudness_lufs"):
            value = raw.get(key)
            meas[key] = None if value is None else \
                _num(value, key)
        if (meas["pitch_hz"] is not None
                and meas["pitch_hz"] <= 0) \
                or (meas["rate_wpm"] is not None
                    and meas["rate_wpm"] <= 0):
            raise ValueError("pitch_hz/rate_wpm > 0")
        counts[lid] = counts.get(lid, 0) + 1
        pid = _text(raw.get("profile"))
        prof = by_profile.get(pid)
        dev_p, dev_r, dev_l, ok_p, ok_r, ok_l = \
            _deviations(prof, meas)
        checks = [v for v in (ok_p, ok_r, ok_l)
                  if v is not None]
        rows.append({
            "id": lid,
            "label": _text(raw.get("label")),
            "text": _text(raw.get("text")),
            "profile": pid,
            "language": _text(raw.get("language")),
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "span_s": round(end - start, 6),
            "pitch_hz": meas["pitch_hz"],
            "rate_wpm": meas["rate_wpm"],
            "loudness_lufs": meas["loudness_lufs"],
            "pitch_dev_semitones": None if dev_p is None
            else round(dev_p, 6),
            "rate_dev_pct": None if dev_r is None
            else round(dev_r, 6),
            "loudness_dev_lu": None if dev_l is None
            else round(dev_l, 6),
            "pitch_ok": ok_p, "rate_ok": ok_r,
            "loudness_ok": ok_l,
            "in_tolerance": bool(checks) and all(checks)
            and len(checks) == 3,
            "missing_measure": len(checks) < 3
            if prof is not None else any(
                v is None for v in meas.values()),
            "outside": bool(end > duration)})
    duplicates = sorted(k for k, v in counts.items()
                        if v > 1)
    return rows, duplicates


def _summaries(profiles, lines, duration,
               max_pitch_drift, max_rate_drift_pct):
    summaries = []
    for prof in profiles:
        mine = [r for r in lines
                if r["profile"] == prof["id"]]
        span = sum(r["span_s"] for r in mine)
        checks = [r[k] for r in mine for k in
                  ("pitch_ok", "rate_ok", "loudness_ok")
                  if r[k] is not None]
        halves = []
        for lo, hi in ((0.0, duration / 2.0),
                       (duration / 2.0, duration)):
            part = [r for r in mine
                    if lo <= r["start_s"] < hi]
            halves.append((
                _mean([r["pitch_hz"] for r in part
                       if r["pitch_hz"] is not None]),
                _mean([r["rate_wpm"] for r in part
                       if r["rate_wpm"] is not None])))
        (p1, r1), (p2, r2) = halves
        drift_p = None if not p1 or not p2 else \
            12.0 * math.log2(p2 / p1)
        drift_r = None if not r1 or not r2 else \
            (r2 / r1 - 1.0) * 100.0
        mean_p = _mean([r["pitch_hz"] for r in mine
                        if r["pitch_hz"] is not None])
        mean_r = _mean([r["rate_wpm"] for r in mine
                        if r["rate_wpm"] is not None])
        summaries.append({
            "id": prof["id"], "lines": len(mine),
            "span_s": round(span, 6),
            "share": round(span / duration, 6),
            "consistency": round(
                sum(1 for v in checks if v)
                / len(checks), 6)
            if checks else None,
            "lines_in_tolerance": sum(
                1 for r in mine if r["in_tolerance"]),
            "mean_pitch_hz": None if mean_p is None
            else round(mean_p, 6),
            "mean_rate_wpm": None if mean_r is None
            else round(mean_r, 6),
            "pitch_drift_semitones":
                None if drift_p is None
                else round(drift_p, 6),
            "rate_drift_pct": None if drift_r is None
            else round(drift_r, 6),
            "drift_over": bool(
                (drift_p is not None
                 and abs(drift_p) > max_pitch_drift)
                or (drift_r is not None
                    and abs(drift_r)
                    > max_rate_drift_pct))})
    return summaries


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
    return rows, covered, fast


def voiceprof_compile(title, profiles, lines,
                      duration_s, captions=None,
                      max_switches=4,
                      max_pitch_drift=1.0,
                      max_rate_drift_pct=10.0):
    """Compile declared voice profiles (target pitch,
    rate, loudness, language, tolerances) and
    measured per-line voice stats: per-line
    deviations, tolerance hits, per-profile
    consistency, first/second-half drift, switches
    and dominant share are measured. Unknown
    profiles, missing measures and outside spans
    are recorded for the gate to block, never
    silently dropped. Structural problems raise."""
    title = _text(title)
    if not title:
        raise ValueError("voiceprof title required")
    duration = _num(duration_s, "duration_s")
    max_pitch_drift = _num(max_pitch_drift,
                           "max_pitch_drift")
    max_rate_drift_pct = _num(max_rate_drift_pct,
                              "max_rate_drift_pct")
    if duration <= 0 or max_pitch_drift < 0 \
            or max_rate_drift_pct < 0:
        raise ValueError("duration > 0, drift caps >= 0")
    if not isinstance(max_switches, int) \
            or isinstance(max_switches, bool) \
            or not 0 <= max_switches <= 65536:
        raise ValueError("max_switches 0..65536")
    profiles = _check_list("profiles", profiles)
    lines = _check_list("lines", lines)
    captions = _check_list("captions", captions)
    profile_rows, dup_profiles, by_profile = \
        _parse_profiles(profiles)
    line_rows, dup_lines = _parse_lines(
        lines, duration, by_profile)
    summaries = _summaries(
        profile_rows, line_rows, duration,
        max_pitch_drift, max_rate_drift_pct)
    switches = sum(
        1 for a, b in zip(line_rows, line_rows[1:])
        if a["profile"] and b["profile"]
        and a["profile"] != b["profile"])
    dominant = max(summaries, key=lambda s: s["share"],
                   default=None)
    caption_rows, covered, fast_captions = \
        _parse_captions(captions, duration)
    starts = [r["start_s"] for r in line_rows]
    overlaps = [[a["id"], b["id"]]
                for i, a in enumerate(line_rows)
                for b in line_rows[i + 1:]
                if a["start_s"] < b["end_s"]
                and b["start_s"] < a["end_s"]]

    def abs_mean(key):
        vals = [abs(r[key]) for r in line_rows
                if r[key] is not None]
        return round(sum(vals) / len(vals), 6) \
            if vals else None

    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "max_switches": max_switches,
        "max_pitch_drift": round(max_pitch_drift, 6),
        "max_rate_drift_pct": round(
            max_rate_drift_pct, 6),
        "profiles": profile_rows, "lines": line_rows,
        "captions": caption_rows,
        "profile_summaries": summaries,
        "stats": {
            "profiles": len(profile_rows),
            "lines": len(line_rows),
            "captions": len(caption_rows),
            "languages": sorted({p["language"]
                                 for p in profile_rows
                                 if p["language"]}),
            "unknown_profile": [
                r["id"] for r in line_rows
                if r["profile"] not in by_profile],
            "unprofiled": [r["id"] for r in line_rows
                           if not r["profile"]],
            "duplicate_profiles": dup_profiles,
            "duplicate_lines": dup_lines,
            "outside_lines": [r["id"] for r in line_rows
                              if r["outside"]],
            "unlabelled_profiles": [
                p["id"] for p in profile_rows
                if not p["label"]],
            "unlabelled_lines": [r["id"]
                                 for r in line_rows
                                 if not r["label"]],
            "empty_text": [r["id"] for r in line_rows
                           if not r["text"]],
            "missing_measure": [r["id"]
                                for r in line_rows
                                if r["missing_measure"]],
            "out_of_tolerance": [
                r["id"] for r in line_rows
                if r["profile"] in by_profile
                and not r["missing_measure"]
                and not r["in_tolerance"]],
            "pitch_out": [r["id"] for r in line_rows
                          if r["pitch_ok"] is False],
            "rate_out": [r["id"] for r in line_rows
                         if r["rate_ok"] is False],
            "loudness_out": [r["id"] for r in line_rows
                             if r["loudness_ok"]
                             is False],
            "language_mismatch": [
                r["id"] for r in line_rows
                if r["language"]
                and r["profile"] in by_profile
                and by_profile[r["profile"]]["language"]
                and r["language"]
                != by_profile[r["profile"]]["language"]],
            "unused_profiles": [s["id"]
                                for s in summaries
                                if not s["lines"]],
            "drift_profiles": [s["id"] for s in summaries
                               if s["drift_over"]],
            "switches": switches,
            "dominant_profile": None if dominant is None
            else dominant["id"],
            "dominant_share": 0.0 if dominant is None
            else dominant["share"],
            "min_consistency": min(
                [s["consistency"] for s in summaries
                 if s["consistency"] is not None]
                or [None]),
            "mean_abs_pitch_dev": abs_mean(
                "pitch_dev_semitones"),
            "mean_abs_rate_dev": abs_mean("rate_dev_pct"),
            "mean_abs_loudness_dev": abs_mean(
                "loudness_dev_lu"),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "overlaps": overlaps,
            "out_of_order": sum(
                1 for a, b in zip(starts, starts[1:])
                if b < a),
            "duplicate_starts": len(starts)
            - len(set(starts)),
            "no_profiles": not profile_rows,
            "no_lines": not line_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def voiceprof_at(title, profiles, lines, duration_s,
                 time_s, **kwargs):
    """Measured line at one time (or None in a gap);
    out-of-range refused."""
    req = voiceprof_compile(title, profiles, lines,
                            duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for row in req["lines"]:
        if row["start_s"] <= t < row["end_s"]:
            active = row
            break
    return {"t": round(t, 6),
            "line": None if active is None
            else active["id"],
            "profile": None if active is None
            else active["profile"],
            "text": None if active is None
            else active["text"],
            "pitch_dev_semitones": None if active is None
            else active["pitch_dev_semitones"],
            "in_tolerance": None if active is None
            else active["in_tolerance"]}


def voiceprof_chapters_text(title, profiles, lines,
                            duration_s, **kwargs):
    """One chapter line per measured line."""
    req = voiceprof_compile(title, profiles, lines,
                            duration_s, **kwargs)
    rows = ["line %.3f..%.3f %s [%s] pitch-dev %s "
            "rate-dev %s loud-dev %s %s"
            % (r["start_s"], r["end_s"], r["id"],
               r["profile"], r["pitch_dev_semitones"],
               r["rate_dev_pct"], r["loudness_dev_lu"],
               r["text"]) for r in req["lines"]]
    return "\n".join(rows) + ("\n" if rows else "")


def voiceprof_manifest_text(title, profiles, lines,
                            duration_s, **kwargs):
    """Voice-profile consistency manifest."""
    req = voiceprof_compile(title, profiles, lines,
                            duration_s, **kwargs)
    st = req["stats"]
    rows = ["# voiceprof %s %.3fs %d profiles %d lines "
            "switches %d dominant %s %.0f%% "
            "min-consistency %s captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["profiles"], st["lines"],
               st["switches"], st["dominant_profile"],
               100 * st["dominant_share"],
               st["min_consistency"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for p, s in zip(req["profiles"],
                    req["profile_summaries"]):
        rows.append(
            "profile %s %s lang %s target %.1fHz "
            "%.1fwpm %.1fLUFS lines %d share %.2f "
            "consistency %s drift pitch %s rate %s"
            % (p["id"], p["label"], p["language"],
               p["target_pitch_hz"],
               p["target_rate_wpm"],
               p["target_loudness_lufs"], s["lines"],
               s["share"], s["consistency"],
               s["pitch_drift_semitones"],
               s["rate_drift_pct"]))
    for r in req["lines"]:
        rows.append(
            "line %s [%s] %.3f..%.3f pitch %s dev %s "
            "rate %s dev %s loud %s dev %s "
            "in-tolerance %s %s"
            % (r["id"], r["profile"], r["start_s"],
               r["end_s"], r["pitch_hz"],
               r["pitch_dev_semitones"], r["rate_wpm"],
               r["rate_dev_pct"], r["loudness_lufs"],
               r["loudness_dev_lu"], r["in_tolerance"],
               r["text"]))
    for cap in req["captions"]:
        rows.append("caption %.3f..%.3f %s"
                    % (cap["start_s"], cap["end_s"],
                       cap["text"]))
    rows.append("out-of-tolerance %s drift %s "
                "unknown-profile %s missing %s"
                % (st["out_of_tolerance"],
                   st["drift_profiles"],
                   st["unknown_profile"],
                   st["missing_measure"]))
    return "\n".join(rows) + "\n"


def voiceprof_png_bytes(title, profiles, lines,
                        duration_s, **kwargs):
    """Contact sheet: profile/line/deviation/caption."""
    from PIL import Image, ImageDraw
    req = voiceprof_compile(title, profiles, lines,
                            duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "voiceprof %s: %d profiles %d lines "
              "switches %d dominant %s %.0f%%"
              % (req["title"], st["profiles"],
                 st["lines"], st["switches"],
                 st["dominant_profile"],
                 100 * st["dominant_share"]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 130 + t / total * 920

    for name, y in (("profile", 70), ("line", 170),
                    ("deviation", 270), ("caption", 370)):
        draw.text((30, y + 8), name,
                  fill=(180, 180, 195))
        draw.line([130, y + 18, 1050, y + 18],
                  fill=(70, 76, 96))
    summaries = {s["id"]: s
                 for s in req["profile_summaries"]}
    for i, p in enumerate(req["profiles"]):
        s = summaries[p["id"]]
        x = 130 + i * 300
        draw.rectangle([x, 70, x + 280, 116],
                       outline=(95, 209, 201), width=2)
        draw.text((x + 4, 74),
                  "%s %s %s" % (p["id"], p["label"][:12],
                                 p["language"]),
                  fill=(180, 240, 230))
        draw.text((x + 4, 90),
                  "%.0fHz %.0fwpm %.0fLUFS cons %s"
                  % (p["target_pitch_hz"],
                     p["target_rate_wpm"],
                     p["target_loudness_lufs"],
                     s["consistency"]),
                  fill=(160, 220, 210))
    for r in req["lines"]:
        colour = (240, 140, 140) \
            if not r["in_tolerance"] \
            else (120, 220, 140)
        draw.rectangle([x_of(r["start_s"]), 170,
                        x_of(r["end_s"]), 216],
                       outline=(150, 190, 255), width=2)
        draw.text((x_of(r["start_s"]) + 4, 174),
                  "%s [%s]" % (r["id"], r["profile"]),
                  fill=(190, 215, 255))
        draw.text((x_of(r["start_s"]) + 4, 190),
                  r["text"][:30],
                  fill=(170, 195, 240))
        draw.rectangle([x_of(r["start_s"]), 270,
                        x_of(r["end_s"]), 316],
                       outline=colour, width=2)
        draw.text((x_of(r["start_s"]) + 4, 274),
                  "pitch dev %s st"
                  % (r["pitch_dev_semitones"],),
                  fill=(200, 245, 210))
        draw.text((x_of(r["start_s"]) + 4, 290),
                  "rate dev %s%% loud %s LU"
                  % (r["rate_dev_pct"],
                     r["loudness_dev_lu"]),
                  fill=(180, 230, 195))
    for cap in req["captions"]:
        draw.rectangle([x_of(cap["start_s"]), 370,
                        x_of(cap["end_s"]), 400],
                       outline=(200, 120, 220), width=1)
        draw.text((x_of(cap["start_s"]) + 4, 378),
                  cap["text"][:28],
                  fill=(225, 190, 245))
    notes = [
        "min consistency %s mean |dev| pitch %s st "
        "rate %s%% loud %s LU captions %.0f%%"
        % (st["min_consistency"],
           st["mean_abs_pitch_dev"],
           st["mean_abs_rate_dev"],
           st["mean_abs_loudness_dev"],
           100 * st["caption_coverage"]),
        "switches %d dominant %s share %.2f "
        "languages %s"
        % (st["switches"], st["dominant_profile"],
           st["dominant_share"], st["languages"]),
        "out-of-tolerance %s drift %s unknown %s"
        % (st["out_of_tolerance"] or "none",
           st["drift_profiles"] or "none",
           st["unknown_profile"] or "none"),
        "rows = profile / line / deviation / caption; "
        "red deviation = out of tolerance",
        "voiceprof sha %s" % req["sha256"][:16]]
    y = 450
    for note in notes:
        draw.text((90, y), note, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def voiceprof_svg_text(title, profiles, lines,
                       duration_s, **kwargs):
    """Voice-profile timeline as SVG."""
    req = voiceprof_compile(title, profiles, lines,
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
             'font-size="16">voiceprof %s: %d '
             'profiles, %d lines, switches %d</text>'
             % (req["title"], st["profiles"],
                st["lines"], st["switches"])]
    summaries = {s["id"]: s
                 for s in req["profile_summaries"]}
    for i, p in enumerate(req["profiles"]):
        parts.append(
            '<rect x="%.1f" y="60" width="280" '
            'height="44" fill="none" '
            'stroke="#5fd1c9"/><text x="%.1f" '
            'y="86" fill="#b4f0e6" font-size="11">'
            '%s %s cons %s</text>'
            % (40 + i * 300, 44 + i * 300, p["id"],
               p["label"][:18],
               summaries[p["id"]]["consistency"]))
    for r in req["lines"]:
        parts.append(
            '<rect x="%.1f" y="140" width="%.1f" '
            'height="44" fill="none" '
            'stroke="#96beff"/>'
            '<text x="%.1f" y="166" fill="#c3d9ff" '
            'font-size="11">%s [%s]</text>'
            '<rect x="%.1f" y="230" width="%.1f" '
            'height="44" fill="none" '
            'stroke="#78dc8c"/>'
            '<text x="%.1f" y="256" fill="#c8f5d2" '
            'font-size="11">%s pitch dev %s</text>'
            % (x_of(r["start_s"]),
               x_of(r["end_s"]) - x_of(r["start_s"]),
               x_of(r["start_s"]) + 4, r["id"],
               r["profile"],
               x_of(r["start_s"]),
               x_of(r["end_s"]) - x_of(r["start_s"]),
               x_of(r["start_s"]) + 4, r["id"],
               r["pitch_dev_semitones"]))
    for cap in req["captions"]:
        parts.append(
            '<rect x="%.1f" y="310" width="%.1f" '
            'height="28" fill="#c878dc"/>'
            '<text x="%.1f" y="328" fill="#142018" '
            'font-size="11">%s</text>'
            % (x_of(cap["start_s"]),
               x_of(cap["end_s"]) - x_of(cap["start_s"]),
               x_of(cap["start_s"]) + 4,
               cap["text"][:26]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">voiceprof %s: dominant %s '
        '%.0f%%, min consistency %s, captions '
        '%.0f%%</text>'
        % (req["title"], st["dominant_profile"],
           100 * st["dominant_share"],
           st["min_consistency"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "max_switches": d.get("max_switches", 4),
            "max_pitch_drift":
                d.get("max_pitch_drift", 1.0),
            "max_rate_drift_pct":
                d.get("max_rate_drift_pct", 10.0)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not _text(board.get("name")):
        add("voiceprof-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = _text(d.get("licence")).lower()
    if licence != "contract-only":
        add("voiceprof-licence", "error",
            "licence %r is not contract-only "
            "(s1dashu/animated-voiceover licence "
            "unverified; host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = voiceprof_compile(
            d.get("title"), d.get("profiles"),
            d.get("lines"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("voiceprof-invalid-input", "error",
            str(exc),
            "declare profiles/lines the compiler "
            "can hold", "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"profiles": st["profiles"],
                 "lines": st["lines"],
                 "switches": st["switches"],
                 "dominant_share":
                     st["dominant_share"],
                 "min_consistency":
                     st["min_consistency"],
                 "sha256": proof["sha256"]}
        if st["no_profiles"]:
            add("voiceprof-no-profiles", "error",
                "no voice profiles declared",
                "declare the narrator profiles",
                "tracked")
        if st["no_lines"]:
            add("voiceprof-no-lines", "error",
                "no measured lines declared",
                "declare the measured lines", "tracked")
        if st["duplicate_profiles"] \
                or st["duplicate_lines"]:
            add("voiceprof-duplicate-id", "error",
                "duplicate id(s) profiles %s lines %s"
                % (st["duplicate_profiles"],
                   st["duplicate_lines"]),
                "one id per profile and line", "tracked")
        if st["unknown_profile"]:
            add("voiceprof-unknown-profile", "error",
                "line(s) %s name an unknown or empty "
                "profile (unprofiled %s)"
                % (st["unknown_profile"],
                   st["unprofiled"]),
                "assign lines to declared profiles",
                "tracked")
        if st["outside_lines"]:
            add("voiceprof-outside", "error",
                "line(s) %s outside the timeline"
                % (st["outside_lines"],),
                "keep spans inside the duration",
                "tracked")
        if st["missing_measure"]:
            add("voiceprof-missing-measure", "error",
                "line(s) %s lack measured pitch, rate "
                "or loudness" % (st["missing_measure"],),
                "measure every line's voice stats",
                "measured")
        if st["caption_coverage"] < 0.5:
            add("voiceprof-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled_profiles"] \
                or st["unlabelled_lines"]:
            add("voiceprof-unlabelled", "warning",
                "unlabelled profile(s) %s line(s) %s"
                % (st["unlabelled_profiles"],
                   st["unlabelled_lines"]),
                "label every profile and line",
                "tracked")
        if st["empty_text"]:
            add("voiceprof-empty-text", "warning",
                "line(s) %s have empty text"
                % (st["empty_text"],),
                "write every narration line", "measured")
        if st["out_of_tolerance"]:
            add("voiceprof-out-of-tolerance", "warning",
                "line(s) %s outside profile tolerance "
                "(pitch %s rate %s loudness %s)"
                % (st["out_of_tolerance"],
                   st["pitch_out"], st["rate_out"],
                   st["loudness_out"]),
                "re-voice toward the profile target or "
                "widen tolerance", "consistent")
        if st["drift_profiles"]:
            add("voiceprof-drift", "warning",
                "profile(s) %s drift between film "
                "halves past %.2f semitones / %.0f%% "
                "rate"
                % (st["drift_profiles"],
                   proof["max_pitch_drift"],
                   proof["max_rate_drift_pct"]),
                "hold one voice across the film",
                "stable")
        if st["switches"] > proof["max_switches"]:
            add("voiceprof-profile-switch-many",
                "warning",
                "%d profile switches over cap %d"
                % (st["switches"],
                   proof["max_switches"]),
                "group lines by narrator", "stable")
        if st["language_mismatch"]:
            add("voiceprof-language-mismatch", "warning",
                "line(s) %s language differs from "
                "their profile"
                % (st["language_mismatch"],),
                "match line language to profile",
                "consistent")
        if st["unused_profiles"]:
            add("voiceprof-unused-profile", "warning",
                "profile(s) %s have no lines"
                % (st["unused_profiles"],),
                "use or drop declared profiles",
                "tracked")
        if st["overlaps"]:
            add("voiceprof-overlap", "warning",
                "overlapping line pair(s) %s"
                % (st["overlaps"],),
                "separate overlapping lines", "tracked")
        if st["fast_captions"]:
            add("voiceprof-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("voiceprof-out-of-order", "warning",
                "%d line(s) out of time order"
                % st["out_of_order"],
                "sort the line list", "tracked")
        if st["duplicate_starts"]:
            add("voiceprof-duplicate-start", "warning",
                "%d duplicate line start(s)"
                % st["duplicate_starts"],
                "one line per start", "tracked")
        if complete:
            if rendered != proof:
                add("voiceprof-rendered-mismatch",
                    "error",
                    "rendered voiceprof compile differs "
                    "from voiceprof_compile output",
                    "ship voiceprof_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in VOICEPROF_STATUSES:
        add("voiceprof-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("voiceprof-output-failed", "error",
            "voiceprof marked failed",
            "recompile the profiles; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "voiceprof", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "voiceprof",
        ("board", "licence", "title", "profiles",
         "lines", "duration_s"),
        _compile_kwargs)


def voiceprof_plan(d):
    """Plan the voiceprof gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "profiles", "lines", "duration_s", "captions",
    "max_switches", "max_pitch_drift",
    "max_rate_drift_pct",
    "rendered": <voiceprof_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("voiceprof", _normalise,
                      _evaluate, d)


def voiceprof_check(plan):
    """Validate a :func:`voiceprof_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("voiceprof", "a", _evaluate,
                       voiceprof_coverage, plan)


def voiceprof_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(voiceprof_check,
                        voiceprof_text, plan)


def voiceprof_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("voiceprof", voiceprof_check,
                      plan)


def voiceprof_coverage():
    """The seven voiceprof guarantees, all enforced,
    plus honest pipeline coverage: this module
    checks declared voice profiles against measured
    per-line pitch/rate/loudness itself; the
    animated-voiceover host (licence unverified,
    contract only) and any TTS synthesis or audio
    analysis stay outside."""
    return _gate_coverage(VOICEPROF_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered",
         "profiles/lines declared"),
        ("measured", "covered",
         "pitch/rate/loudness deviations"),
        ("consistent", "covered",
         "tolerances, consistency score"),
        ("stable", "covered",
         "half drift, switches, dominant"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    profiles, lines, duration_s} فيُجمَّع البناء
    هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "voiceprof needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("profiles") is None \
                or bundle.get("lines") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "voiceprof needs rendered, or title+"
                "profiles+lines+duration_s")
        bundle["rendered"] = voiceprof_compile(
            bundle["title"], bundle["profiles"],
            bundle["lines"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = voiceprof_report(voiceprof_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة اتساق ملفات الصوت: ملفات صوت معلنة "
        "لكل راوٍ بهدف حدة وسرعة كلام وعلو ولغة "
        "وسماحيات وسطور مقاسة، وانحراف كل سطر عن "
        "هدف ملفه بأنصاف النغمات والنسبة ووحدات "
        "LU واتساق كل ملف وانجراف النصفين "
        "والتبديلات وحصة المهيمن تُقاس، والمجهول "
        "ملفه وخارج الخط وناقص القياس يحظرون، "
        "وخارج السماحية والانجراف يحذّران، وتغطية "
        "التعليقات تُقاس، وورقة PNG وخريطة SVG "
        "وفصول وبيان قبل الشحن (voiceprof voice "
        "profile pitch rate loudness tolerance "
        "consistency drift switches dominant)",
        "board{name}, licence, title, profiles, "
        "lines, duration_s, captions?, "
        "max_switches?, max_pitch_drift?, "
        "max_rate_drift_pct?, rendered? | "
        "title+profiles+lines+duration_s, accepted?"),
}
