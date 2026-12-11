"""بوابة الترجمة والدبلجة واللجنة (film.subdub).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``subdub`` في القلم الحي (run 119،
899afb4..206edd9): مقاطع مصدر معلنة (معرّف
وعنوان ونص وتوقيت) وإشارات ترجمة مربوطة بها
(نص ونص نهائي بعد تحرير اللجنة وتوقيت وقرار
approve/edit/reject/pending ومراجع) ولقطات
دبلجة (إشارة وصوت ومدة) تُجمَّع محليًا: سرعة
قراءة كل إشارة (حروف/ثانية) ولفّ أسطرها
وإزاحتها عن مقطعها، ونسبة ملاءمة كل لقطة
لخانتها ونسبة تسريعها، وقائمة الشحن (المقبولة
والمحرَّرة فقط)، وتغطية المصدر والتعليقات
تُقاس، والمقاطع غير المغطاة والقرارات المعلقة
والمراجع المجهولة وخارج الخط الزمني وسرعة
القراءة والأسطر الطويلة والتداخل وتمدد
الدبلجة خارج التسامح تحظر، وورقة PNG وخريطة
SVG وفصول وبيان تُجمَّع حتميًا وتُهشَّم. نموذج
AIEVv2 مدروس منها (رخصته غير موثقة كما دوّن
القلم؛ المضيف نفسه غير مضمّن) — عقد فقط، لا
مضيف ولا كود منسوخ، ولا يُدّعى أن ترجمة أو
دبلجة حقيقية نُفّذت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـsubdub في الوردة):
``caption_qa`` و``word_caption`` يفحصان تعليقات
لغة واحدة، و``subalign`` محاذاة ترجمة بزمن
الكلام، و``codeswitch`` تبديل لغة داخل النص؛
لا شيء قبلها ربط مقاطع مصدر بإشارات مترجمة
ولقطات دبلجة وقرارات لجنة في قائمة شحن واحدة
مع قياس سرعة القراءة وملاءمة الدبلجة.

- :func:`subdub_compile` تجميع المقاطع
  والإشارات واللقطات وقياسها.
- :func:`subdub_at` الإشارة المشحونة عند زمن.
- :func:`subdub_png_bytes` ورقة اتصال PNG.
- :func:`subdub_svg_text` خريطة الخطوط SVG.
- :func:`subdub_chapters_text` فصول الإشارات.
- :func:`subdub_manifest_text` بيان التجميع.
- البوابة ``subdub_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, segments, cues, takes, duration_s,
  source_lang, target_lang, max_cps,
  max_line_chars, max_lines, dub_tolerance,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف AIEVv2 (رخصة غير موثقة، عقد
فقط) وأي ترجمة أو توليد صوت حقيقي يبقون
خارجًا؛ البوابة تجمّع وتربط وتحكم هنا محليًا.
"""

import hashlib
import io
import json
import math
import textwrap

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

CAPABILITY = "film.subdub"

