"""بوابة فرق تعديلات الوكيل (film.tackdiff).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``tackdiff`` في القلم الحي: جلسة تعديل وكيل
تبدأ من نقطة استعادة (checkpoint) مأخوذة قبل
الجلسة وقابلة للاسترجاع بنقرة واحدة، وكل تعديل
يهبط حيًّا على الخط الزمني وفي سجل التراجع، وفرق
الخط الزمني يسرد كل مقطع مُضاف/محذوف/معدَّل
بتفصيل قبل/بعد ومدى متأثر داخل الفيلم (المضاف
بعد فقط، والمحذوف قبل فقط، والمعدَّل قبل مختلف
عن بعد وإلا حُظر كلا-عمل)، والمديات المتداخلة
تُدمج وتغطية الفرق تُقاس، وينتهي الفرق بقرار
واحد: اعتماد الكل أو إلغاء الكل (الإلغاء يحتاج
نقطة قابلة للاسترجاع؛ المعلّق يحذّر، والمعلّق مع
ادعاء تصدير يحظر). دبابيس (tacks) تثبّت ملاحظة
أو سؤالًا أو مشكلة على مدى زمني: المشكلة غير
المحسومة تحظر، والسؤال غير المحسوم والدبوس بلا
تعديل متداخل يحذّران. موتيفات كود تُقاد إطارًا
بإطار فغير الحتمي يحظر لأن الإطار نفسه يجب أن
يعطي البكسلات نفسها تنقّلًا ومعاينة وتصديرًا.
مجسّات {t_s, expect_edit}/{t_s, expect_tack}
تُتحقق وحالة أي زمن (تعديلات ودبابيس نشطة وقرار
ونقطة استعادة وكلمة تعليق) حتمية ومُجزّأة. نموذج
WeftCut/WeftCut مدروس منها (MIT per GitHub
listing، 585 نجمة كما دوّن القلم؛ عقد فقط،
المضيف خارجًا) — لا مضيف ولا كود ولا نص مضمّن،
ولا يُدّعى أن محرر المضيف أو جلسة MCP أو تصييره
أو كتابة ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث tackdiff وWeftCut في white_rose لم
يجد شيئًا): ``gates_delivery`` فيها شظية مراجعة
موتيف تتحقق من فرق معلن ودبابيس بحالة فقط بلا
تجميع عقد، و``film.revdeck`` سطح مراجعة،
و``film.actlock`` قفل فصول تريلر،
و``film.scrubqa`` فحص تنقّل؛ لا شيء قبلها جمّع
عقد فرق تعديل الوكيل كاملًا: نقطة قبل الجلسة
قابلة للاسترجاع وتعديلات قبل/بعد بمديات مدمجة
وتغطية مقاسة وسجل تراجع وقرار اعتماد/إلغاء
ودبابيس وموتيفات حتمية في عقد واحد.

- :func:`tackdiff_compile` تجميع العقد.
- :func:`tackdiff_at` حالة الفيلم عند زمن.
- :func:`tackdiff_export_json_text` تصدير JSON.
- :func:`tackdiff_export_csv_text` تصدير CSV.
- :func:`tackdiff_png_bytes` ورقة فرق PNG.
- :func:`tackdiff_svg_text` أشرطة فرق SVG.
- :func:`tackdiff_chapters_text` فصول التعديلات.
- :func:`tackdiff_manifest_text` بيان الفرق.
- البوابة ``tackdiff_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, checkpoint, edits, duration_s, fps,
  tacks, motifs, decision, export_claimed,
  probes, captions, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف WeftCut/WeftCut (MIT per GitHub
listing، عقد فقط) ومحرره وجلسة MCP وتصييره
وكتابة ملفات المضيف يبقون خارجًا؛ البوابة تجمّع
وتقيّم وتحكم هنا محليًا.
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

CAPABILITY = "film.tackdiff"

TACKDIFF_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(WeftCut/WeftCut, MIT per GitHub listing, "
     "585 stars; an AI video editor driven over MCP "
     "where every agent edit lands live on the "
     "timeline and in undo history -- house pattern "
     "contract-only, host outside, no code or text "
     "copied, and a claimed non-contract licence "
     "blocks)"),
    ("checkpoint", "the agent session starts from a "
     "declared checkpoint taken before the session "
     "and restorable in one click; a missing, late "
     "or unrestorable checkpoint blocks"),
    ("diff", "the timeline diff lists every added, "
     "removed or modified clip with before-and-after "
     "detail and its affected range inside the film "
     "(added after-only, removed before-only, "
     "modified before different from after, a no-op "
     "blocks); overlapping affected ranges merge, "
     "diff coverage is measured, and every edit "
     "must sit in the undo history"),
    ("decision", "the diff ends in one decision, "
     "approve_all or revert_all, and revert needs "
     "the restorable checkpoint; pending warns and "
     "pending with export claimed blocks"),
    ("tacks", "tacks pin a note, question or issue "
     "to a stretch of time inside the film: an "
     "unresolved issue blocks, an unresolved "
     "question warns, a tack overlapping no edit "
     "warns"),
    ("motifs", "motifs are code overlays driven "
     "frame by frame, so a non-deterministic motif "
     "blocks because the same frame must give the "
     "same pixels scrubbing, previewing or "
     "exporting; probes {t_s, expect_edit} and "
     "{t_s, expect_tack} are verified, tackdiff_at "
     "is deterministic and hashed, out-of-range "
     "refused"),
    ("totals", "totals are measured: edits by kind, "
     "merged affected ranges, diff coverage, tacks, "
     "motifs, caption coverage under half blocks "
     "and over 4 words/s warns; report, sheet, "
     "SVG, chapters, manifest and export JSON/CSV "
     "are compiled deterministically and hashed"),
)
TACKDIFF_STATUSES = ("completed", "failed")
TACKDIFF_MAX_ITEMS = 65536
TACKDIFF_EDIT_KINDS = ("added", "removed", "modified")
TACKDIFF_TACK_KINDS = ("note", "question", "issue")
TACKDIFF_DECISIONS = ("approve_all", "revert_all",
                      "pending")


def _tackdiff_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("tackdiff %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("tackdiff %s must be a number"
                         % what)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("tackdiff %s must be finite"
                         % what)
    return out


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _active(rows, req, t_s):
    return [r["id"] for r in sorted(
        rows, key=lambda r: (r["start_s"], r["id"]))
        if r["start_s"] <= t_s < r["end_s"] or (
            t_s == r["end_s"] == req["duration_s"]
            and r["start_s"] <= t_s)]


def _tackdiff_state(req, t_s):
    """Computed film state at t_s: active edits and
    tacks, the decision, the checkpoint and the
    caption word; hashed, deterministic."""
    caption = None
    for row in req["captions"]:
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
    state = {"t_s": round(t_s, 6),
             "edits": _active(req["edits"], req, t_s),
             "tacks": _active(req["tacks"], req, t_s),
             "decision": req["decision"],
             "checkpoint_id": req["checkpoint"]["id"],
             "diff_coverage": round(sum(
                 e - b for b, e
                 in req["affected_ranges"])
                 / max(req["duration_s"], 1e-9), 6),
             "caption": caption}
    state["sha256"] = _digest(state)
    return state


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


def tackdiff_compile(title, checkpoint, edits, duration_s,
                     fps=30, tacks=None, motifs=None,
                     decision="pending",
                     export_claimed=False, probes=None,
                     captions=None):
    """Compile an agent-edit diff contract: restorable
    checkpoint before the session, added/removed/
    modified diff with before-and-after detail and
    merged affected ranges, one approve/revert
    decision, tacks and deterministic motifs."""
    if not str(title or "").strip():
        raise ValueError("tackdiff title required")
    duration = _tackdiff_num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("tackdiff duration_s must be > 0")
    fps = _tackdiff_num(fps, "fps")
    for name, value in (("edits", edits),
                        ("tacks", tacks),
                        ("motifs", motifs),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > TACKDIFF_MAX_ITEMS):
            raise ValueError("tackdiff %s must be a list"
                             % name)
    bad_format = ["fps"] if fps not in (24, 25, 30, 60) \
        else []
    checkpoint = checkpoint or {}
    if not isinstance(checkpoint, dict):
        raise ValueError(
            "tackdiff checkpoint must be a dict")
    cp_row = {"id": str(checkpoint.get("id") or ""),
              "label": str(checkpoint.get("label") or ""),
              "created_before_session": bool(
                  checkpoint.get(
                      "created_before_session")),
              "restorable": bool(
                  checkpoint.get("restorable"))}
    checkpoint_bad = bool(
        not cp_row["id"]
        or not cp_row["created_before_session"]
        or not cp_row["restorable"])
    edit_rows, bad_edits, outside = [], [], []
    not_undoable = []
    for item in edits or []:
        if not isinstance(item, dict):
            raise ValueError("tackdiff edit must be a dict")
        eid = str(item.get("id") or "")
        kind = str(item.get("kind") or "").strip().lower()
        start = round(_tackdiff_num(item.get("start_s"),
                                    "start_s"), 6)
        end = round(_tackdiff_num(item.get("end_s"),
                                  "end_s"), 6)
        before = str(item.get("before") or "")
        after = str(item.get("after") or "")
        clip_id = str(item.get("clip_id") or "")
        detail_bad = bool(
            (kind == "added" and (not after.strip()
                                  or before.strip()))
            or (kind == "removed"
                and (not before.strip()
                     or after.strip()))
            or (kind == "modified" and (
                not before.strip() or not after.strip()
                or before.strip() == after.strip())))
        if not eid or kind not in TACKDIFF_EDIT_KINDS \
                or not clip_id or end <= start \
                or detail_bad:
            bad_edits.append(eid or "?")
        if start < 0 or end > duration:
            outside.append(eid or "?")
        undoable = bool(item.get("undoable", True))
        if not undoable:
            not_undoable.append(eid or "?")
        edit_rows.append({
            "id": eid,
            "label": str(item.get("label") or ""),
            "kind": kind, "clip_id": clip_id,
            "start_s": start, "end_s": end,
            "before": before, "after": after,
            "undoable": undoable})
    tack_rows, bad_tacks, tack_outside = [], [], []
    issue_open, question_open, tack_orphan = [], [], []
    for item in tacks or []:
        if not isinstance(item, dict):
            raise ValueError("tackdiff tack must be a dict")
        tid = str(item.get("id") or "")
        kind = str(item.get("kind") or "").strip().lower()
        start = round(_tackdiff_num(item.get("start_s"),
                                    "tack start_s"), 6)
        end = round(_tackdiff_num(item.get("end_s"),
                                  "tack end_s"), 6)
        resolved = bool(item.get("resolved"))
        if not tid or kind not in TACKDIFF_TACK_KINDS \
                or end <= start:
            bad_tacks.append(tid or "?")
        if start < 0 or end > duration:
            tack_outside.append(tid or "?")
        if kind == "issue" and not resolved:
            issue_open.append(tid or "?")
        if kind == "question" and not resolved:
            question_open.append(tid or "?")
        if not any(start < r["end_s"]
                   and r["start_s"] < end
                   for r in edit_rows):
            tack_orphan.append(tid or "?")
        tack_rows.append({
            "id": tid,
            "label": str(item.get("label") or ""),
            "kind": kind, "start_s": start,
            "end_s": end, "resolved": resolved})
    motif_rows, bad_motifs, motif_nondet = [], [], []
    for item in motifs or []:
        if not isinstance(item, dict):
            raise ValueError(
                "tackdiff motif must be a dict")
        mid = str(item.get("id") or "")
        deterministic = bool(item.get("deterministic"))
        if not mid:
            bad_motifs.append(mid or "?")
        if not deterministic:
            motif_nondet.append(mid or "?")
        motif_rows.append({
            "id": mid,
            "label": str(item.get("label") or ""),
            "deterministic": deterministic})
    decision = str(decision or "").strip().lower()
    decision_bad = decision not in TACKDIFF_DECISIONS
    decision_pending = decision == "pending"
    pending_export = bool(decision_pending
                          and export_claimed)
    revert_unrestorable = bool(
        decision == "revert_all"
        and not cp_row["restorable"])
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _tackdiff_num(scene.get("start_s"),
                              "caption start_s")
        end = _tackdiff_num(scene.get("end_s"),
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
                       min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(words) / (end - start) > 4:
            fast_captions.append(text[:24])
    affected = _merged([(r["start_s"], r["end_s"])
                        for r in edit_rows])
    ordered = sorted(edit_rows,
                     key=lambda r: (r["start_s"],
                                    r["id"]))
    overlaps = []
    for i, a in enumerate(ordered):
        for b in ordered[i + 1:]:
            if b["start_s"] < a["end_s"]:
                overlaps.append("%s/%s" % (a["id"],
                                           b["id"]))
    out = {
        "title": str(title),
        "duration_s": round(duration, 6), "fps": fps,
        "frames": int(round(duration * fps)),
        "checkpoint": cp_row, "edits": edit_rows,
        "tacks": tack_rows, "motifs": motif_rows,
        "decision": decision,
        "export_claimed": bool(export_claimed),
        "affected_ranges": [[round(s, 6), round(e, 6)]
                            for s, e in affected],
        "probes": [], "captions": caption_rows,
        "stats": {}}
    edit_set = {r["id"] for r in edit_rows if r["id"]}
    tack_set = {r["id"] for r in tack_rows if r["id"]}
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError(
                "tackdiff probe must be a dict")
        t_s = round(_tackdiff_num(probe.get("t_s"),
                                  "probe t_s"), 6)
        expect_edit = str(probe.get("expect_edit") or "")
        expect_tack = str(probe.get("expect_tack") or "")
        row = {"t_s": t_s, "expect_edit": expect_edit,
               "expect_tack": expect_tack,
               "passed": False, "edits": [], "tacks": []}
        if (expect_edit and expect_edit not in edit_set) \
                or (expect_tack
                    and expect_tack not in tack_set) \
                or (not expect_edit and not expect_tack):
            probe_unknown.append(
                expect_edit or expect_tack or "?")
        elif t_s < 0 or t_s > duration:
            probe_outside.append("%s@%s" % (
                expect_edit or expect_tack, t_s))
        else:
            state = _tackdiff_state(out, t_s)
            row["edits"] = state["edits"]
            row["tacks"] = state["tacks"]
            row["passed"] = bool(
                (not expect_edit
                 or expect_edit in state["edits"])
                and (not expect_tack
                     or expect_tack in state["tacks"]))
            if not row["passed"]:
                probe_mismatches.append("%s@%s" % (
                    expect_edit or expect_tack, t_s))
        probe_rows.append(row)
    out["probes"] = probe_rows
    diff_coverage = round(
        _union([(r["start_s"], r["end_s"])
                for r in edit_rows]) / duration, 6)
    out["stats"] = {
        "edits": len(edit_rows),
        "added": sum(1 for r in edit_rows
                     if r["kind"] == "added"),
        "removed": sum(1 for r in edit_rows
                       if r["kind"] == "removed"),
        "modified": sum(1 for r in edit_rows
                        if r["kind"] == "modified"),
        "tacks": len(tack_rows),
        "motifs": len(motif_rows),
        "diff_coverage": diff_coverage,
        "affected_ranges": len(affected),
        "overlaps": overlaps,
        "bad_format": bad_format,
        "checkpoint_bad": checkpoint_bad,
        "bad_edits": sorted(set(bad_edits)),
        "bad_tacks": sorted(set(bad_tacks)),
        "bad_motifs": sorted(set(bad_motifs)),
        "outside": sorted(set(outside + tack_outside)),
        "not_undoable": sorted(set(not_undoable)),
        "decision_bad": decision_bad,
        "decision_pending": decision_pending,
        "pending_export": pending_export,
        "revert_unrestorable": revert_unrestorable,
        "issue_open": sorted(set(issue_open)),
        "question_open": sorted(set(question_open)),
        "tack_orphan": sorted(set(tack_orphan)),
        "motif_nondet": sorted(set(motif_nondet)),
        "duplicate_edits": _dups([r["id"]
                                  for r in edit_rows]),
        "duplicate_tacks": _dups([r["id"]
                                  for r in tack_rows]),
        "duplicate_motifs": _dups([r["id"]
                                   for r in motif_rows]),
        "unlabelled": [r["id"] for r in
                       edit_rows + tack_rows + motif_rows
                       if not r["label"]]
        + ([cp_row["id"]] if cp_row["id"]
           and not cp_row["label"] else []),
        "probe_mismatches": probe_mismatches,
        "probe_unknown": sorted(set(probe_unknown)),
        "probe_outside": probe_outside,
        "timeline_outside": sorted(
            set(timeline_outside)),
        "caption_coverage": round(
            _union(cspans) / duration, 6),
        "fast_captions": fast_captions,
        "no_edits": not edit_rows,
        "ship_ready": bool(
            edit_rows and not bad_format
            and not checkpoint_bad and not bad_edits
            and not bad_tacks and not bad_motifs
            and not outside and not tack_outside
            and not not_undoable and not decision_bad
            and not pending_export
            and not revert_unrestorable
            and not issue_open and not motif_nondet
            and not probe_mismatches
            and not probe_unknown
            and not probe_outside
            and not timeline_outside)}
    out["sha256"] = _digest(out)
    return out


def tackdiff_at(title, checkpoint, edits, duration_s,
                t_s, **kwargs):
    """Deterministic film state at t_s (active edits
    and tacks, decision, checkpoint, caption word),
    hashed; out-of-range refused."""
    req = tackdiff_compile(title, checkpoint, edits,
                           duration_s, **kwargs)
    t_s = _tackdiff_num(t_s, "t_s")
    if t_s < 0 or t_s > req["duration_s"]:
        raise ValueError("tackdiff t_s outside duration")
    return _tackdiff_state(req, t_s)


def tackdiff_export_json_text(title, checkpoint, edits,
                              duration_s, **kwargs):
    """The compiled agent-edit diff contract as
    deterministic JSON."""
    req = tackdiff_compile(title, checkpoint, edits,
                           duration_s, **kwargs)
    return json.dumps(req, sort_keys=True,
                      indent=2) + "\n"


def tackdiff_export_csv_text(title, checkpoint, edits,
                             duration_s, **kwargs):
    """One CSV row per edit with before/after detail."""
    req = tackdiff_compile(title, checkpoint, edits,
                           duration_s, **kwargs)
    lines = ["id,kind,clip_id,start_s,end_s,before,after"]
    for r in req["edits"]:
        lines.append("%s,%s,%s,%.3f,%.3f,%s,%s" % (
            r["id"], r["kind"], r["clip_id"],
            r["start_s"], r["end_s"],
            r["before"].replace(",", ";"),
            r["after"].replace(",", ";")))
    return "\n".join(lines) + "\n"


def tackdiff_chapters_text(title, checkpoint, edits,
                           duration_s, **kwargs):
    """Chapter lines at each edit start, in time
    order."""
    req = tackdiff_compile(title, checkpoint, edits,
                           duration_s, **kwargs)
    lines = []
    for r in sorted(req["edits"],
                    key=lambda c: (c["start_s"],
                                   c["id"])):
        lines.append("%02d:%02d %s %s %s -- %s -> %s" % (
            int(r["start_s"]) // 60,
            int(r["start_s"]) % 60,
            r["id"], r["kind"], r["label"] or r["id"],
            r["before"] or "-", r["after"] or "-"))
    return "\n".join(lines) + "\n"


def tackdiff_manifest_text(title, checkpoint, edits,
                           duration_s, **kwargs):
    """Manifest: checkpoint, diff counts, decision,
    hash."""
    req = tackdiff_compile(title, checkpoint, edits,
                           duration_s, **kwargs)
    st = req["stats"]
    return ("tackdiff %s\n"
            "duration %.3fs fps %s frames %d\n"
            "checkpoint %s restorable %s decision %s\n"
            "edits %d (+%d -%d ~%d) diff %.0f%% "
            "ranges %d tacks %d motifs %d "
            "captions %.0f%%\n"
            "ship_ready %s sha256 %s\n"
            % (req["title"], req["duration_s"],
               req["fps"], req["frames"],
               req["checkpoint"]["id"],
               req["checkpoint"]["restorable"],
               req["decision"], st["edits"],
               st["added"], st["removed"],
               st["modified"],
               100 * st["diff_coverage"],
               st["affected_ranges"], st["tacks"],
               st["motifs"],
               100 * st["caption_coverage"],
               st["ship_ready"], req["sha256"]))


def tackdiff_png_bytes(title, checkpoint, edits,
                       duration_s, **kwargs):
    """Diff sheet: checkpoint, edit bars by kind, tack
    stretches, motif row and the mid-time state."""
    import io as _io
    from PIL import Image, ImageDraw
    req = tackdiff_compile(title, checkpoint, edits,
                           duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "tackdiff %s: checkpoint %s decision %s "
              "frames %d ship %s"
              % (req["title"], req["checkpoint"]["id"],
                 req["decision"], req["frames"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "edits %d (+%d -%d ~%d) diff %.0f%% "
              "ranges %d tacks %d motifs %d "
              "captions %.0f%%"
              % (st["edits"], st["added"],
                 st["removed"], st["modified"],
                 100 * st["diff_coverage"],
                 st["affected_ranges"], st["tacks"],
                 st["motifs"],
                 100 * st["caption_coverage"]),
              fill=(200, 210, 230))
    draw.rectangle([30, 76, 1070, 116],
                   fill=(53, 165, 140)
                   if req["checkpoint"]["restorable"]
                   else (220, 80, 80))
    draw.text((40, 90),
              "checkpoint %s %s restorable %s"
              % (req["checkpoint"]["id"],
                 req["checkpoint"]["label"][:40],
                 req["checkpoint"]["restorable"]),
              fill=(20, 20, 28))
    dur = max(req["duration_s"], 1e-9)
    colours = {"added": (53, 165, 140),
               "removed": (220, 80, 80),
               "modified": (233, 196, 106)}
    draw.text((30, 146), "edits", fill=(200, 210, 230))
    for i, r in enumerate(req["edits"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        y = 140 + (i % 4) * 34
        draw.rectangle([x1, y, max(x2, x1 + 3), y + 28],
                       fill=colours.get(
                           r["kind"], (170, 170, 180)))
        draw.text((x1 + 4, y + 7), "%s %s" % (
            r["id"][:10], r["kind"][:4]),
            fill=(20, 20, 28))
    draw.text((30, 296), "tacks", fill=(200, 210, 230))
    tack_colours = {"note": (120, 170, 240),
                    "question": (233, 196, 106),
                    "issue": (220, 80, 80)}
    for i, r in enumerate(req["tacks"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        y = 290 + (i % 3) * 34
        draw.rectangle([x1, y, max(x2, x1 + 3), y + 28],
                       fill=tack_colours.get(
                           r["kind"], (170, 170, 180)))
        draw.text((x1 + 4, y + 7), "%s %s" % (
            r["id"][:10], r["kind"][:4]),
            fill=(20, 20, 28))
    y = 406
    draw.text((30, y), "motifs", fill=(200, 210, 230))
    for i, r in enumerate(req["motifs"]):
        x = 170 + i * 220
        draw.rectangle([x, y, x + 200, y + 34],
                       fill=(53, 165, 140)
                       if r["deterministic"]
                       else (220, 80, 80))
        draw.text((x + 8, y + 10), "%s det %s" % (
            r["id"][:14], r["deterministic"]),
            fill=(20, 20, 28))
    mid = req["duration_s"] / 2.0
    state = _tackdiff_state(req, mid)
    draw.text((30, 492),
              "t %.2fs edits %s tacks %s decision %s"
              % (mid, ",".join(state["edits"]) or "-",
                 ",".join(state["tacks"]) or "-",
                 state["decision"]),
              fill=(180, 240, 200))
    draw.text((30, 516), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def tackdiff_svg_text(title, checkpoint, edits,
                      duration_s, **kwargs):
    """Edit bars, tack stretches and motifs as SVG."""
    req = tackdiff_compile(title, checkpoint, edits,
                           duration_s, **kwargs)
    colours = {"added": "#35a58c",
               "removed": "#dc5050",
               "modified": "#e9c46a"}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    out.append(
        '<rect id="checkpoint-%s" x="30" y="30" '
        'width="1040" height="40" fill="%s"/>'
        % (req["checkpoint"]["id"],
           "#35a58c" if req["checkpoint"]["restorable"]
           else "#dc5050"))
    out.append('<text x="40" y="55" fill="#14141c" '
               'font-size="13">checkpoint %s %s</text>'
               % (req["checkpoint"]["id"],
                  req["decision"]))
    dur = max(req["duration_s"], 1e-9)
    for i, r in enumerate(req["edits"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        y = 110 + (i % 4) * 40
        out.append(
            '<rect id="edit-%s" x="%.0f" y="%d" '
            'width="%.0f" height="32" fill="%s"/>'
            % (r["id"], x1, y, max(x2 - x1, 3),
               colours.get(r["kind"], "#aaaab4")))
        out.append('<text x="%.0f" y="%d" '
                   'fill="#14141c" font-size="12">'
                   '%s %s</text>'
                   % (x1 + 4, y + 20, r["id"],
                      r["kind"]))
    for i, r in enumerate(req["tacks"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        y = 280 + (i % 2) * 40
        out.append(
            '<rect id="tack-%s" x="%.0f" y="%d" '
            'width="%.0f" height="32" fill="#78aaf0"/>'
            % (r["id"], x1, y, max(x2 - x1, 3)))
        out.append('<text x="%.0f" y="%d" '
                   'fill="#14141c" font-size="12">'
                   '%s %s</text>'
                   % (x1 + 4, y + 20, r["id"],
                      r["kind"]))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">tackdiff %s: %d edits, '
        'diff %.0f%%, %d tacks, decision %s</text>'
        % (req["title"], req["stats"]["edits"],
           100 * req["stats"]["diff_coverage"],
           req["stats"]["tacks"], req["decision"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _tackdiff_kwargs(d):
    return {"fps": d.get("fps", 30),
            "tacks": d.get("tacks"),
            "motifs": d.get("motifs"),
            "decision": d.get("decision", "pending"),
            "export_claimed": d.get(
                "export_claimed", False),
            "probes": d.get("probes"),
            "captions": d.get("captions")}


def _tackdiff_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("tackdiff-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("tackdiff-licence", "error",
            "licence %r is not contract-only "
            "(WeftCut/WeftCut, MIT per GitHub listing, "
            "agent-edit diff contract; house pattern "
            "contract-only, host outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = tackdiff_compile(
            d.get("title"), d.get("checkpoint"),
            d.get("edits"), d.get("duration_s"),
            **_tackdiff_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("tackdiff-invalid-input", "error", str(exc),
            "declare a film the compiler can hold",
            "storyboard")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"edits": st["edits"],
                 "tacks": st["tacks"],
                 "frames": proof["frames"],
                 "diff_coverage": st["diff_coverage"],
                 "decision": proof["decision"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_edits"]:
            add("tackdiff-empty", "error",
                "edits must be declared",
                "declare the timeline diff",
                "storyboard")
        if st["bad_format"]:
            add("tackdiff-format", "error",
                "declared format %s is not sane"
                % (st["bad_format"],),
                "fps 24|25|30|60", "storyboard")
        if st["duplicate_edits"] \
                or st["duplicate_tacks"] \
                or st["duplicate_motifs"]:
            add("tackdiff-duplicate-id", "error",
                "duplicate edit/tack/motif %s %s %s"
                % (st["duplicate_edits"],
                   st["duplicate_tacks"],
                   st["duplicate_motifs"]),
                "one id per row", "diff")
        if st["checkpoint_bad"]:
            add("tackdiff-checkpoint", "error",
                "checkpoint missing, taken after the "
                "session started, or not restorable",
                "checkpoint first, restorable in one "
                "click", "checkpoint")
        if st["bad_edits"] or st["bad_tacks"] \
                or st["bad_motifs"]:
            add("tackdiff-bad-input", "error",
                "bad edit/tack/motif %s %s %s (known "
                "kinds, clip declared, start<end, "
                "added after-only, removed "
                "before-only, modified "
                "before!=after)"
                % (st["bad_edits"], st["bad_tacks"],
                   st["bad_motifs"]),
                "fix the diff rows", "diff")
        if st["outside"]:
            add("tackdiff-outside", "error",
                "edit/tack outside the %.3fs film: %s"
                % (proof["duration_s"], st["outside"]),
                "keep rows inside the duration",
                "storyboard")
        if st["not_undoable"]:
            add("tackdiff-undo", "error",
                "edit(s) missing from the undo "
                "history: %s" % (st["not_undoable"],),
                "every agent edit lands in undo "
                "history", "diff")
        if st["decision_bad"] or st["pending_export"] \
                or st["revert_unrestorable"]:
            add("tackdiff-decision", "error",
                "decision %r is unknown, pending with "
                "export claimed, or revert without a "
                "restorable checkpoint"
                % (proof["decision"],),
                "approve all or revert all before "
                "export", "decision")
        if st["issue_open"]:
            add("tackdiff-tack-issue", "error",
                "unresolved issue tack(s): %s"
                % (st["issue_open"],),
                "resolve pinned issues before "
                "shipping", "tacks")
        if st["motif_nondet"]:
            add("tackdiff-motif", "error",
                "non-deterministic motif(s): %s"
                % (st["motif_nondet"],),
                "same frame, same pixels scrub, "
                "preview and export", "motifs")
        if st["probe_unknown"] or st["probe_outside"]:
            add("tackdiff-unknown-probe", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared edits/tacks inside "
                "the duration", "motifs")
        if st["probe_mismatches"]:
            add("tackdiff-probe-mismatch", "error",
                "probe edit/tack not active at its "
                "time: %s" % (st["probe_mismatches"],),
                "fix edit/tack windows or the probe; "
                "evaluation is deterministic",
                "motifs")
        if st["timeline_outside"]:
            add("tackdiff-timeline-outside", "error",
                "caption outside the %.3fs film: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the duration",
                "totals")
        if st["caption_coverage"] < 0.5:
            add("tackdiff-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "film" % (100 * st["caption_coverage"],),
                "caption at least half the film",
                "totals")
        if st["decision_pending"] \
                and not st["pending_export"]:
            add("tackdiff-decision-pending", "warning",
                "diff decision still pending",
                "approve all or revert all in one "
                "click", "decision")
        if st["question_open"]:
            add("tackdiff-tack-question", "warning",
                "unresolved question tack(s): %s"
                % (st["question_open"],),
                "answer pinned questions", "tacks")
        if st["tack_orphan"]:
            add("tackdiff-tack-orphan", "warning",
                "tack(s) overlapping no edit: %s"
                % (st["tack_orphan"],),
                "pin tacks to changed stretches",
                "tacks")
        if st["unlabelled"]:
            add("tackdiff-unlabelled", "warning",
                "unlabelled row(s) %s"
                % (st["unlabelled"],),
                "label checkpoint, edits, tacks and "
                "motifs", "diff")
        if st["fast_captions"]:
            add("tackdiff-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "totals")
        if complete:
            if rendered != proof:
                add("tackdiff-rendered-mismatch",
                    "error",
                    "rendered tackdiff compile "
                    "differs from tackdiff_compile "
                    "output",
                    "ship tackdiff_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TACKDIFF_STATUSES:
        add("tackdiff-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("tackdiff-output-failed", "error",
            "tackdiff marked failed",
            "recompile the diff; do not ship",
            "declared")
    return findings, complete, verified, facts


def _tackdiff_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "tackdiff", raw, accepted, errors_first=True)


def _tackdiff_evaluate(d):
    return _gate_evaluate(_tackdiff_raw_findings,
                          _tackdiff_apply_accepted, d)


def _tackdiff_normalise(d):
    return _gate_normalise(
        d, "tackdiff",
        ("board", "licence", "title", "checkpoint",
         "edits", "duration_s"),
        _tackdiff_kwargs)


def tackdiff_plan(d):
    """Plan the tackdiff gate. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("tackdiff", _tackdiff_normalise,
                      _tackdiff_evaluate, d)


