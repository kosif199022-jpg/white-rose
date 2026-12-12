"""بوابة مراجعة الترجمة ثنائية اللغة (film.bisub).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``bisub`` في القلم الحي (run 121،
4234bb1..34b6a3a): مسارا إشارات معلنان (مصدر
وهدف: معرّف وعنوان ونص وتوقيت) ومسرد مصطلحات
(مصدر/هدف) تُجمَّع محليًا: كل إشارة مصدر
تُقرن بإشارة الهدف الأكبر تداخلًا زمنيًا،
ونسبة التداخل وإزاحتا البداية والنهاية ونسبة
المدة ونسبة الحروف وسرعتا القراءة تُقاس،
ومطابقة الأرقام بين النصين وضربات المسرد
وإخفاقاته والنص الهدف الفارغ وغير المترجم
تُسمّى، وغير المقترن وخارج الخط الزمني
والأرقام المختلفة وغير المترجم يحظرون،
والإزاحة فوق الحد تحذّر، وتغطية التعليقات
تُقاس، وورقة PNG وخريطة SVG وفصول وبيان
تُجمَّع حتميًا وتُهشَّم. نموذج
qiaomu-screen2video مدروس منها (رخصته غير
موثقة، MIT حسب مقال فقط كما دوّن القلم؛
المضيف نفسه غير مضمّن) — عقد فقط، لا مضيف
ولا كود منسوخ، ولا يُدّعى أن ترجمة حقيقية
نُفّذت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـbisub في الوردة):
``film.subdub`` مقاطع مصدر وإشارات ولقطات
دبلجة وقرارات لجنة، و``subalign`` محاذاة
ترجمة بزمن الكلام، و``caption_qa`` تعليقات
لغة واحدة؛ لا شيء قبلها قرن مساري إشارات
كاملين بالتداخل وراجع أمانة الترجمة (أرقام
ومسرد وغير مترجم) ونسبة الحروف بين اللغتين.

- :func:`bisub_compile` تجميع المسارين
  والإقران وقياسه.
- :func:`bisub_at` الزوج المقترن عند زمن.
- :func:`bisub_png_bytes` ورقة اتصال PNG.
- :func:`bisub_svg_text` خريطة المسارين SVG.
- :func:`bisub_chapters_text` فصول الأزواج.
- :func:`bisub_manifest_text` بيان التجميع.
- البوابة ``bisub_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, source_cues, target_cues, glossary,
  duration_s, source_lang, target_lang, max_cps,
  max_offset_s, min_char_ratio, max_char_ratio,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف qiaomu-screen2video (رخصة غير
موثقة، عقد فقط) وأي ترجمة حقيقية يبقون
خارجًا؛ البوابة تجمّع وتقرن وتحكم هنا محليًا.
"""

import hashlib
import io
import json
import math
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_num_finite_named as \
    _gate_num_finite_named
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text_fn as _gate_text_fn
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

CAPABILITY = "film.bisub"