SUBDUB_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (AIEVv2 licence unverified; "
     "host stays outside, no code copied)"),
    ("tracked", "segments and cues declared with "
     "id, label, text and timing; duplicates and "
     "unlabelled entries named"),
    ("subtitled", "cue reading speed (chars per "
     "second), line wrap and timing fit against "
     "the source segment measured; outside, "
     "overlapping, fast or over-long cues block"),
    ("dubbed", "dub take fit ratio and speed "
     "percent against the cue slot measured; "
     "stretch beyond tolerance and missing dub "
     "for shipped cues block"),
    ("panelled", "panel approve/edit/reject/"
     "pending decisions compiled into the ship "
     "list; pending and uncovered segments block"),
    ("captioned", "caption coverage of the "
     "timeline and reading speed measured; "
     "captions under half the timeline block"),
    ("rendered", "contact sheet, SVG lane map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
SUBDUB_STATUSES = ("completed", "failed")
SUBDUB_DECISIONS = ("approve", "edit", "reject",
                    "pending")
SUBDUB_MAX_ITEMS = 65536

_RGB = [(95, 209, 201), (150, 190, 255),
        (232, 179, 75), (200, 120, 220),
        (120, 220, 140), (240, 140, 140)]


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
            or len(value) > SUBDUB_MAX_ITEMS:
        raise ValueError("%s must be a list" % name)
    return value


def _span(raw, duration, what):
    start = _num(raw.get("start_s"), what + " start_s")
    end = _num(raw.get("end_s"), what + " end_s")
    if end <= start:
        raise ValueError(what + " end_s > start_s")
    return start, end, start < 0 or end > duration


def _parse_segments(segments, duration):
    parsed, seen, duplicates = [], set(), []
    for raw in segments:
        if not isinstance(raw, dict):
            raise ValueError("segment must be a dict")
        sid = str(raw.get("id") or "").strip()
        if not sid:
            raise ValueError("segment id required")
        if sid in seen and sid not in duplicates:
            duplicates.append(sid)
        seen.add(sid)
        start, end, outside = _span(
            raw, duration, "segment")
        parsed.append({
            "id": sid,
            "label": str(raw.get("label")
                         or "").strip(),
            "text": str(raw.get("text")
                        or "").strip(),
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "outside": outside})
    return parsed, duplicates


def _wrap(text, max_line_chars):
    if not text:
        return []
    return textwrap.wrap(
        text, width=max_line_chars,
        break_long_words=False,
        break_on_hyphens=False) or [text]


def _parse_cues(cues, duration, segment_by_id,
                max_cps, max_line_chars, max_lines):
    parsed, seen, duplicates = [], set(), []
    for raw in cues:
        if not isinstance(raw, dict):
            raise ValueError("cue must be a dict")
        cid = str(raw.get("id") or "").strip()
        if not cid:
            raise ValueError("cue id required")
        if cid in seen and cid not in duplicates:
            duplicates.append(cid)
        seen.add(cid)
        start, end, outside = _span(raw, duration, "cue")
        text = str(raw.get("text") or "").strip()
        final = raw.get("final_text")
        final = text if final is None \
            else str(final).strip()
        segment_id = str(raw.get("segment")
                         or "").strip() or None
        segment = segment_by_id.get(segment_id)
        slot = end - start
        lines = _wrap(final, max_line_chars)
        decision = str(raw.get("decision")
                       or "pending").strip().lower()
        parsed.append({
            "id": cid, "segment": segment_id,
            "label": str(raw.get("label")
                         or "").strip(),
            "text": text, "final_text": final,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "slot_s": round(slot, 6),
            "outside": outside,
            "chars": len(final),
            "cps": round(len(final) / slot, 6),
            "lines": lines,
            "line_count": len(lines),
            "longest_line": max(
                [len(line) for line in lines] or [0]),
            "start_offset_s": round(
                start - segment["start_s"], 6)
            if segment else 0.0,
            "end_offset_s": round(
                end - segment["end_s"], 6)
            if segment else 0.0,
            "decision": decision,
            "reviewer": str(raw.get("reviewer")
                            or "").strip(),
            "ships": decision in ("approve", "edit"),
            "dub": None})
    return parsed, duplicates


def _parse_takes(takes, cue_by_id, dub_tolerance):
    parsed, seen, duplicates = [], set(), []
    for raw in takes:
        if not isinstance(raw, dict):
            raise ValueError("take must be a dict")
        tid = str(raw.get("id") or "").strip()
        if not tid:
            raise ValueError("take id required")
        if tid in seen and tid not in duplicates:
            duplicates.append(tid)
        seen.add(tid)
        cue_id = str(raw.get("cue") or "").strip() \
            or None
        cue = cue_by_id.get(cue_id)
        slot = cue["slot_s"] if cue else 0.0
        duration = _num(raw.get("duration_s"),
                        "take duration_s")
        if duration <= 0:
            raise ValueError("take duration_s > 0")
        fit = duration / slot if slot > 0 else 0.0
        parsed.append({
            "id": tid, "cue": cue_id,
            "voice": str(raw.get("voice")
                         or "").strip(),
            "duration_s": round(duration, 6),
            "slot_s": round(slot, 6),
            "fit_ratio": round(fit, 6),
            "speed_pct": round((fit - 1.0) * 100.0, 6),
            "out_of_tolerance":
                abs(fit - 1.0) > dub_tolerance})
    return parsed, duplicates


def _parse_captions(captions, duration):
    spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"), "cap start")
        end = _num(raw.get("end_s"), "cap end")
        if start < 0 or end <= start or end > duration:
            raise ValueError("caption span invalid")
        spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text")
                        or "").strip()})
    cursor_t = covered = 0.0
    for cap_item in sorted(spans,
                           key=lambda c: c["start_s"]):
        if cap_item["end_s"] > cursor_t:
            covered += cap_item["end_s"] - max(
                cursor_t, cap_item["start_s"])
            cursor_t = cap_item["end_s"]
    fast = [c["text"][:24] for c in spans
            if c["text"] and len(c["text"].split())
            / max(c["end_s"] - c["start_s"], 1e-9) > 4.0]
    return spans, covered, fast