def tackdiff_check(plan):
    """Validate a tackdiff_plan dict; findings are
    re-derived, never trusted."""
    return _gate_check("tackdiff", "a",
                       _tackdiff_evaluate,
                       tackdiff_coverage, plan)


def tackdiff_report(plan):
    """Gate result + per-code counts for one film."""
    return _gate_report(tackdiff_check, tackdiff_text,
                        plan)


def tackdiff_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("tackdiff", tackdiff_check, plan)


def tackdiff_coverage():
    """The seven tackdiff guarantees, all enforced,
    plus honest pipeline coverage: White Rose
    compiles and evaluates the declared agent-edit
    diff contract itself; the WeftCut host editor
    (MIT per GitHub listing, contract only), its
    MCP session, rendering and host file write stay
    outside."""
    return _gate_coverage(
        TACKDIFF_GUARANTEES,
        [("declared", "covered",
          "storyboard, contract-only licence"),
         ("checkpoint", "covered",
          "before session, restorable"),
         ("diff", "covered",
          "before/after, ranges, undo"),
         ("decision", "covered",
          "approve all or revert all"),
         ("tacks", "covered",
          "note/question/issue stretches"),
         ("motifs", "covered",
          "deterministic, probes"),
         ("totals", "covered",
          "report, captions, sheet, renders")])


