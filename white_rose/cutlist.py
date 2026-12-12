"""بوابة عقد قائمة القص غير المدمّرة
(film.cutlist).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``cutlist`` في القلم الحي: الوكلاء يحرّرون
قائمة قصّ معلنة ومادة المصدر تبقى بلا مساس —
مصادر بمعرّف ووسم ومدة وبصمة، والمعدَّل أو بلا
بصمة يحظر؛ مقاطع محفوظة تسمّي مصدرًا معروفًا
داخل مدته وتُبلّط الخرج بالترتيب (التداخل يحظر
والفجوة تحذّر) ومدة الخرج ونسبة الضغط تُحسبان؛
مديات محذوفة مصنّفة حشوًا أو هواءً ميتًا أو إعادة
أو بداية خاطئة أو غير ذلك بثوانٍ مقاسة لكل نوع،
والمحذوف المتداخل مع محفوظ يحظر وغير المصنّف
يحذّر؛ المديات المتغيّرة عن النسخة السابقة تُدمج
وثواني التصيير تُحسب فالمصيَّر غير المتغيّر أو
المتغيّر الغائب يحظر وإعادة التصيير الكاملة عند
تغيّر صغير تحذّر؛ سير عمل رأس متكلم أو بودكاست
أو قصير أو غيره وصفوف تأطير تربط المقاطع؛
مجسّات {t_s, expect_segment} و{expect_source_t}
تتحقق خريطة الخرج إلى المصدر، وحالة أي زمن
(مقطع ومصدر وزمن مصدر ونوع المحذوف قبل/بعد
وكلمة تعليق) حتمية ومُجزّأة، وتغطية التعليقات
وسرعتها تُقاسان. نموذج Forward-Future/scarlet
مدروس منها (MIT، نحو 1.9k نجمة كما دوّن القلم؛
محرر فيديو ذكاء اصطناعي أصلي لسطح المكتب، عقد
فقط، المضيف خارجًا) — لا مضيف ولا كود ولا نص
مضمّن، ولا يُدّعى أن محرر المضيف أو مصيّره أو
كتابة ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث cutlist وscarlet في white_rose لم
يجد شيئًا): ``film.talkingcut`` يصنّف مقاطع
تفريغ ويعيد خريطة التعليقات، و``film.silencecut``
يقصّ الصمت، و``film.retake`` يلحم أخذات صوتية،
و``film.tackdiff`` فرق تعديلات وكيل على خط
زمني؛ لا شيء قبلها جمّع عقد قائمة القص غير
المدمّرة كاملًا: مصادر بلا مساس ومقاطع مبلّطة
ومحذوف مصنّف بالثواني وتصيير تزايدي للمتغيّر
فقط وتأطير ومجسّات خريطة في عقد واحد.

- :func:`cutlist_compile` تجميع العقد.
- :func:`cutlist_at` حالة الخرج عند زمن.
- :func:`cutlist_export_json_text` تصدير JSON.
- :func:`cutlist_export_csv_text` تصدير CSV.
- :func:`cutlist_png_bytes` ورقة قص PNG.
- :func:`cutlist_svg_text` أشرطة قص SVG.
- :func:`cutlist_chapters_text` فصول المقاطع.
- :func:`cutlist_manifest_text` بيان القائمة.
- البوابة ``cutlist_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, workflow, sources, segments, removed,
  framing, previous_segments, render_claim, fps,
  declared_duration_s, probes, captions, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف Forward-Future/scarlet (MIT، عقد
فقط) ومحرره ومصيّره وكتابة ملفات المضيف يبقون
خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json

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

CAPABILITY = "film.cutlist"

CUTLIST_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(Forward-Future/scarlet, MIT, ~1.9k stars; a "
     "native desktop AI video editor where agents "
     "edit a cut list and source footage stays "
     "untouched -- house pattern contract-only, host "
     "outside, no code or text copied, and a claimed "
     "non-contract licence blocks)"),
    ("sources", "sources are declared with id, label, "
     "duration and hash and stay untouched; a "
     "modified or unhashed source blocks"),
    ("segments", "kept segments name a known source "
     "inside its duration and tile the output in "
     "order (overlaps block, gaps warn); output "
     "duration and compression are computed and "
     "probes verify the output-to-source mapping"),
    ("removed", "removed spans are classified filler, "
     "dead_air, retake, false_start or other with "
     "measured seconds per kind; removed overlapping "
     "kept blocks and unclassified warns"),
    ("incremental", "changed ranges against the "
     "previous version merge and render seconds are "
     "computed: unchanged seconds in the render set "
     "or changed seconds missing from it block, a "
     "full re-render on a small change warns"),
    ("framing", "workflow is talking_head, podcast, "
     "short or other and framing rows bind declared "
     "segments; an unframed segment warns"),
    ("totals", "totals are measured: sources, "
     "segments, compression, removed seconds, render "
     "seconds, caption coverage under half blocks "
     "and over 4 words/s warns; report, sheet, SVG, "
     "chapters, manifest and export JSON/CSV are "
     "compiled deterministically and hashed"),
)
CUTLIST_STATUSES = ("completed", "failed")
CUTLIST_MAX_ITEMS = 65536
CUTLIST_WORKFLOWS = ("talking_head", "podcast",
                     "short", "other")
CUTLIST_REMOVED_KINDS = ("filler", "dead_air",
                         "retake", "false_start",
                         "other")
CUTLIST_RENDER_MODES = ("incremental", "full")


def _cutlist_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("cutlist %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("cutlist %s must be a number"
                         % what)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("cutlist %s must be finite"
                         % what)
    return out


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _merged(spans):
    ranges, cur = [], None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                ranges.append(cur)
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        ranges.append(cur)
    return ranges


def _union(spans):
    return sum(end - start for start, end in _merged(spans))


def _dups(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _segment_rows(rows, source_dur, what):
    out, bad = [], []
    for item in rows or []:
        if not isinstance(item, dict):
            raise ValueError(
                "cutlist %s must be a dict" % what)
        sid = str(item.get("id") or "")
        source = str(item.get("source") or "")
        in_s = round(_cutlist_num(item.get("in_s"),
                                  "in_s"), 6)
        out_s = round(_cutlist_num(item.get("out_s"),
                                   "out_s"), 6)
        order = round(_cutlist_num(
            item.get("order", len(out) + 1), "order"), 6)
        declared = item.get("declared_start_s")
        declared = round(_cutlist_num(
            declared, "declared_start_s"), 6) \
            if declared is not None else None
        dur = source_dur.get(source)
        if not sid or dur is None or in_s < 0 \
                or out_s <= in_s or out_s > dur:
            bad.append(sid or "?")
        out.append({"id": sid,
                    "label": str(item.get("label")
                                 or ""),
                    "source": source,
                    "in_s": in_s, "out_s": out_s,
                    "order": order,
                    "declared_start_s": declared,
                    "start_s": 0.0, "end_s": 0.0})
    cursor = 0.0
    for row in sorted(out, key=lambda r: (r["order"],
                                          r["id"])):
        row["start_s"] = round(cursor, 6)
        cursor += max(row["out_s"] - row["in_s"], 0.0)
        row["end_s"] = round(cursor, 6)
        if row["declared_start_s"] is None:
            row["declared_start_s"] = row["start_s"]
    return out, bad, round(cursor, 6)


def _caption_word(captions, t_s):
    caption = None
    for row in captions:
        if row["start_s"] <= t_s < row["end_s"]:
            words = row["words"]
            span = max(row["end_s"] - row["start_s"],
                       1e-9)
            idx = min(int((t_s - row["start_s"]) / span
                          * len(words)),
                      len(words) - 1) if words else -1
            caption = {"word_index": idx,
                       "word": words[idx]
                       if idx >= 0 else ""}
    return caption


def _cutlist_state(req, t_s):
    """Computed output state at t_s: segment, source,
    source time, removed kinds either side of the
    kept span and the caption word; hashed."""
    hit = None
    for row in sorted(req["segments"],
                      key=lambda r: (r["start_s"],
                                     r["id"])):
        if row["start_s"] <= t_s < row["end_s"] or (
                t_s == row["end_s"]
                == req["output_duration_s"]
                and row["start_s"] <= t_s):
            hit = row
    before = after = None
    if hit is not None:
        prior = [r for r in req["removed"]
                 if r["source"] == hit["source"]
                 and r["out_s"] <= hit["in_s"]]
        later = [r for r in req["removed"]
                 if r["source"] == hit["source"]
                 and r["in_s"] >= hit["out_s"]]
        if prior:
            before = max(prior,
                         key=lambda r: r["out_s"])["kind"]
        if later:
            after = min(later,
                        key=lambda r: r["in_s"])["kind"]
    state = {"t_s": round(t_s, 6),
             "segment": hit["id"] if hit else None,
             "source": hit["source"] if hit else None,
             "source_t": round(
                 hit["in_s"] + t_s - hit["start_s"], 6)
             if hit else None,
             "removed_before": before,
             "removed_after": after,
             "workflow": req["workflow"],
             "render_seconds": req["render_seconds"],
             "caption": _caption_word(req["captions"],
                                      t_s)}
    state["sha256"] = _digest(state)
    return state


def cutlist_compile(title, workflow, sources, segments,
                    fps=30, removed=None, framing=None,
                    previous_segments=None,
                    render_claim=None, probes=None,
                    captions=None,
                    declared_duration_s=None):
    """Compile a non-destructive cut-list contract:
    untouched hashed sources, kept segments tiling
    the output, classified removed seconds,
    incremental render of changed ranges only,
    framing rows and mapping probes."""
    if not str(title or "").strip():
        raise ValueError("cutlist title required")
    fps = _cutlist_num(fps, "fps")
    for name, value in (("sources", sources),
                        ("segments", segments),
                        ("removed", removed),
                        ("framing", framing),
                        ("previous_segments",
                         previous_segments),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > CUTLIST_MAX_ITEMS):
            raise ValueError("cutlist %s must be a list"
                             % name)
    bad_format = ["fps"] if fps not in (24, 25, 30, 60) \
        else []
    workflow = str(workflow or "").strip().lower()
    workflow_bad = workflow not in CUTLIST_WORKFLOWS
    source_rows, bad_sources = [], []
    source_dur = {}
    for item in sources or []:
        if not isinstance(item, dict):
            raise ValueError(
                "cutlist source must be a dict")
        sid = str(item.get("id") or "")
        duration = round(_cutlist_num(
            item.get("duration_s"), "duration_s"), 6)
        digest = str(item.get("hash") or "")
        untouched = bool(item.get("untouched"))
        if not sid or duration <= 0 or not digest \
                or not untouched:
            bad_sources.append(sid or "?")
        if sid and sid not in source_dur:
            source_dur[sid] = duration
        source_rows.append({
            "id": sid,
            "label": str(item.get("label") or ""),
            "duration_s": duration, "hash": digest,
            "untouched": untouched})
    segment_rows, bad_segments, output = _segment_rows(
        segments, source_dur, "segment")
    previous_rows, bad_previous, _prev_out = \
        _segment_rows(previous_segments, source_dur,
                      "previous segment")
    gaps, overlaps = [], []
    ordered = sorted(segment_rows,
                     key=lambda r: (r["order"], r["id"]))
    cursor = 0.0
    for row in ordered:
        if row["declared_start_s"] > cursor + 1e-9:
            gaps.append(row["id"] or "?")
        elif row["declared_start_s"] < cursor - 1e-9:
            overlaps.append(row["id"] or "?")
        cursor = max(cursor, row["declared_start_s"]
                     + max(row["out_s"] - row["in_s"],
                           0.0))
    removed_rows, bad_removed = [], []
    removed_overlap, unclassified = [], []
    removed_by_kind = {kind: 0.0
                       for kind in CUTLIST_REMOVED_KINDS}
    for item in removed or []:
        if not isinstance(item, dict):
            raise ValueError(
                "cutlist removed must be a dict")
        rid = str(item.get("id") or "")
        source = str(item.get("source") or "")
        kind = str(item.get("kind") or "").strip().lower()
        in_s = round(_cutlist_num(item.get("in_s"),
                                  "removed in_s"), 6)
        out_s = round(_cutlist_num(item.get("out_s"),
                                   "removed out_s"), 6)
        if kind not in CUTLIST_REMOVED_KINDS:
            kind = "other"
            unclassified.append(rid or "?")
        elif kind == "other":
            unclassified.append(rid or "?")
        dur = source_dur.get(source)
        if not rid or dur is None or in_s < 0 \
                or out_s <= in_s or out_s > dur:
            bad_removed.append(rid or "?")
        if any(r["source"] == source
               and in_s < r["out_s"]
               and r["in_s"] < out_s
               for r in segment_rows):
            removed_overlap.append(rid or "?")
        removed_by_kind[kind] = round(
            removed_by_kind[kind]
            + max(out_s - in_s, 0.0), 6)
        removed_rows.append({
            "id": rid,
            "label": str(item.get("label") or ""),
            "source": source, "kind": kind,
            "in_s": in_s, "out_s": out_s})
    segment_ids = {r["id"] for r in segment_rows if r["id"]}
    framing_rows, bad_framing = [], []
    framed = set()
    for item in framing or []:
        if not isinstance(item, dict):
            raise ValueError(
                "cutlist framing must be a dict")
        seg = str(item.get("segment_id") or "")
        mode = str(item.get("mode") or "").strip().lower()
        aspect = str(item.get("aspect") or "")
        if seg not in segment_ids or not mode \
                or not aspect:
            bad_framing.append(seg or "?")
        framed.add(seg)
        framing_rows.append({"segment_id": seg,
                             "mode": mode,
                             "aspect": aspect})
    unframed = [r["id"] for r in segment_rows
                if r["id"] not in framed]
    previous_by_id = {r["id"]: r for r in previous_rows
                      if r["id"]}
    current_by_id = {r["id"]: r for r in segment_rows
                     if r["id"]}
    changed_spans = []
    for sid, row in current_by_id.items():
        old = previous_by_id.get(sid)
        if old is None or (old["source"], old["in_s"],
                           old["out_s"]) != (
                row["source"], row["in_s"],
                row["out_s"]):
            changed_spans.append((row["start_s"],
                                  row["end_s"]))
    for sid, old in previous_by_id.items():
        if sid not in current_by_id:
            changed_spans.append((old["start_s"],
                                  old["end_s"]))
    changed = _merged(changed_spans) \
        if previous_rows else []
    changed_ranges = [[round(s, 6), round(e, 6)]
                      for s, e in changed]
    render_seconds = round(_union(changed), 6) \
        if previous_rows else round(output, 6)
    claim = render_claim or {}
    if not isinstance(claim, dict):
        raise ValueError(
            "cutlist render_claim must be a dict")
    claim_mode = str(claim.get("mode")
                     or "incremental").strip().lower()
    claim_ranges = []
    claim_bad = claim_mode not in CUTLIST_RENDER_MODES
    for span in claim.get("ranges") or []:
        try:
            start = round(_cutlist_num(span[0],
                                       "range start"), 6)
            end = round(_cutlist_num(span[1],
                                     "range end"), 6)
        except (TypeError, IndexError, ValueError):
            claim_bad = True
            continue
        if end <= start or start < 0 or end > output:
            claim_bad = True
        claim_ranges.append([start, end])
    claim_seconds = claim.get("render_seconds")
    claim_seconds = round(_cutlist_num(
        claim_seconds, "render_seconds"), 6) \
        if claim_seconds is not None else render_seconds
    if claim_mode == "full" and not claim_ranges:
        claim_ranges = [[0.0, round(output, 6)]] \
            if output > 0 else []
    claim_union = _merged(
        [(s, e) for s, e in claim_ranges])
    changed_union = _merged(changed)
    render_unchanged = []
    for start, end in claim_union:
        cursor = start
        for cs, ce in changed_union:
            if ce <= cursor or cs >= end:
                continue
            if cs > cursor:
                render_unchanged.append(
                    [round(cursor, 6),
                     round(min(cs, end), 6)])
            cursor = max(cursor, ce)
        if cursor < end:
            render_unchanged.append(
                [round(cursor, 6), round(end, 6)])
    render_missing = []
    for start, end in changed_union:
        cursor = start
        for cs, ce in claim_union:
            if ce <= cursor or cs >= end:
                continue
            if cs > cursor:
                render_missing.append(
                    [round(cursor, 6),
                     round(min(cs, end), 6)])
            cursor = max(cursor, ce)
        if cursor < end:
            render_missing.append(
                [round(cursor, 6), round(end, 6)])
    if claim_mode == "full":
        render_unchanged = []
    changed_share = round(
        render_seconds / output, 6) if output > 0 else 0.0
    full_claim_small = bool(
        claim_mode == "full" and previous_rows
        and changed_share < 0.5)
    render_seconds_bad = bool(
        abs(claim_seconds - round(_union(claim_union), 6))
        > 1e-6)
    declared = round(_cutlist_num(
        declared_duration_s, "declared_duration_s"), 6) \
        if declared_duration_s is not None \
        else round(output, 6)
    duration_mismatch = abs(declared - output) > 1e-6
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _cutlist_num(scene.get("start_s"),
                             "caption start_s")
        end = _cutlist_num(scene.get("end_s"),
                           "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        words = text.split()
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words": words})
        cspans.append((max(start, 0.0),
                       min(end, output)))
        if start < 0 or end > output:
            timeline_outside.append(text[:24] or "?")
        if len(words) / (end - start) > 4:
            fast_captions.append(text[:24])
    out = {
        "title": str(title), "workflow": workflow,
        "output_duration_s": round(output, 6),
        "declared_duration_s": declared, "fps": fps,
        "frames": int(round(output * fps)),
        "sources": source_rows,
        "segments": segment_rows,
        "removed": removed_rows,
        "framing": framing_rows,
        "previous_segments": previous_rows,
        "changed_ranges": changed_ranges,
        "render_seconds": render_seconds,
        "render_claim": {"mode": claim_mode,
                         "ranges": claim_ranges,
                         "render_seconds": claim_seconds},
        "probes": [], "captions": caption_rows,
        "stats": {}}
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError(
                "cutlist probe must be a dict")
        t_s = round(_cutlist_num(probe.get("t_s"),
                                 "probe t_s"), 6)
        expect_segment = str(
            probe.get("expect_segment") or "")
        expect_source = str(probe.get("expect_source")
                            or "")
        expect_source_t = probe.get("expect_source_t")
        expect_source_t = round(_cutlist_num(
            expect_source_t, "expect_source_t"), 6) \
            if expect_source_t is not None else None
        row = {"t_s": t_s,
               "expect_segment": expect_segment,
               "expect_source": expect_source,
               "expect_source_t": expect_source_t,
               "passed": False, "segment": None,
               "source": None, "source_t": None}
        if (expect_segment
                and expect_segment not in segment_ids) \
                or (expect_source and expect_source
                    not in source_dur) \
                or (not expect_segment
                    and not expect_source
                    and expect_source_t is None):
            probe_unknown.append(
                expect_segment or expect_source or "?")
        elif t_s < 0 or t_s > output:
            probe_outside.append("%s@%s" % (
                expect_segment or expect_source, t_s))
        else:
            state = _cutlist_state(out, t_s)
            row["segment"] = state["segment"]
            row["source"] = state["source"]
            row["source_t"] = state["source_t"]
            row["passed"] = bool(
                (not expect_segment
                 or expect_segment == state["segment"])
                and (not expect_source
                     or expect_source == state["source"])
                and (expect_source_t is None
                     or state["source_t"] is not None
                     and abs(expect_source_t
                             - state["source_t"])
                     <= 1e-6))
            if not row["passed"]:
                probe_mismatches.append("%s@%s" % (
                    expect_segment or expect_source, t_s))
        probe_rows.append(row)
    out["probes"] = probe_rows
    source_total = round(sum(r["duration_s"]
                             for r in source_rows), 6)
    out["stats"] = {
        "sources": len(source_rows),
        "segments": len(segment_rows),
        "removed": len(removed_rows),
        "framing": len(framing_rows),
        "source_total_s": source_total,
        "output_duration_s": round(output, 6),
        "compression_ratio": round(
            output / source_total, 6)
        if source_total > 0 else 0.0,
        "removed_by_kind": removed_by_kind,
        "removed_total_s": round(
            sum(removed_by_kind.values()), 6),
        "changed_ranges": len(changed_ranges),
        "render_seconds": render_seconds,
        "changed_share": changed_share,
        "gaps": gaps, "overlaps": overlaps,
        "bad_format": bad_format,
        "workflow_bad": workflow_bad,
        "bad_sources": sorted(set(bad_sources)),
        "bad_segments": sorted(set(bad_segments)),
        "bad_previous": sorted(set(bad_previous)),
        "bad_removed": sorted(set(bad_removed)),
        "bad_framing": sorted(set(bad_framing)),
        "duration_mismatch": duration_mismatch,
        "removed_overlap": sorted(set(removed_overlap)),
        "unclassified": sorted(set(unclassified)),
        "unframed": unframed,
        "claim_bad": claim_bad,
        "full_claim_small": full_claim_small,
        "render_unchanged": render_unchanged,
        "render_missing": render_missing,
        "render_seconds_bad": render_seconds_bad,
        "duplicate_sources": _dups(
            [r["id"] for r in source_rows]),
        "duplicate_segments": _dups(
            [r["id"] for r in segment_rows]),
        "duplicate_removed": _dups(
            [r["id"] for r in removed_rows]),
        "unlabelled": [r["id"] for r in
                       source_rows + segment_rows
                       + removed_rows if not r["label"]],
        "probe_mismatches": probe_mismatches,
        "probe_unknown": sorted(set(probe_unknown)),
        "probe_outside": probe_outside,
        "timeline_outside": sorted(
            set(timeline_outside)),
        "caption_coverage": round(
            _union(cspans) / output, 6)
        if output > 0 else 0.0,
        "fast_captions": fast_captions,
        "no_segments": not segment_rows,
        "ship_ready": bool(
            segment_rows and source_rows
            and not bad_format and not workflow_bad
            and not bad_sources and not bad_segments
            and not bad_previous and not bad_removed
            and not bad_framing
            and not duration_mismatch and not overlaps
            and not removed_overlap and not claim_bad
            and not render_unchanged
            and not render_missing
            and not render_seconds_bad
            and not probe_mismatches
            and not probe_unknown
            and not probe_outside
            and not timeline_outside)}
    out["sha256"] = _digest(out)
    return out


def cutlist_at(title, workflow, sources, segments, t_s,
               **kwargs):
    """Deterministic output state at t_s (segment,
    source, source time, removed kinds either side,
    caption word), hashed; out-of-range refused."""
    req = cutlist_compile(title, workflow, sources,
                          segments, **kwargs)
    t_s = _cutlist_num(t_s, "t_s")
    if t_s < 0 or t_s > req["output_duration_s"]:
        raise ValueError(
            "cutlist t_s outside output duration")
    return _cutlist_state(req, t_s)


def cutlist_export_json_text(title, workflow, sources,
                             segments, **kwargs):
    """The compiled cut-list contract as deterministic
    JSON."""
    req = cutlist_compile(title, workflow, sources,
                          segments, **kwargs)
    return json.dumps(req, sort_keys=True,
                      indent=2) + "\n"


def cutlist_export_csv_text(title, workflow, sources,
                            segments, **kwargs):
    """One CSV row per kept segment."""
    req = cutlist_compile(title, workflow, sources,
                          segments, **kwargs)
    lines = ["id,source,in_s,out_s,start_s,end_s"]
    for r in req["segments"]:
        lines.append("%s,%s,%.3f,%.3f,%.3f,%.3f" % (
            r["id"], r["source"], r["in_s"], r["out_s"],
            r["start_s"], r["end_s"]))
    return "\n".join(lines) + "\n"


def cutlist_chapters_text(title, workflow, sources,
                          segments, **kwargs):
    """Chapter lines at each segment start."""
    req = cutlist_compile(title, workflow, sources,
                          segments, **kwargs)
    lines = []
    for r in sorted(req["segments"],
                    key=lambda c: (c["start_s"],
                                   c["id"])):
        lines.append("%02d:%02d %s %s -- %s "
                     "%.3f-%.3f" % (
                         int(r["start_s"]) // 60,
                         int(r["start_s"]) % 60,
                         r["id"], r["label"] or r["id"],
                         r["source"], r["in_s"],
                         r["out_s"]))
    return "\n".join(lines) + "\n"


def cutlist_manifest_text(title, workflow, sources,
                          segments, **kwargs):
    """Manifest: workflow, sources, removed seconds,
    render seconds, hash."""
    req = cutlist_compile(title, workflow, sources,
                          segments, **kwargs)
    st = req["stats"]
    return ("cutlist %s\n"
            "workflow %s output %.3fs fps %s frames %d\n"
            "sources %d total %.3fs segments %d "
            "compression %.3f\n"
            "removed %.3fs %s render %.3fs changed %d "
            "captions %.0f%%\n"
            "ship_ready %s sha256 %s\n"
            % (req["title"], req["workflow"],
               req["output_duration_s"], req["fps"],
               req["frames"], st["sources"],
               st["source_total_s"], st["segments"],
               st["compression_ratio"],
               st["removed_total_s"],
               st["removed_by_kind"],
               st["render_seconds"],
               st["changed_ranges"],
               100 * st["caption_coverage"],
               st["ship_ready"], req["sha256"]))


def cutlist_png_bytes(title, workflow, sources, segments,
                      **kwargs):
    """Cut sheet: kept segment bars on the output
    timeline, removed spans per source, the render
    ranges and the mid-time state."""
    import io as _io
    from PIL import Image, ImageDraw
    req = cutlist_compile(title, workflow, sources,
                          segments, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "cutlist %s: workflow %s output %.1fs "
              "frames %d ship %s"
              % (req["title"], req["workflow"],
                 req["output_duration_s"], req["frames"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "sources %d segments %d compression %.3f "
              "removed %.1fs render %.1fs captions %.0f%%"
              % (st["sources"], st["segments"],
                 st["compression_ratio"],
                 st["removed_total_s"],
                 st["render_seconds"],
                 100 * st["caption_coverage"]),
              fill=(200, 210, 230))
    dur = max(req["output_duration_s"], 1e-9)
    colours = [(53, 165, 140), (120, 170, 240),
               (233, 196, 106), (190, 140, 220)]
    draw.text((30, 86), "segments",
              fill=(200, 210, 230))
    for i, r in enumerate(req["segments"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        y = 80 + (i % 4) * 34
        draw.rectangle([x1, y, max(x2, x1 + 3), y + 28],
                       fill=colours[i % len(colours)])
        draw.text((x1 + 4, y + 7), "%s %s" % (
            r["id"][:10], r["source"][:10]),
            fill=(20, 20, 28))
    span = max([r["duration_s"]
                for r in req["sources"]] or [1.0])
    draw.text((30, 236), "removed",
              fill=(200, 210, 230))
    for i, r in enumerate(req["removed"]):
        x1 = 170 + 890 * r["in_s"] / span
        x2 = 170 + 890 * r["out_s"] / span
        y = 230 + (i % 3) * 34
        draw.rectangle([x1, y, max(x2, x1 + 3), y + 28],
                       fill=(220, 80, 80))
        draw.text((x1 + 4, y + 7), "%s %s" % (
            r["id"][:10], r["kind"][:12]),
            fill=(20, 20, 28))
    draw.text((30, 356), "render",
              fill=(200, 210, 230))
    for start, end in req["changed_ranges"]:
        x1 = 170 + 890 * start / dur
        x2 = 170 + 890 * end / dur
        draw.rectangle([x1, 350, max(x2, x1 + 3), 378],
                       fill=(233, 196, 106))
    mid = req["output_duration_s"] / 2.0
    state = _cutlist_state(req, mid)
    draw.text((30, 492),
              "t %.2fs segment %s source %s "
              "source_t %s"
              % (mid, state["segment"], state["source"],
                 state["source_t"]),
              fill=(180, 240, 200))
    draw.text((30, 516), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _fmt_num(value):
    return "%g" % value


def cutlist_svg_text(title, workflow, sources, segments,
                     **kwargs):
    """Segment, removed and render bars as SVG."""
    req = cutlist_compile(title, workflow, sources,
                          segments, **kwargs)
    colours = ["#35a58c", "#78aaf0", "#e9c46a",
               "#be8cdc"]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    dur = max(req["output_duration_s"], 1e-9)
    for i, r in enumerate(req["segments"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        y = 40 + (i % 3) * 40
        out.append(
            '<rect id="segment-%s" x="%.0f" y="%d" '
            'width="%.0f" height="32" fill="%s"/>'
            % (r["id"], x1, y, max(x2 - x1, 3),
               colours[i % len(colours)]))
        out.append('<text x="%.0f" y="%d" '
                   'fill="#14141c" font-size="12">'
                   '%s %s %s-%s</text>'
                   % (x1 + 4, y + 20, r["id"],
                      r["source"], _fmt_num(r["in_s"]),
                      _fmt_num(r["out_s"])))
    span = max([r["duration_s"]
                for r in req["sources"]] or [1.0])
    for i, r in enumerate(req["removed"]):
        x1 = 170 + 890 * r["in_s"] / span
        x2 = 170 + 890 * r["out_s"] / span
        y = 190 + (i % 3) * 40
        out.append(
            '<rect id="removed-%s" x="%.0f" y="%d" '
            'width="%.0f" height="32" fill="#dc5050"/>'
            % (r["id"], x1, y, max(x2 - x1, 3)))
        out.append('<text x="%.0f" y="%d" '
                   'fill="#14141c" font-size="12">'
                   '%s %s</text>'
                   % (x1 + 4, y + 20, r["id"],
                      r["kind"]))
    for start, end in req["changed_ranges"]:
        x1 = 170 + 890 * start / dur
        x2 = 170 + 890 * end / dur
        out.append(
            '<rect id="render" x="%.0f" y="330" '
            'width="%.0f" height="32" fill="#e9c46a"/>'
            % (x1, max(x2 - x1, 3)))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">cutlist %s: %d segments, '
        'output %ss, removed %ss, render %ss</text>'
        % (req["title"], req["stats"]["segments"],
           req["output_duration_s"],
           req["stats"]["removed_total_s"],
           req["render_seconds"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _cutlist_kwargs(d):
    return {"fps": d.get("fps", 30),
            "removed": d.get("removed"),
            "framing": d.get("framing"),
            "previous_segments":
                d.get("previous_segments"),
            "render_claim": d.get("render_claim"),
            "probes": d.get("probes"),
            "captions": d.get("captions"),
            "declared_duration_s":
                d.get("declared_duration_s")}


def _cutlist_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("cutlist-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("cutlist-licence", "error",
            "licence %r is not contract-only "
            "(Forward-Future/scarlet, MIT, "
            "non-destructive cut-list contract; house "
            "pattern contract-only, host outside, no "
            "code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = cutlist_compile(
            d.get("title"), d.get("workflow"),
            d.get("sources"), d.get("segments"),
            **_cutlist_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("cutlist-invalid-input", "error", str(exc),
            "declare a cut list the compiler can hold",
            "segments")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"segments": st["segments"],
                 "sources": st["sources"],
                 "frames": proof["frames"],
                 "output_duration_s":
                     proof["output_duration_s"],
                 "render_seconds": st["render_seconds"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_segments"]:
            add("cutlist-empty", "error",
                "segments must be declared",
                "declare the kept segments", "segments")
        if st["bad_format"]:
            add("cutlist-format", "error",
                "declared format %s is not sane"
                % (st["bad_format"],),
                "fps 24|25|30|60", "segments")
        if st["duplicate_sources"] \
                or st["duplicate_segments"] \
                or st["duplicate_removed"]:
            add("cutlist-duplicate-id", "error",
                "duplicate source/segment/removed "
                "%s %s %s"
                % (st["duplicate_sources"],
                   st["duplicate_segments"],
                   st["duplicate_removed"]),
                "one id per row", "segments")
        if st["bad_sources"]:
            add("cutlist-source", "error",
                "source(s) modified, unhashed or "
                "undeclared: %s" % (st["bad_sources"],),
                "sources stay untouched and hashed",
                "sources")
        if st["bad_segments"] or st["bad_previous"]:
            add("cutlist-bad-segment", "error",
                "bad segment/previous %s %s (known "
                "source, 0<=in<out<=source duration)"
                % (st["bad_segments"],
                   st["bad_previous"]),
                "fix the segment rows", "segments")
        if st["overlaps"]:
            add("cutlist-overlap", "error",
                "segment(s) overlapping the tiling: %s"
                % (st["overlaps"],),
                "tile the output in order", "segments")
        if st["duration_mismatch"]:
            add("cutlist-duration", "error",
                "declared duration %ss differs from "
                "the tiled output %ss"
                % (proof["declared_duration_s"],
                   proof["output_duration_s"]),
                "declare the tiled duration", "segments")
        if st["bad_removed"]:
            add("cutlist-bad-removed", "error",
                "bad removed span(s): %s"
                % (st["bad_removed"],),
                "removed spans name a known source "
                "inside its duration", "removed")
        if st["removed_overlap"]:
            add("cutlist-removed-overlap", "error",
                "removed span(s) overlapping kept "
                "segments: %s"
                % (st["removed_overlap"],),
                "removed seconds stay out of the cut",
                "removed")
        if st["claim_bad"] or st["render_unchanged"] \
                or st["render_missing"] \
                or st["render_seconds_bad"]:
            add("cutlist-render", "error",
                "render claim %r renders unchanged %s, "
                "misses changed %s, or misstates its "
                "seconds"
                % (proof["render_claim"]["mode"],
                   st["render_unchanged"],
                   st["render_missing"]),
                "render only the changed ranges",
                "incremental")
        if st["workflow_bad"]:
            add("cutlist-workflow", "error",
                "workflow %r is not talking_head, "
                "podcast, short or other"
                % (proof["workflow"],),
                "declare a known workflow", "framing")
        if st["bad_framing"]:
            add("cutlist-framing", "error",
                "framing row(s) binding no declared "
                "segment or mode: %s"
                % (st["bad_framing"],),
                "bind framing to declared segments",
                "framing")
        if st["probe_unknown"] or st["probe_outside"]:
            add("cutlist-unknown-probe", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared segments inside the "
                "output", "segments")
        if st["probe_mismatches"]:
            add("cutlist-probe-mismatch", "error",
                "probe mapping not computed at its "
                "time: %s" % (st["probe_mismatches"],),
                "fix segment windows or the probe; "
                "evaluation is deterministic",
                "segments")
        if st["timeline_outside"]:
            add("cutlist-timeline-outside", "error",
                "caption outside the %.3fs output: %s"
                % (proof["output_duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the output",
                "totals")
        if st["caption_coverage"] < 0.5:
            add("cutlist-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "output"
                % (100 * st["caption_coverage"],),
                "caption at least half the output",
                "totals")
        if st["gaps"]:
            add("cutlist-gap", "warning",
                "gap(s) in the tiling before: %s"
                % (st["gaps"],),
                "tile the output without gaps",
                "segments")
        if st["unclassified"]:
            add("cutlist-unclassified", "warning",
                "unclassified removed span(s): %s"
                % (st["unclassified"],),
                "classify filler, dead air, retakes "
                "and false starts", "removed")
        if st["full_claim_small"]:
            add("cutlist-full-render", "warning",
                "full re-render claimed for a small "
                "change (%.0f%% of the output)"
                % (100 * st["changed_share"],),
                "render only the changed seconds",
                "incremental")
        if st["unframed"]:
            add("cutlist-unframed", "warning",
                "segment(s) without a framing row: %s"
                % (st["unframed"],),
                "frame every kept segment", "framing")
        if st["unlabelled"]:
            add("cutlist-unlabelled", "warning",
                "unlabelled row(s) %s"
                % (st["unlabelled"],),
                "label sources, segments and removals",
                "segments")
        if st["fast_captions"]:
            add("cutlist-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "totals")
        if complete:
            if rendered != proof:
                add("cutlist-rendered-mismatch", "error",
                    "rendered cutlist compile differs "
                    "from cutlist_compile output",
                    "ship cutlist_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CUTLIST_STATUSES:
        add("cutlist-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("cutlist-output-failed", "error",
            "cutlist marked failed",
            "recompile the cut list; do not ship",
            "declared")
    return findings, complete, verified, facts


def _cutlist_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "cutlist", raw, accepted, errors_first=True)


def _cutlist_evaluate(d):
    return _gate_evaluate(_cutlist_raw_findings,
                          _cutlist_apply_accepted, d)


def _cutlist_normalise(d):
    return _gate_normalise(
        d, "cutlist",
        ("board", "licence", "title", "workflow",
         "sources", "segments"),
        _cutlist_kwargs)


def cutlist_plan(d):
    """Plan the cutlist gate. Ready needs zero errors
    AND completeness AND verification."""
    return _gate_plan("cutlist", _cutlist_normalise,
                      _cutlist_evaluate, d)


def cutlist_check(plan):
    """Validate a cutlist_plan dict; findings are
    re-derived, never trusted."""
    return _gate_check("cutlist", "a",
                       _cutlist_evaluate,
                       cutlist_coverage, plan)


def cutlist_report(plan):
    """Gate result + per-code counts for one cut
    list."""
    return _gate_report(cutlist_check, cutlist_text,
                        plan)


def cutlist_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("cutlist", cutlist_check, plan)


def cutlist_coverage():
    """The seven cutlist guarantees, all enforced,
    plus honest pipeline coverage: White Rose
    compiles and evaluates the declared
    non-destructive cut-list contract itself; the
    Forward-Future/scarlet host editor (MIT,
    contract only), its renderer and host file write
    stay outside."""
    return _gate_coverage(
        CUTLIST_GUARANTEES,
        [("declared", "covered",
          "storyboard, contract-only licence"),
         ("sources", "covered",
          "untouched, hashed sources"),
         ("segments", "covered",
          "tiling, mapping, probes"),
         ("removed", "covered",
          "classified removed seconds"),
         ("incremental", "covered",
          "changed ranges only render"),
         ("framing", "covered",
          "workflow and framing modes"),
         ("totals", "covered",
          "measured totals, captions")])


def _handler(payload):
    """حكم film.cutlist على حزمة معلنة.

    بحمولة فيها title وworkflow وsources وsegments
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("cutlist needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("workflow") is None \
                or bundle.get("sources") is None \
                or bundle.get("segments") is None:
            raise ValueError(
                "cutlist needs rendered, or "
                "title+workflow+sources+segments")
        bundle["rendered"] = cutlist_compile(
            bundle["title"], bundle["workflow"],
            bundle["sources"], bundle["segments"],
            **_cutlist_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = cutlist_report(cutlist_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد قائمة القص غير المدمّرة: مصادر "
        "ببصمة بلا مساس، ومقاطع محفوظة تُبلّط الخرج "
        "بالترتيب ونسبة ضغط محسوبة، ومديات محذوفة "
        "مصنّفة حشوًا وهواءً ميتًا وإعادة وبداية "
        "خاطئة بثوانٍ مقاسة، ومديات متغيّرة عن "
        "النسخة السابقة تُدمج فلا يُصيَّر إلا "
        "المتغيّر، وسير عمل وصفوف تأطير، ومجسّات "
        "خريطة خرج إلى مصدر تُتحقق ضد المحسوب، "
        "وورقة PNG وأشرطة SVG وفصول وبيان وتصدير "
        "JSON وCSV قبل الشحن (cutlist "
        "non-destructive sources untouched segments "
        "removed filler dead air retake incremental "
        "render framing ship auditable)",
        "board{name}, licence, title, workflow, "
        "sources, segments, fps?, removed?, framing?, "
        "previous_segments?, render_claim?, probes?, "
        "captions?, declared_duration_s?, rendered? | "
        "title+workflow+sources+segments, accepted?"),
}