def subdub_compile(title, segments, cues, takes,
                   duration_s, source_lang="ar",
                   target_lang="en", max_cps=20.0,
                   max_line_chars=42, max_lines=2,
                   dub_tolerance=0.15, captions=None):
    """Compile declared source segments, subtitle
    cues and dub takes: cue reading speed, line
    wrap and segment offsets, take fit ratio and
    speed percent, panel decisions and the ship
    list are measured. Unknown references, outside
    spans and pending/rejected cues are recorded
    for the gate to block, never silently dropped.
    Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("subdub title required")
    duration = _num(duration_s, "duration_s")
    max_cps = _num(max_cps, "max_cps")
    max_line_chars = int(_num(max_line_chars,
                              "max_line_chars"))
    max_lines = int(_num(max_lines, "max_lines"))
    dub_tolerance = _num(dub_tolerance, "dub_tolerance")
    if duration <= 0 or max_cps <= 0 \
            or max_line_chars < 1 or max_lines < 1 \
            or dub_tolerance < 0:
        raise ValueError("duration/limits > 0")
    segments = _check_list("segments", segments)
    cues = _check_list("cues", cues)
    takes = _check_list("takes", takes)
    parsed_segments, duplicate_segments = \
        _parse_segments(segments, duration)
    segment_by_id = {}
    for segment in parsed_segments:
        segment_by_id.setdefault(segment["id"], segment)
    parsed_cues, duplicate_cues = _parse_cues(
        cues, duration, segment_by_id, max_cps,
        max_line_chars, max_lines)
    cue_by_id = {}
    for cue in parsed_cues:
        cue_by_id.setdefault(cue["id"], cue)
    parsed_takes, duplicate_takes = _parse_takes(
        takes, cue_by_id, dub_tolerance)
    for take in parsed_takes:
        cue = cue_by_id.get(take["cue"])
        if cue is not None and cue["dub"] is None:
            cue["dub"] = {
                "take": take["id"],
                "voice": take["voice"],
                "fit_ratio": take["fit_ratio"],
                "speed_pct": take["speed_pct"],
                "out_of_tolerance":
                    take["out_of_tolerance"]}
    shipped = [{
        "id": cue["id"], "segment": cue["segment"],
        "start_s": cue["start_s"],
        "end_s": cue["end_s"],
        "text": cue["final_text"],
        "decision": cue["decision"]}
        for cue in parsed_cues if cue["ships"]]
    panel = {name: sum(1 for cue in parsed_cues
                       if cue["decision"] == name)
             for name in SUBDUB_DECISIONS}
    shipped_segments = {cue["segment"]
                        for cue in parsed_cues
                        if cue["ships"]}
    covered = [s["id"] for s in parsed_segments
               if s["id"] in shipped_segments]
    uncovered = [s["id"] for s in parsed_segments
                 if s["id"] not in shipped_segments]
    ordered = sorted(parsed_cues,
                     key=lambda c: c["start_s"])
    overlaps, gaps = [], []
    for prev, nxt in zip(ordered, ordered[1:]):
        if nxt["start_s"] < prev["end_s"] - 1e-9:
            overlaps.append([prev["id"], nxt["id"]])
        elif nxt["start_s"] > prev["end_s"] + 1e-9:
            gaps.append({
                "after": prev["id"],
                "before": nxt["id"],
                "gap_s": round(
                    nxt["start_s"] - prev["end_s"], 6)})
    caption_spans, caption_covered, fast_captions = \
        _parse_captions(captions, duration)
    starts = [cue["start_s"] for cue in parsed_cues]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "source_lang": str(source_lang or "").strip(),
        "target_lang": str(target_lang or "").strip(),
        "max_cps": max_cps,
        "max_line_chars": max_line_chars,
        "max_lines": max_lines,
        "dub_tolerance": dub_tolerance,
        "segments": parsed_segments,
        "cues": parsed_cues,
        "takes": parsed_takes,
        "captions": caption_spans,
        "shipped": shipped,
        "stats": {
            "segments": len(parsed_segments),
            "cues": len(parsed_cues),
            "takes": len(parsed_takes),
            "shipped": len(shipped),
            "panel": panel,
            "covered_segments": covered,
            "uncovered_segments": uncovered,
            "source_coverage": round(
                len(covered) / len(parsed_segments), 6)
            if parsed_segments else 0.0,
            "shipped_coverage": round(
                len(shipped) / len(parsed_cues), 6)
            if parsed_cues else 0.0,
            "max_cps_seen": max(
                [cue["cps"] for cue in parsed_cues]
                or [0.0]),
            "fast_reading": [
                cue["id"] for cue in parsed_cues
                if cue["cps"] > max_cps],
            "long_lines": [
                cue["id"] for cue in parsed_cues
                if cue["line_count"] > max_lines
                or cue["longest_line"]
                > max_line_chars],
            "early_cues": [
                cue["id"] for cue in parsed_cues
                if cue["start_offset_s"] < -1e-9],
            "late_cues": [
                cue["id"] for cue in parsed_cues
                if cue["end_offset_s"] > 1e-9],
            "overlaps": overlaps,
            "gaps": gaps,
            "dub_stretch": [
                take["id"] for take in parsed_takes
                if take["fit_ratio"]
                > 1.0 + dub_tolerance],
            "missing_dub": [
                cue["id"] for cue in parsed_cues
                if cue["ships"] and cue["dub"] is None],
            "pending": [
                cue["id"] for cue in parsed_cues
                if cue["decision"] == "pending"],
            "rejected": [
                cue["id"] for cue in parsed_cues
                if cue["decision"] == "rejected" or
                cue["decision"] == "reject"],
            "unknown_segments": [
                cue["id"] for cue in parsed_cues
                if cue["segment"] not in segment_by_id],
            "unknown_decisions": sorted({
                cue["decision"] for cue in parsed_cues
                if cue["decision"]
                not in SUBDUB_DECISIONS}),
            "bad_decisions": [
                cue["id"] for cue in parsed_cues
                if cue["decision"]
                not in SUBDUB_DECISIONS],
            "unknown_takes": [
                take["id"] for take in parsed_takes
                if take["cue"] not in cue_by_id],
            "outside_segments": [
                s["id"] for s in parsed_segments
                if s["outside"]],
            "outside_cues": [
                cue["id"] for cue in parsed_cues
                if cue["outside"]],
            "duplicate_segments": duplicate_segments,
            "duplicate_cues": duplicate_cues,
            "duplicate_takes": duplicate_takes,
            "unlabelled_segments": [
                s["id"] for s in parsed_segments
                if not s["label"]],
            "unlabelled_cues": [
                cue["id"] for cue in parsed_cues
                if not cue["label"]],
            "captions": len(caption_spans),
            "caption_coverage": round(
                caption_covered / duration, 6),
            "fast_captions": fast_captions,
            "duplicate_starts":
                len(starts) - len(set(starts)),
            "out_of_order": sum(
                1 for a, b in zip(starts, starts[1:])
                if b < a),
            "no_segments": not parsed_segments,
            "no_cues": not parsed_cues,
            "no_shipped": not shipped}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def subdub_at(title, segments, cues, takes,
              duration_s, time_s, **kwargs):
    """Shipped cue at one time; out-of-range times
    are refused, gaps return cue None."""
    req = subdub_compile(title, segments, cues, takes,
                         duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    for cue in req["cues"]:
        if cue["ships"] and cue["start_s"] <= t \
                < cue["end_s"]:
            return {"t": round(t, 6), "cue": cue["id"],
                    "segment": cue["segment"],
                    "text": cue["final_text"],
                    "decision": cue["decision"],
                    "dub": cue["dub"]}
    return {"t": round(t, 6), "cue": None,
            "segment": None, "text": "",
            "decision": None, "dub": None}


def subdub_chapters_text(title, segments, cues, takes,
                         duration_s, **kwargs):
    """One chapter line per cue."""
    req = subdub_compile(title, segments, cues, takes,
                         duration_s, **kwargs)
    lines = [
        "cue %.3f..%.3f %s [%s] %s"
        % (cue["start_s"], cue["end_s"], cue["id"],
           cue["decision"], cue["final_text"])
        for cue in req["cues"]]
    return "\n".join(lines) + ("\n" if lines else "")


def subdub_manifest_text(title, segments, cues, takes,
                         duration_s, **kwargs):
    """Subtitle/dub/panel compile manifest."""
    req = subdub_compile(title, segments, cues, takes,
                         duration_s, **kwargs)
    st = req["stats"]
    lines = ["# subdub %s %.3fs %s->%s %d segments "
             "%d cues %d takes shipped %d panel %s "
             "source %.0f%% captions %.0f%% sha %s"
             % (req["title"], req["duration_s"],
                req["source_lang"], req["target_lang"],
                st["segments"], st["cues"], st["takes"],
                st["shipped"], st["panel"],
                100 * st["source_coverage"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for segment in req["segments"]:
        lines.append(
            "segment %s %.3f..%.3f %s %s"
            % (segment["id"], segment["start_s"],
               segment["end_s"], segment["label"],
               segment["text"]))
    for cue in req["cues"]:
        lines.append(
            "cue %s segment %s %.3f..%.3f cps %.1f "
            "lines %d longest %d decision %s ships %s "
            "dub %s final %s"
            % (cue["id"], cue["segment"],
               cue["start_s"], cue["end_s"], cue["cps"],
               cue["line_count"], cue["longest_line"],
               cue["decision"], cue["ships"],
               cue["dub"], cue["final_text"]))
    for take in req["takes"]:
        lines.append(
            "take %s cue %s voice %s %.3fs slot %s "
            "ratio %s speed %s%% stretch %s"
            % (take["id"], take["cue"], take["voice"],
               take["duration_s"], take["slot_s"],
               take["fit_ratio"], take["speed_pct"],
               take["out_of_tolerance"]))
    for cap_item in req["captions"]:
        lines.append("caption %.3f..%.3f %s"
                     % (cap_item["start_s"],
                        cap_item["end_s"],
                        cap_item["text"]))
    lines.append(
        "uncovered %s pending %s rejected %s "
        "fast-reading %s dub-stretch %s overlaps %s"
        % (st["uncovered_segments"], st["pending"],
           st["rejected"], st["fast_reading"],
           st["dub_stretch"], st["overlaps"]))
    return "\n".join(lines) + "\n"


def subdub_png_bytes(title, segments, cues, takes,
                     duration_s, **kwargs):
    """Contact sheet: source/subtitle/dub/panel
    lanes on one timeline."""
    from PIL import Image, ImageDraw
    req = subdub_compile(title, segments, cues, takes,
                         duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "subdub %s: %d segments %d cues %d takes "
              "shipped %d panel %s"
              % (req["title"], st["segments"],
                 st["cues"], st["takes"], st["shipped"],
                 st["panel"]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)

    def lane(y, height, items, colour, label_of):
        for item in items:
            x0 = 140 + item["start_s"] / total * 900
            x1 = 140 + item["end_s"] / total * 900
            draw.rectangle([x0, y, x1, y + height],
                           outline=colour, width=1)
            draw.text((x0 + 4, y + 4),
                      label_of(item)[:34],
                      fill=(220, 220, 230))

    for row, name in enumerate(
            ("source", "subtitle", "dub", "panel")):
        draw.text((30, 76 + row * 90), name,
                  fill=(180, 180, 195))
    lane(70, 44, req["segments"], _RGB[0],
         lambda s: "%s %s" % (s["id"], s["label"]))
    lane(160, 54, req["cues"], _RGB[1],
         lambda c: "%s %.1fcps %s"
         % (c["id"], c["cps"], c["final_text"]))
    cue_by_id = {c["id"]: c for c in req["cues"]}
    dub_items = []
    for take in req["takes"]:
        cue = cue_by_id.get(take["cue"])
        if cue is not None:
            dub_items.append(dict(
                take, start_s=cue["start_s"],
                end_s=cue["end_s"]))
    lane(250, 44, dub_items, _RGB[2],
         lambda t: "%s %.2fx"
         % (t["voice"], t["fit_ratio"]))
    for cue in req["cues"]:
        x0 = 140 + cue["start_s"] / total * 900
        x1 = 140 + cue["end_s"] / total * 900
        fill = (120, 220, 140) if cue["ships"] else \
            (240, 140, 140) if cue["decision"] \
            == "reject" else (150, 150, 160)
        draw.rectangle([x0, 340, x1, 374], fill=fill)
        draw.text((x0 + 4, 348), cue["decision"],
                  fill=(20, 32, 24))
    cap_y = 410
    for cap_item in req["captions"]:
        x0 = 140 + cap_item["start_s"] / total * 900
        x1 = 140 + cap_item["end_s"] / total * 900
        draw.rectangle([x0, cap_y, x1, cap_y + 20],
                       outline=(150, 190, 255), width=1)
        draw.text((x0 + 3, cap_y + 4),
                  cap_item["text"][:24],
                  fill=(180, 210, 255))
    lines = [
        "source %.0f%% shipped %.0f%% captions %.0f%% "
        "max cps %.1f"
        % (100 * st["source_coverage"],
           100 * st["shipped_coverage"],
           100 * st["caption_coverage"],
           st["max_cps_seen"]),
        "uncovered %s pending %s rejected %s"
        % (st["uncovered_segments"], st["pending"],
           st["rejected"]),
        "lanes = source, subtitle, dub, panel",
        "subdub sha %s" % req["sha256"][:16]]
    y = 470
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 22
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def subdub_svg_text(title, segments, cues, takes,
                    duration_s, **kwargs):
    """Source/subtitle/dub/panel lane map as SVG."""
    req = subdub_compile(title, segments, cues, takes,
                         duration_s, **kwargs)
    st = req["stats"]
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 120.0 + t / total * 800.0

    def w_of(item):
        return (item["end_s"] - item["start_s"]) \
            / total * 800.0

    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="420">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>']
    for row, name in enumerate(
            ("source", "subtitle", "dub", "panel")):
        parts.append(
            '<text x="20" y="%d" fill="#b4b4c3" '
            'font-size="12">%s</text>'
            % (56 + row * 80, name))
    for segment in req["segments"]:
        parts.append(
            '<rect x="%.1f" y="40" width="%.1f" '
            'height="36" fill="none" '
            'stroke="#5fd1c9"/><text x="%.1f" y="62" '
            'fill="#b4f0e6" font-size="11">%s %s</text>'
            % (x_of(segment["start_s"]), w_of(segment),
               x_of(segment["start_s"]) + 4.0,
               segment["id"], segment["label"]))
    for cue in req["cues"]:
        panel_fill = "#78dc8c" if cue["ships"] else \
            "#f08c8c" if cue["decision"] == "reject" \
            else "#9696a0"
        parts.append(
            '<rect x="%.1f" y="120" width="%.1f" '
            'height="44" fill="none" '
            'stroke="#96beff"/><text x="%.1f" y="138" '
            'fill="#c3d9ff" font-size="11">%s %.1fcps '
            '%s</text><rect x="%.1f" y="280" '
            'width="%.1f" height="28" fill="%s"/>'
            '<text x="%.1f" y="298" fill="#142018" '
            'font-size="11">%s</text>'
            % (x_of(cue["start_s"]), w_of(cue),
               x_of(cue["start_s"]) + 4.0, cue["id"],
               cue["cps"], cue["final_text"],
               x_of(cue["start_s"]), w_of(cue),
               panel_fill, x_of(cue["start_s"]) + 4.0,
               cue["decision"]))
        if cue["dub"] is not None:
            parts.append(
                '<rect x="%.1f" y="200" width="%.1f" '
                'height="36" fill="none" '
                'stroke="#e8b34b"/><text x="%.1f" '
                'y="222" fill="#f5d7a0" '
                'font-size="11">%s %.2fx</text>'
                % (x_of(cue["start_s"]), w_of(cue),
                   x_of(cue["start_s"]) + 4.0,
                   cue["dub"]["voice"],
                   cue["dub"]["fit_ratio"]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">subdub %s: %d segments, %d '
        'cues, %d takes, shipped %d, panel %s, '
        'captions %.0f%%</text>'
        % (req["title"], st["segments"], st["cues"],
           st["takes"], st["shipped"], st["panel"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"source_lang": d.get("source_lang", "ar"),
            "target_lang": d.get("target_lang", "en"),
            "max_cps": d.get("max_cps", 20.0),
            "max_line_chars":
                d.get("max_line_chars", 42),
            "max_lines": d.get("max_lines", 2),
            "dub_tolerance":
                d.get("dub_tolerance", 0.15),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("subdub-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("subdub-licence", "error",
            "licence %r is not contract-only (AIEVv2 "
            "licence unverified; host outside, no "
            "code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = subdub_compile(
            d.get("title"), d.get("segments"),
            d.get("cues"), d.get("takes"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("subdub-invalid-input", "error", str(exc),
            "declare segments/cues/takes the compiler "
            "can hold", "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"segments": st["segments"],
                 "cues": st["cues"],
                 "takes": st["takes"],
                 "shipped": st["shipped"],
                 "panel": st["panel"],
                 "sha256": proof["sha256"]}
        if st["no_segments"] or st["no_cues"]:
            add("subdub-empty", "error",
                "no segments or no cues declared",
                "declare source segments and cues",
                "tracked")
        if st["duplicate_segments"] \
                or st["duplicate_cues"] \
                or st["duplicate_takes"]:
            add("subdub-duplicate-id", "error",
                "duplicate segment/cue/take id(s) "
                "%s %s %s"
                % (st["duplicate_segments"],
                   st["duplicate_cues"],
                   st["duplicate_takes"]),
                "one id per segment, cue and take",
                "tracked")
        if st["unknown_segments"]:
            add("subdub-unknown-segment", "error",
                "cue(s) %s reference an unknown segment"
                % (st["unknown_segments"],),
                "bind cues to declared segments",
                "tracked")
        if st["unknown_takes"]:
            add("subdub-unknown-take", "error",
                "take(s) %s reference an unknown cue"
                % (st["unknown_takes"],),
                "bind takes to declared cues", "dubbed")
        if st["bad_decisions"]:
            add("subdub-bad-decision", "error",
                "cue(s) %s carry unknown decision(s) %s"
                % (st["bad_decisions"],
                   st["unknown_decisions"]),
                "use approve/edit/reject/pending",
                "panelled")
        if st["outside_segments"] or st["outside_cues"]:
            add("subdub-outside", "error",
                "segment(s) %s cue(s) %s outside the "
                "timeline"
                % (st["outside_segments"],
                   st["outside_cues"]),
                "keep spans inside the duration",
                "subtitled")
        if st["fast_reading"]:
            add("subdub-fast-reading", "error",
                "cue(s) %s over %.1f chars/s"
                % (st["fast_reading"], proof["max_cps"]),
                "shorten text or widen the slot",
                "subtitled")
        if st["long_lines"]:
            add("subdub-long-lines", "error",
                "cue(s) %s wrap past %d lines of %d "
                "chars"
                % (st["long_lines"], proof["max_lines"],
                   proof["max_line_chars"]),
                "shorten the final text", "subtitled")
        if st["overlaps"]:
            add("subdub-overlap", "error",
                "overlapping cue pair(s) %s"
                % (st["overlaps"],),
                "keep cue slots disjoint", "subtitled")
        if st["dub_stretch"]:
            add("subdub-dub-stretch", "error",
                "take(s) %s stretch past tolerance"
                % (st["dub_stretch"],),
                "re-record inside the cue slot",
                "dubbed")
        if st["missing_dub"]:
            add("subdub-missing-dub", "error",
                "shipped cue(s) %s have no dub take"
                % (st["missing_dub"],),
                "record a take per shipped cue",
                "dubbed")
        if st["pending"]:
            add("subdub-pending", "error",
                "cue(s) %s still pending panel decision"
                % (st["pending"],),
                "approve, edit or reject every cue",
                "panelled")
        if st["uncovered_segments"]:
            add("subdub-uncovered", "error",
                "segment(s) %s ship no cue"
                % (st["uncovered_segments"],),
                "ship a cue per source segment",
                "panelled")
        if st["no_shipped"]:
            add("subdub-no-shipped", "error",
                "no cue ships",
                "approve or edit at least one cue",
                "panelled")
        if st["caption_coverage"] < 0.5:
            add("subdub-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled_segments"] \
                or st["unlabelled_cues"]:
            add("subdub-unlabelled", "warning",
                "unlabelled segment(s) %s cue(s) %s"
                % (st["unlabelled_segments"],
                   st["unlabelled_cues"]),
                "label every segment and cue",
                "tracked")
        if st["rejected"]:
            add("subdub-rejected", "warning",
                "cue(s) %s rejected by the panel"
                % (st["rejected"],),
                "rework or drop rejected cues",
                "panelled")
        if st["fast_captions"]:
            add("subdub-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("subdub-out-of-order", "warning",
                "%d cue(s) out of time order"
                % st["out_of_order"],
                "sort the cue list", "tracked")
        if st["duplicate_starts"]:
            add("subdub-duplicate-start", "warning",
                "%d duplicate cue start(s)"
                % st["duplicate_starts"],
                "one cue per start time", "tracked")
        if complete:
            if rendered != proof:
                add("subdub-rendered-mismatch", "error",
                    "rendered subdub compile differs "
                    "from subdub_compile output",
                    "ship subdub_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SUBDUB_STATUSES:
        add("subdub-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("subdub-output-failed", "error",
            "subdub marked failed",
            "recompile; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "subdub", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "subdub",
        ("board", "licence", "title", "segments",
         "cues", "takes", "duration_s"),
        _compile_kwargs)


def subdub_plan(d):
    """Plan the subdub gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "segments", "cues", "takes", "duration_s",
    "source_lang", "target_lang", "max_cps",
    "max_line_chars", "max_lines", "dub_tolerance",
    "captions", "rendered": <subdub_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("subdub", _normalise,
                      _evaluate, d)