def _handler(payload):
    """حكم film.tackdiff على حزمة معلنة.

    بحمولة فيها title وcheckpoint وedits
    وduration_s بلا rendered يُجمَّع العقد هنا
    أولًا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("tackdiff needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("checkpoint") is None \
                or bundle.get("edits") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "tackdiff needs rendered, or "
                "title+checkpoint+edits+duration_s")
        bundle["rendered"] = tackdiff_compile(
            bundle["title"], bundle["checkpoint"],
            bundle["edits"], bundle["duration_s"],
            **_tackdiff_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = tackdiff_report(tackdiff_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة فرق تعديلات الوكيل: نقطة استعادة "
        "قبل الجلسة قابلة للاسترجاع بنقرة، وفرق "
        "خط زمني مضاف/محذوف/معدَّل بتفصيل "
        "قبل/بعد ومديات متأثرة مدمجة وتغطية "
        "مقاسة، وكل تعديل في سجل التراجع، وقرار "
        "اعتماد الكل أو إلغاء الكل، ودبابيس "
        "ملاحظة/سؤال/مشكلة على مديات زمنية، "
        "وموتيفات حتمية إطارًا بإطار، ومجسّات "
        "تعديل/دبوس نشط عند زمن تُتحقق ضد "
        "المحسوب، وورقة PNG وأشرطة SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(tackdiff agent edit diff checkpoint "
        "approve revert tacks motifs undo ship "
        "auditable)",
        "board{name}, licence, title, checkpoint, "
        "edits, duration_s, fps?, tacks?, motifs?, "
        "decision?, export_claimed?, probes?, "
        "captions?, rendered? | "
        "title+checkpoint+edits+duration_s, "
        "accepted?"),
}