BISUB_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (qiaomu-screen2video licence "
     "unverified, MIT per article only; host stays "
     "outside, no code copied)"),
    ("tracked", "two cue tracks declared with id, "
     "label, text and timing; duplicates and "
     "unlabelled entries named"),
    ("paired", "each source cue paired to its "
     "largest-overlap target; overlap ratio, "
     "start/end offsets and duration ratio "
     "measured, unpaired and outside block, "
     "offset over the limit warns"),
    ("faithful", "numbers compared between paired "
     "texts, glossary hits and misses named, "
     "empty and untranslated targets block"),
    ("readable", "reading speed in both languages "
     "and paired char ratio measured; fast cues "
     "block, char ratio outside bounds warns"),
    ("captioned", "caption coverage of the "
     "timeline and reading speed measured; "
     "captions under half the timeline block"),
    ("rendered", "contact sheet, SVG lane map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
BISUB_STATUSES = ("completed", "failed")
BISUB_MAX_ITEMS = 65536

_RGB = [(95, 209, 201), (150, 190, 255),
        (232, 179, 75), (200, 120, 220),
        (120, 220, 140), (240, 140, 140)]
_NUMBERS = re.compile(
    r"[-\u2212]?[0-9\u0660-\u0669\u06f0-\u06f9]+"
    r"(?:[\u066c,][0-9\u0660-\u0669\u06f0-\u06f9]+)*"
    r"(?:[.\u066b][0-9\u0660-\u0669\u06f0-\u06f9]+)?")


def _number_value(token):
    """Canonical numeric value: Arabic-Indic/Eastern
    digits, Arabic grouping/decimal separators and
    U+2212 minus normalize to ASCII; invalid grouping
    (groups after the first not exactly 3 digits)
    stays unnormalized so it never silently matches."""
    t = token.replace("\u2212", "-")
    for base in (0x660, 0x6F0):
        for d in range(10):
            t = t.replace(chr(base + d), str(d))
    t = t.replace("\u066b", ".")
    if "\u066c" in t or "," in t:
        int_part = t.lstrip("-").split(".")[0]
        groups = re.split(r"[\u066c,]", int_part)
        if any(len(g) != 3 for g in groups[1:]):
            return token
        t = t.replace("\u066c", "").replace(",", "")
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    return t


_num = _gate_num_finite_named


def _check_list(name, value):
    if value is None:
        return []
    if not isinstance(value, (list, tuple)) \
            or len(value) > BISUB_MAX_ITEMS:
        raise ValueError("%s must be a list" % name)
    return value


def _parse_cues(cues, duration, what):
    parsed, seen, duplicates = [], set(), []
    for raw in cues:
        if not isinstance(raw, dict):
            raise ValueError(what + " cue must be a dict")
        cid = str(raw.get("id") or "").strip()
        if not cid:
            raise ValueError(what + " cue id required")
        if cid in seen and cid not in duplicates:
            duplicates.append(cid)
        seen.add(cid)
        start = _num(raw.get("start_s"),
                     what + " start_s")
        end = _num(raw.get("end_s"), what + " end_s")
        if end <= start:
            raise ValueError(what + " end_s > start_s")
        text = str(raw.get("text") or "").strip()
        slot = end - start
        parsed.append({
            "id": cid,
            "label": str(raw.get("label")
                         or "").strip(),
            "text": text,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "slot_s": round(slot, 6),
            "outside": start < 0 or end > duration,
            "chars": len(text),
            "cps": round(len(text) / slot, 6),
            "numbers": _NUMBERS.findall(text)})
    return parsed, duplicates


def _parse_glossary(glossary):
    parsed = []
    for raw in glossary:
        if not isinstance(raw, dict):
            raise ValueError("glossary term must be "
                             "a dict")
        source = str(raw.get("source") or "").strip()
        target = str(raw.get("target") or "").strip()
        if not source or not target:
            raise ValueError(
                "glossary source/target required")
        parsed.append({"source": source,
                       "target": target})
    return parsed


def _track_coverage(cues, duration):
    cursor_t = covered = 0.0
    for cue in sorted(cues, key=lambda c: c["start_s"]):
        start = max(cue["start_s"], 0.0)
        end = min(cue["end_s"], duration)
        if end > cursor_t and end > start:
            covered += end - max(cursor_t, start)
            cursor_t = end
    return round(covered / duration, 6)


def _track_overlaps(cues):
    ordered = sorted(cues, key=lambda c: c["start_s"])
    return [[prev["id"], nxt["id"]]
            for prev, nxt in zip(ordered, ordered[1:])
            if nxt["start_s"] < prev["end_s"] - 1e-9]


def _pair_cues(source_cues, target_cues, glossary):
    pairs, used_targets = [], set()
    for source in source_cues:
        best, best_overlap = None, 0.0
        for target in target_cues:
            overlap = min(source["end_s"],
                          target["end_s"]) - max(
                              source["start_s"],
                              target["start_s"])
            if overlap > best_overlap:
                best, best_overlap = target, overlap
        if best is None:
            continue
        used_targets.add(best["id"])
        hits, misses = [], []
        for term in glossary:
            if term["source"].lower() in \
                    source["text"].lower():
                if term["target"].lower() in \
                        best["text"].lower():
                    hits.append(term["source"])
                else:
                    misses.append(term["source"])
        pairs.append({
            "source": source["id"],
            "target": best["id"],
            "start_s": source["start_s"],
            "end_s": source["end_s"],
            "source_text": source["text"],
            "target_text": best["text"],
            "overlap_s": round(best_overlap, 6),
            "overlap_ratio": round(
                best_overlap / source["slot_s"], 6),
            "start_offset_s": round(
                best["start_s"] - source["start_s"], 6),
            "end_offset_s": round(
                best["end_s"] - source["end_s"], 6),
            "duration_ratio": round(
                best["slot_s"] / source["slot_s"], 6),
            "char_ratio": round(
                best["chars"] / source["chars"], 6)
            if source["chars"] else 0.0,
            "source_cps": source["cps"],
            "target_cps": best["cps"],
            "source_numbers": source["numbers"],
            "target_numbers": best["numbers"],
            "numbers_match":
                [_number_value(n)
                 for n in source["numbers"]] ==
                [_number_value(n)
                 for n in best["numbers"]],
            "glossary_hits": hits,
            "glossary_misses": misses,
            "empty_target": not best["text"],
            "untranslated": bool(source["text"])
            and source["text"] == best["text"]})
    paired_sources = {pair["source"] for pair in pairs}
    return pairs, paired_sources, used_targets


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


def bisub_compile(title, source_cues, target_cues,
                  glossary, duration_s,
                  source_lang="ar", target_lang="en",
                  max_cps=20.0, max_offset_s=0.5,
                  min_char_ratio=0.4,
                  max_char_ratio=2.5, captions=None):
    """Compile declared source/target cue tracks
    plus a glossary: each source cue pairs to its
    largest-overlap target, overlap/offset/duration
    and char ratios and both reading speeds are
    measured, numbers and glossary terms compared.
    Unpaired, empty, untranslated and outside cues
    are recorded for the gate to block, never
    silently dropped. Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("bisub title required")
    duration = _num(duration_s, "duration_s")
    max_cps = _num(max_cps, "max_cps")
    max_offset_s = _num(max_offset_s, "max_offset_s")
    min_char_ratio = _num(min_char_ratio,
                          "min_char_ratio")
    max_char_ratio = _num(max_char_ratio,
                          "max_char_ratio")
    if duration <= 0 or max_cps <= 0 \
            or max_offset_s < 0 or min_char_ratio < 0 \
            or max_char_ratio < min_char_ratio:
        raise ValueError("duration/limits > 0")
    source_cues = _check_list("source_cues",
                              source_cues)
    target_cues = _check_list("target_cues",
                              target_cues)
    glossary = _check_list("glossary", glossary)
    parsed_source, duplicate_source = _parse_cues(
        source_cues, duration, "source")
    parsed_target, duplicate_target = _parse_cues(
        target_cues, duration, "target")
    parsed_glossary = _parse_glossary(glossary)
    pairs, paired_sources, used_targets = _pair_cues(
        parsed_source, parsed_target, parsed_glossary)
    caption_spans, caption_covered, fast_captions = \
        _parse_captions(captions, duration)
    starts = [c["start_s"] for c in parsed_source]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "source_lang": str(source_lang or "").strip(),
        "target_lang": str(target_lang or "").strip(),
        "max_cps": max_cps,
        "max_offset_s": max_offset_s,
        "min_char_ratio": min_char_ratio,
        "max_char_ratio": max_char_ratio,
        "source_cues": parsed_source,
        "target_cues": parsed_target,
        "glossary": parsed_glossary,
        "pairs": pairs,
        "captions": caption_spans,
        "stats": {
            "source_cues": len(parsed_source),
            "target_cues": len(parsed_target),
            "pairs": len(pairs),
            "glossary_terms": len(parsed_glossary),
            "paired_source_coverage": round(
                len(pairs) / len(parsed_source), 6)
            if parsed_source else 0.0,
            "paired_target_coverage": round(
                len(used_targets) / len(parsed_target),
                6) if parsed_target else 0.0,
            "source_coverage": _track_coverage(
                parsed_source, duration),
            "target_coverage": _track_coverage(
                parsed_target, duration),
            "unpaired_source": [
                c["id"] for c in parsed_source
                if c["id"] not in paired_sources],
            "unpaired_target": [
                c["id"] for c in parsed_target
                if c["id"] not in used_targets],
            "empty_source": [
                c["id"] for c in parsed_source
                if not c["text"]],
            "empty_target": [
                pair["source"] for pair in pairs
                if pair["empty_target"]],
            "untranslated": [
                pair["source"] for pair in pairs
                if pair["untranslated"]],
            "offset_pairs": [
                pair["source"] for pair in pairs
                if max(abs(pair["start_offset_s"]),
                       abs(pair["end_offset_s"]))
                > max_offset_s],
            "max_abs_offset_s": max(
                [max(abs(pair["start_offset_s"]),
                     abs(pair["end_offset_s"]))
                 for pair in pairs] or [0.0]),
            "duration_ratio_out": [
                pair["source"] for pair in pairs
                if pair["duration_ratio"] < 0.5
                or pair["duration_ratio"] > 2.0],
            "char_ratio_out": [
                pair["source"] for pair in pairs
                if pair["char_ratio"] < min_char_ratio
                or pair["char_ratio"] > max_char_ratio],
            "number_mismatch": [
                pair["source"] for pair in pairs
                if not pair["numbers_match"]],
            "glossary_misses": [
                pair["source"] for pair in pairs
                if pair["glossary_misses"]],
            "glossary_hits": sum(
                len(pair["glossary_hits"])
                for pair in pairs),
            "fast_source": [
                c["id"] for c in parsed_source
                if c["cps"] > max_cps],
            "fast_target": [
                c["id"] for c in parsed_target
                if c["cps"] > max_cps],
            "max_source_cps": max(
                [c["cps"] for c in parsed_source]
                or [0.0]),
            "max_target_cps": max(
                [c["cps"] for c in parsed_target]
                or [0.0]),
            "source_overlaps": _track_overlaps(
                parsed_source),
            "target_overlaps": _track_overlaps(
                parsed_target),
            "outside_source": [
                c["id"] for c in parsed_source
                if c["outside"]],
            "outside_target": [
                c["id"] for c in parsed_target
                if c["outside"]],
            "duplicate_source": duplicate_source,
            "duplicate_target": duplicate_target,
            "unlabelled_source": [
                c["id"] for c in parsed_source
                if not c["label"]],
            "unlabelled_target": [
                c["id"] for c in parsed_target
                if not c["label"]],
            "captions": len(caption_spans),
            "caption_coverage": round(
                caption_covered / duration, 6),
            "fast_captions": fast_captions,
            "duplicate_starts": sum(
                len(track_starts) - len(set(track_starts))
                for track_starts in (
                    starts,
                    [c["start_s"]
                     for c in parsed_target])),
            "out_of_order": sum(
                1 for track in (parsed_source,
                                parsed_target)
                for a, b in zip(
                    [c["start_s"] for c in track],
                    [c["start_s"] for c in track][1:])
                if b < a),
            "no_source": not parsed_source,
            "no_target": not parsed_target,
            "no_pairs": not pairs}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def bisub_at(title, source_cues, target_cues,
             glossary, duration_s, time_s, **kwargs):
    """Paired source/target at one time;
    out-of-range times are refused."""
    req = bisub_compile(title, source_cues,
                        target_cues, glossary,
                        duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    for pair in req["pairs"]:
        if pair["start_s"] <= t < pair["end_s"]:
            return {"t": round(t, 6),
                    "source": pair["source"],
                    "target": pair["target"],
                    "source_text": pair["source_text"],
                    "target_text": pair["target_text"],
                    "start_offset_s":
                        pair["start_offset_s"],
                    "char_ratio": pair["char_ratio"]}
    return {"t": round(t, 6), "source": None,
            "target": None, "source_text": "",
            "target_text": "", "start_offset_s": 0.0,
            "char_ratio": 0.0}


def bisub_chapters_text(title, source_cues,
                        target_cues, glossary,
                        duration_s, **kwargs):
    """One chapter line per pair."""
    req = bisub_compile(title, source_cues,
                        target_cues, glossary,
                        duration_s, **kwargs)
    lines = [
        "pair %.3f..%.3f %s->%s %s | %s"
        % (pair["start_s"], pair["end_s"],
           pair["source"], pair["target"],
           pair["source_text"], pair["target_text"])
        for pair in req["pairs"]]
    return "\n".join(lines) + ("\n" if lines else "")


def bisub_manifest_text(title, source_cues,
                        target_cues, glossary,
                        duration_s, **kwargs):
    """Bilingual subtitle review compile manifest."""
    req = bisub_compile(title, source_cues,
                        target_cues, glossary,
                        duration_s, **kwargs)
    st = req["stats"]
    lines = ["# bisub %s %.3fs %s->%s %d source %d "
             "target %d pairs glossary %d paired "
             "%.0f%%/%.0f%% captions %.0f%% sha %s"
             % (req["title"], req["duration_s"],
                req["source_lang"], req["target_lang"],
                st["source_cues"], st["target_cues"],
                st["pairs"], st["glossary_terms"],
                100 * st["paired_source_coverage"],
                100 * st["paired_target_coverage"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for cue in req["source_cues"]:
        lines.append(
            "source %s %.3f..%.3f %s cps %.1f %s"
            % (cue["id"], cue["start_s"], cue["end_s"],
               cue["label"], cue["cps"], cue["text"]))
    for cue in req["target_cues"]:
        lines.append(
            "target %s %.3f..%.3f %s cps %.1f %s"
            % (cue["id"], cue["start_s"], cue["end_s"],
               cue["label"], cue["cps"], cue["text"]))
    for pair in req["pairs"]:
        lines.append(
            "pair %s->%s overlap %.3fs ratio %.2f "
            "offset %+.3f/%+.3fs duration %.2fx chars "
            "%s numbers %s/%s glossary hits %s "
            "misses %s"
            % (pair["source"], pair["target"],
               pair["overlap_s"], pair["overlap_ratio"],
               pair["start_offset_s"],
               pair["end_offset_s"],
               pair["duration_ratio"],
               pair["char_ratio"],
               pair["source_numbers"],
               pair["target_numbers"],
               pair["glossary_hits"],
               pair["glossary_misses"]))
    for cap_item in req["captions"]:
        lines.append("caption %.3f..%.3f %s"
                     % (cap_item["start_s"],
                        cap_item["end_s"],
                        cap_item["text"]))
    lines.append(
        "unpaired %s/%s empty-target %s untranslated "
        "%s number-mismatch %s glossary-misses %s"
        % (st["unpaired_source"],
           st["unpaired_target"], st["empty_target"],
           st["untranslated"], st["number_mismatch"],
           st["glossary_misses"]))
    return "\n".join(lines) + "\n"


def bisub_png_bytes(title, source_cues, target_cues,
                    glossary, duration_s, **kwargs):
    """Contact sheet: source/target/pair lanes."""
    from PIL import Image, ImageDraw
    req = bisub_compile(title, source_cues,
                        target_cues, glossary,
                        duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "bisub %s: %d source %d target %d pairs "
              "glossary hits %d"
              % (req["title"], st["source_cues"],
                 st["target_cues"], st["pairs"],
                 st["glossary_hits"]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)

    def lane(y, height, items, colour, label_of):
        for item in items:
            x0 = 140 + item["start_s"] / total * 900
            x1 = 140 + item["end_s"] / total * 900
            draw.rectangle([x0, y, x1, y + height],
                           outline=colour, width=1)
            draw.text((x0 + 4, y + 4),
                      label_of(item)[:36],
                      fill=(220, 220, 230))

    for row, name in enumerate(
            ("source", "target", "pair")):
        draw.text((30, 86 + row * 100), name,
                  fill=(180, 180, 195))
    lane(70, 54, req["source_cues"], _RGB[0],
         lambda c: "%s %s" % (c["id"], c["text"]))
    lane(170, 54, req["target_cues"], _RGB[1],
         lambda c: "%s %s" % (c["id"], c["text"]))
    lane(270, 44, req["pairs"], _RGB[4],
         lambda p: "%s->%s ov %.2f off %+.2fs"
         % (p["source"], p["target"],
            p["overlap_ratio"], p["start_offset_s"]))
    cap_y = 350
    for cap_item in req["captions"]:
        x0 = 140 + cap_item["start_s"] / total * 900
        x1 = 140 + cap_item["end_s"] / total * 900
        draw.rectangle([x0, cap_y, x1, cap_y + 20],
                       outline=(150, 190, 255), width=1)
        draw.text((x0 + 3, cap_y + 4),
                  cap_item["text"][:24],
                  fill=(180, 210, 255))
    lines = [
        "paired %.0f%%/%.0f%% captions %.0f%%"
        % (100 * st["paired_source_coverage"],
           100 * st["paired_target_coverage"],
           100 * st["caption_coverage"]),
        "unpaired %s/%s number-mismatch %s"
        % (st["unpaired_source"],
           st["unpaired_target"],
           st["number_mismatch"]),
        "lanes = source, target, pair",
        "bisub sha %s" % req["sha256"][:16]]
    y = 420
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 22
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def bisub_svg_text(title, source_cues, target_cues,
                   glossary, duration_s, **kwargs):
    """Source/target/pair lane map as SVG."""
    req = bisub_compile(title, source_cues,
                        target_cues, glossary,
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
            ("source", "target", "pair")):
        parts.append(
            '<text x="20" y="%d" fill="#b4b4c3" '
            'font-size="12">%s</text>'
            % (56 + row * 90, name))
    for cue in req["source_cues"]:
        parts.append(
            '<rect x="%.1f" y="40" width="%.1f" '
            'height="40" fill="none" '
            'stroke="#5fd1c9"/><text x="%.1f" y="58" '
            'fill="#b4f0e6" font-size="11">%s %s</text>'
            '<text x="%.1f" y="74" fill="#96c8c3" '
            'font-size="11">%s</text>'
            % (x_of(cue["start_s"]), w_of(cue),
               x_of(cue["start_s"]) + 4.0, cue["id"],
               cue["label"],
               x_of(cue["start_s"]) + 4.0,
               cue["text"][:26]))
    for cue in req["target_cues"]:
        parts.append(
            '<rect x="%.1f" y="130" width="%.1f" '
            'height="40" fill="none" '
            'stroke="#96beff"/><text x="%.1f" y="148" '
            'fill="#c3d9ff" font-size="11">%s %s</text>'
            '<text x="%.1f" y="164" fill="#aac3f0" '
            'font-size="11">%s</text>'
            % (x_of(cue["start_s"]), w_of(cue),
               x_of(cue["start_s"]) + 4.0, cue["id"],
               cue["label"],
               x_of(cue["start_s"]) + 4.0,
               cue["text"][:26]))
    for pair in req["pairs"]:
        parts.append(
            '<rect x="%.1f" y="220" width="%.1f" '
            'height="36" fill="none" '
            'stroke="#78dc8c"/><text x="%.1f" y="242" '
            'fill="#c8f5d2" font-size="11">%s-&gt;%s '
            'ov %.2f off %+.2fs</text>'
            % (x_of(pair["start_s"]), w_of(pair),
               x_of(pair["start_s"]) + 4.0,
               pair["source"], pair["target"],
               pair["overlap_ratio"],
               pair["start_offset_s"]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">bisub %s: %d source, %d '
        'target, %d pairs, paired %.0f%%, captions '
        '%.0f%%</text>'
        % (req["title"], st["source_cues"],
           st["target_cues"], st["pairs"],
           100 * st["paired_source_coverage"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"source_lang": d.get("source_lang", "ar"),
            "target_lang": d.get("target_lang", "en"),
            "max_cps": d.get("max_cps", 20.0),
            "max_offset_s": d.get("max_offset_s", 0.5),
            "min_char_ratio":
                d.get("min_char_ratio", 0.4),
            "max_char_ratio":
                d.get("max_char_ratio", 2.5),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("bisub-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("bisub-licence", "error",
            "licence %r is not contract-only "
            "(qiaomu-screen2video licence unverified, "
            "MIT per article only; host outside, no "
            "code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = bisub_compile(
            d.get("title"), d.get("source_cues"),
            d.get("target_cues"), d.get("glossary"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("bisub-invalid-input", "error", str(exc),
            "declare cue tracks the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"source_cues": st["source_cues"],
                 "target_cues": st["target_cues"],
                 "pairs": st["pairs"],
                 "glossary_hits": st["glossary_hits"],
                 "sha256": proof["sha256"]}
        if st["no_source"] or st["no_target"]:
            add("bisub-empty", "error",
                "no source or no target cues declared",
                "declare both cue tracks", "tracked")
        if st["duplicate_source"] \
                or st["duplicate_target"]:
            add("bisub-duplicate-id", "error",
                "duplicate source/target cue id(s) "
                "%s %s" % (st["duplicate_source"],
                           st["duplicate_target"]),
                "one id per cue per track", "tracked")
        if st["unpaired_source"] \
                or st["unpaired_target"]:
            add("bisub-unpaired", "error",
                "unpaired source cue(s) %s target "
                "cue(s) %s" % (st["unpaired_source"],
                               st["unpaired_target"]),
                "pair every cue by overlap", "paired")
        if st["outside_source"] or st["outside_target"]:
            add("bisub-outside", "error",
                "source cue(s) %s target cue(s) %s "
                "outside the timeline"
                % (st["outside_source"],
                   st["outside_target"]),
                "keep spans inside the duration",
                "paired")
        if st["empty_target"] or st["empty_source"]:
            add("bisub-empty-text", "error",
                "empty source cue(s) %s paired target "
                "of %s" % (st["empty_source"],
                           st["empty_target"]),
                "fill every cue text", "faithful")
        if st["untranslated"]:
            add("bisub-untranslated", "error",
                "pair(s) %s target equals source"
                % (st["untranslated"],),
                "translate every paired cue",
                "faithful")
        if st["number_mismatch"]:
            add("bisub-number-mismatch", "error",
                "pair(s) %s numbers differ"
                % (st["number_mismatch"],),
                "keep numbers identical across "
                "languages", "faithful")
        if st["fast_source"] or st["fast_target"]:
            add("bisub-fast-reading", "error",
                "fast source cue(s) %s target cue(s) "
                "%s over %.1f chars/s"
                % (st["fast_source"], st["fast_target"],
                   proof["max_cps"]),
                "shorten text or widen the slot",
                "readable")
        if st["source_overlaps"] \
                or st["target_overlaps"]:
            add("bisub-overlap", "error",
                "overlapping source pair(s) %s target "
                "pair(s) %s" % (st["source_overlaps"],
                                st["target_overlaps"]),
                "keep cue slots disjoint per track",
                "paired")
        if st["caption_coverage"] < 0.5:
            add("bisub-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["offset_pairs"]:
            add("bisub-offset", "warning",
                "pair(s) %s offset over %.3fs"
                % (st["offset_pairs"],
                   proof["max_offset_s"]),
                "retime targets onto sources",
                "paired")
        if st["glossary_misses"]:
            add("bisub-glossary-miss", "warning",
                "pair(s) %s miss glossary terms"
                % (st["glossary_misses"],),
                "use the glossary target terms",
                "faithful")
        if st["char_ratio_out"]:
            add("bisub-char-ratio", "warning",
                "pair(s) %s char ratio outside "
                "%.2f..%.2f"
                % (st["char_ratio_out"],
                   proof["min_char_ratio"],
                   proof["max_char_ratio"]),
                "check for dropped or padded text",
                "readable")
        if st["duration_ratio_out"]:
            add("bisub-duration-ratio", "warning",
                "pair(s) %s duration ratio outside "
                "0.50..2.00"
                % (st["duration_ratio_out"],),
                "retime targets onto sources",
                "paired")
        if st["unlabelled_source"] \
                or st["unlabelled_target"]:
            add("bisub-unlabelled", "warning",
                "unlabelled source cue(s) %s target "
                "cue(s) %s"
                % (st["unlabelled_source"],
                   st["unlabelled_target"]),
                "label every cue", "tracked")
        if st["fast_captions"]:
            add("bisub-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("bisub-out-of-order", "warning",
                "%d cue(s) out of time order"
                % st["out_of_order"],
                "sort the cue lists", "tracked")
        if complete:
            if rendered != proof:
                add("bisub-rendered-mismatch", "error",
                    "rendered bisub compile differs "
                    "from bisub_compile output",
                    "ship bisub_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in BISUB_STATUSES:
        add("bisub-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("bisub-output-failed", "error",
            "bisub marked failed",
            "recompile; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "bisub", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "bisub",
        ("board", "licence", "title", "source_cues",
         "target_cues", "glossary", "duration_s"),
        _compile_kwargs)


def bisub_plan(d):
    """Plan the bisub gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "source_cues", "target_cues", "glossary",
    "duration_s", "source_lang", "target_lang",
    "max_cps", "max_offset_s", "min_char_ratio",
    "max_char_ratio", "captions", "rendered":
    <bisub_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors
    AND completeness AND verification."""
    return _gate_plan("bisub", _normalise,
                      _evaluate, d)


def bisub_check(plan):
    """Validate a :func:`bisub_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("bisub", "a", _evaluate,
                       bisub_coverage, plan)


def bisub_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(bisub_check,
                        bisub_text, plan)


bisub_text = _gate_text_fn("bisub", bisub_check)


def bisub_coverage():
    """The seven bisub guarantees, all enforced,
    plus honest pipeline coverage: this module
    pairs declared source/target cue tracks by
    overlap and measures offset, faithfulness and
    reading speed itself; the qiaomu-screen2video
    host (licence unverified, contract only) and
    any real translation stay outside."""
    return _gate_coverage(BISUB_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered",
         "two cue tracks declared"),
        ("paired", "covered",
         "overlap pairing, offset, duration ratio"),
        ("faithful", "covered",
         "numbers, glossary, untranslated"),
        ("readable", "covered",
         "cps both languages, char ratio"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    source_cues, target_cues, glossary,
    duration_s} فيُجمَّع البناء هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("bisub needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source_cues") is None \
                or bundle.get("target_cues") is None \
                or bundle.get("glossary") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "bisub needs rendered, or title+"
                "source_cues+target_cues+glossary+"
                "duration_s")
        bundle["rendered"] = bisub_compile(
            bundle["title"], bundle["source_cues"],
            bundle["target_cues"], bundle["glossary"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = bisub_report(bisub_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مراجعة الترجمة ثنائية اللغة: "
        "مسارا إشارات مصدر وهدف ومسرد مصطلحات، "
        "كل إشارة مصدر تُقرن بأكبر هدف تداخلًا، "
        "ونسبة التداخل والإزاحة والمدة والحروف "
        "وسرعتا القراءة تُقاس، ومطابقة الأرقام "
        "وضربات المسرد وغير المترجم تُراجع، "
        "وغير المقترن وخارج الخط يحظران، "
        "وتغطية التعليقات تُقاس، وورقة PNG "
        "وخريطة SVG وفصول وبيان قبل الشحن "
        "(bisub bilingual subtitle review pair "
        "overlap glossary numbers untranslated)",
        "board{name}, licence, title, source_cues, "
        "target_cues, glossary, duration_s, "
        "source_lang?, target_lang?, max_cps?, "
        "max_offset_s?, min_char_ratio?, "
        "max_char_ratio?, captions?, rendered? | "
        "title+source_cues+target_cues+glossary+"
        "duration_s, accepted?"),
}