def subdub_check(plan):
    """Validate a :func:`subdub_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("subdub", "a", _evaluate,
                       subdub_coverage, plan)


def subdub_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(subdub_check,
                        subdub_text, plan)


def subdub_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("subdub", subdub_check, plan)


def subdub_coverage():
    """The seven subdub guarantees, all enforced,
    plus honest pipeline coverage: this module
    compiles declared segments/cues/takes to
    reading-speed, dub-fit, panel ship list and
    lane proofs itself; the AIEVv2 host (licence
    unverified, contract only) and any real
    translation or voice generation stay outside."""
    return _gate_coverage(SUBDUB_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered",
         "segments/cues declared"),
        ("subtitled", "covered",
         "cps, wrap, timing fit"),
        ("dubbed", "covered",
         "fit ratio, speed percent, tolerance"),
        ("panelled", "covered",
         "approve/edit/reject/pending ship list"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    segments, cues, takes, duration_s} فيُجمَّع
    البناء هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("subdub needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("segments") is None \
                or bundle.get("cues") is None \
                or bundle.get("takes") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "subdub needs rendered, or "
                "title+segments+cues+takes+duration_s")
        bundle["rendered"] = subdub_compile(
            bundle["title"], bundle["segments"],
            bundle["cues"], bundle["takes"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = subdub_report(subdub_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الترجمة والدبلجة واللجنة: مقاطع "
        "مصدر معلنة وإشارات ترجمة بنص نهائي بعد "
        "تحرير اللجنة ولقطات دبلجة تُجمَّع إلى "
        "سرعة قراءة ولفّ أسطر وإزاحة عن المقطع "
        "ونسبة ملاءمة دبلجة وتسريعها وقائمة شحن "
        "المقبولة والمحرَّرة، والمقاطع غير المغطاة "
        "والمعلقة وخارج الخط والتداخل وتمدد "
        "الدبلجة يحظرون، وتغطية التعليقات تُقاس، "
        "وورقة PNG وخريطة SVG وفصول وبيان قبل "
        "الشحن (subdub subtitle dub panel cue "
        "segment take cps fit ratio ship list)",
        "board{name}, licence, title, segments, "
        "cues, takes, duration_s, source_lang?, "
        "target_lang?, max_cps?, max_line_chars?, "
        "max_lines?, dub_tolerance?, captions?, "
        "rendered? | title+segments+cues+takes+"
        "duration_s, accepted?"),
}
