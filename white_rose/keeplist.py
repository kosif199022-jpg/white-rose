"""بوابة قائمة الحفظ لورقة السبرايت (film.keeplist).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``keeplist`` في القلم الحي (run169): عقد
قائمة حفظ لورقة سبرايت مولّدة — علامات معلنة
بمعرف ووسم ونوع (face/body/prop/colour) وعلامات
الوجه أولًا وقائمة مؤكدة قبل الحكم، وكل إطار
بمعرف ووسم وt_s والعلامات الحاضرة وموضع قدم
وخط أرض، والفقد محسوب لكل إطار (القائمة ناقص
الحاضر) مع حصة فقد على كل خلايا إطار×علامة
وفقد وجه مسمّى وانزلاق قدم مؤرضة مقاس مقابل
ميزانية بكسل، وإصلاح الإطار الفاقد من أقرب
إطار احتفظ بكل علاماته المفقودة (التعادل
للأسبق) مع حصة بكسلات غير ملموسة معلنة
ومقاسة، وختم حلقة يغلق بنفس العلامات والقدم
في البيت، ومجسّات {t_s, expect_mark,
expect_present} تُتحقق ضد أقرب إطار محسوب،
وتغطية تعليقات مقاسة. نموذج therwn/limberpix
مدروس منها (MIT per README footer/listings كما
دوّن القلم؛ مهارات وكيل تصلح ما تفقده ورقة
سبرايت نموذج صورة بين الإطارات: فصل الوضعيات
على شبكة بكسل واقتراح قائمة حفظ بعلامات وجه
أولًا للتأكيد وتسمية إطارات تسقط علامة محفوظة
أو تنزلق قدمها وإعادة رسم من أقرب إطار
احتفظ بها؛ عقد فقط، المضيف خارجًا) — لا مضيف
ولا كود ولا نص مهارة ولا فن مضمّن، ولا يُدّعى
أن مهارات المضيف أو كتابة ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث keeplist وlimberpix في white_rose
لم يجد شيئًا): ``film.assetgrid`` إصدارات
أصول، و``film.rigbridge`` تبادل هيكل عظمي،
و``film.cosprite`` دفتر كتابة سبرايت تعاوني؛
لا شيء قبلها قائمة حفظ مؤكدة تُحكم على كل
إطار ورقة بفقد محسوب وإصلاح من أقرب محتفظ
وبرهان بكسلات غير ملموسة وانزلاق قدم وختم
حلقة.

- :func:`keeplist_compile` تجميع العقد.
- :func:`keeplist_at` حالة ورقة عند زمن.
- :func:`keeplist_export_json_text` تصدير JSON.
- :func:`keeplist_export_csv_text` تصدير CSV.
- :func:`keeplist_png_bytes` ورقة شبكة PNG.
- :func:`keeplist_svg_text` شبكة SVG.
- :func:`keeplist_chapters_text` تقرير مجمع
  بنوع العلامة markdown.
- :func:`keeplist_manifest_text` بيان القائمة.
- البوابة ``keeplist_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, marks, frames, duration_s, probes,
  captions, fps, confirmed, loop,
  max_foot_slide_px, min_untouched, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات
  بكود دقيق + سبب.

حد صريح: مضيف limberpix (MIT per README
footer/listings، عقد فقط) ومهاراته وكتابة
ملفات المضيف يبقون خارجًا؛ البوابة تجمّع
وتقيّم وتحكم هنا محليًا.
"""

import csv
import hashlib
import io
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

CAPABILITY = "film.keeplist"

KEEPLIST_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(therwn/limberpix, MIT per README footer/listings; "
     "agent skills fixing what an image model's sprite "
     "sheet loses between frames: key out ground, split "
     "poses onto a pixel grid, propose a keep-list with "
     "face marks first for confirmation, name frames "
     "dropping a kept mark or sliding feet, redraw from "
     "the nearest frame that kept it; house pattern "
     "contract-only, host outside, no code, skill text "
     "or art copied, and a claimed non-contract licence "
     "blocks)"),
    ("marks", "the keep-list is declared and confirmed "
     "before any frame is judged: marks carry id, label "
     "and kind (face/body/prop/colour), face marks come "
     "first, duplicate mark ids block, and an "
     "unconfirmed keep-list blocks shipping"),
    ("frames", "every sprite-sheet frame is declared "
     "with id, label, t_s, the kept marks present, foot "
     "position and ground line; duplicate ids, duplicate "
     "times, unknown marks and frames outside the "
     "duration block, unlabelled frames, unsorted times "
     "and dropped-frame gaps warn"),
    ("losses", "losses are computed, never asserted: "
     "per frame the lost marks are the keep-list minus "
     "the present marks, loss share is measured over "
     "every frame x mark cell, face-mark losses are "
     "named separately, and grounded foot slide beyond "
     "the declared pixel budget is measured per step "
     "(severe slide blocks, any slide warns)"),
    ("repair", "a frame that lost a kept mark must be "
     "repaired from the nearest frame that kept every "
     "lost mark (ties go to the earlier frame): an "
     "unrepaired loss blocks, a wrong repair source "
     "blocks, and the untouched-pixel share of a "
     "repaired frame is declared and measured (below "
     "the declared floor blocks, below 95% warns)"),
    ("loop", "the loop seam is verified: with looping "
     "declared, the first and last frames must present "
     "the same kept marks and the foot must return "
     "within the slide budget, and declared probes "
     "{t_s, expect_mark, expect_present} are verified "
     "against the computed nearest frame"),
    ("exports", "totals are measured: marks by kind, "
     "frames, lost cells and loss share, repaired and "
     "unrepaired frames, foot-slide steps, loop seam, "
     "probes passed, with caption coverage and reading "
     "speed measured and captions under half blocking; "
     "the per-kind report, sheet, SVG, manifest and "
     "export JSON/CSV are compiled deterministically "
     "and hashed"),
)
KEEPLIST_STATUSES = ("completed", "failed")
KEEPLIST_MAX_ITEMS = 65536
KEEPLIST_KINDS = ("face", "body", "prop", "colour")


def _num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("keeplist %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("keeplist %s must be a number"
                         % what)
    if out != out or out in (float("inf"), float("-inf")):
        raise ValueError("keeplist %s must be finite" % what)
    return out


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _state_at(frames, t_s):
    """Computed sheet state at t_s: nearest frame with
    its present/lost kept marks, foot and repair
    source; hashed, deterministic."""
    ordered = sorted(frames, key=lambda r: r["t_s"])
    nearest = min(ordered,
                  key=lambda r: (abs(r["t_s"] - t_s),
                                 r["t_s"])) if ordered else None
    state = {"t_s": round(t_s, 6),
             "frame": nearest["id"] if nearest else None,
             "present": nearest["present"]
             if nearest else None,
             "lost": nearest["lost"] if nearest else None,
             "foot_x": nearest["foot_x"]
             if nearest else None,
             "foot_y": nearest["foot_y"]
             if nearest else None,
             "repaired_from": nearest["repaired_from"]
             if nearest else None}
    state["sha256"] = _digest(state)
    return state


def _duplicates(values):
    counts = {}
    for value in values:
        if value or value == 0:
            counts[value] = counts.get(value, 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _covered_seconds(spans):
    total, current = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if current is None or start > current[1]:
            if current is not None:
                total += current[1] - current[0]
            current = [start, end]
        else:
            current[1] = max(current[1], end)
    if current is not None:
        total += current[1] - current[0]
    return total


def keeplist_compile(title, marks, frames, duration_s,
                     probes=None, captions=None, fps=12,
                     confirmed=True, loop=True,
                     max_foot_slide_px=2.0,
                     min_untouched=0.85):
    """Compile a sprite-sheet keep-list contract: a
    confirmed keep-list of marks (face marks first)
    judged against every sheet frame, computed
    per-frame losses, repair from the nearest frame
    that kept the lost marks with an untouched-pixel
    proof, grounded foot-slide measurement and a
    loop-seam check. Distinct from assetgrid (asset
    versions) and rigbridge (skeletal interchange):
    this compiles what a generated sheet must not
    lose between frames."""
    if not str(title or "").strip():
        raise ValueError("keeplist title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("keeplist duration_s must be > 0")
    for name, value in (("marks", marks),
                        ("frames", frames),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > KEEPLIST_MAX_ITEMS):
            raise ValueError("keeplist %s must be a list"
                             % name)
    fps_n = _num(fps, "fps")
    slide_n = _num(max_foot_slide_px, "max_foot_slide_px")
    untouched_n = _num(min_untouched, "min_untouched")
    bad_format = []
    if fps_n <= 0 or fps_n != int(fps_n):
        bad_format.append("fps")
    if slide_n < 0:
        bad_format.append("max_foot_slide_px")
    if untouched_n < 0 or untouched_n > 1:
        bad_format.append("min_untouched")

    mark_rows, bad_marks = [], []
    for item in marks or []:
        if not isinstance(item, dict):
            raise ValueError("keeplist mark must be a dict")
        mid = str(item.get("id") or "")
        kind = str(item.get("kind") or "")
        if not mid or kind not in KEEPLIST_KINDS:
            bad_marks.append(mid or "?")
        mark_rows.append({"id": mid,
                          "label": str(item.get("label")
                                       or ""),
                          "kind": kind})
    mark_ids = [r["id"] for r in mark_rows if r["id"]]
    mark_set = set(mark_ids)
    kind_of = {r["id"]: r["kind"] for r in mark_rows}
    face_first = bool(mark_rows) and \
        mark_rows[0]["kind"] == "face"
    seen_non_face = False
    for row in mark_rows:
        if row["kind"] == "face" and seen_non_face:
            face_first = False
        if row["kind"] != "face":
            seen_non_face = True
    if not mark_rows:
        face_first = True

    frame_rows, bad_frames, outside = [], [], []
    for item in frames or []:
        if not isinstance(item, dict):
            raise ValueError("keeplist frame must be a dict")
        fid = str(item.get("id") or "")
        t_s = round(_num(item.get("t_s"), "t_s"), 6)
        present_in = item.get("present")
        if not isinstance(present_in, (list, tuple)):
            raise ValueError(
                "keeplist present must be a list")
        present = [str(p) for p in present_in]
        foot_x = _num(item.get("foot_x"), "foot_x")
        foot_y = _num(item.get("foot_y"), "foot_y")
        ground_y = _num(item.get("ground_y", foot_y),
                        "ground_y")
        untouched = _num(item.get("untouched_share", 1.0),
                         "untouched_share")
        bad = bool(set(present) - mark_set) \
            or len(present) != len(set(present)) \
            or not 0 <= untouched <= 1
        if not fid or bad:
            bad_frames.append(fid or "?")
        present_set = set(present) & mark_set
        lost = [m for m in mark_ids if m not in present_set]
        if t_s < 0 or t_s > duration:
            outside.append(fid or "?")
        frame_rows.append({
            "id": fid,
            "label": str(item.get("label") or ""),
            "t_s": t_s,
            "present": [m for m in mark_ids
                        if m in present_set],
            "lost": lost,
            "face_lost": [m for m in lost
                          if kind_of.get(m) == "face"],
            "foot_x": round(foot_x, 6),
            "foot_y": round(foot_y, 6),
            "ground_y": round(ground_y, 6),
            "grounded": foot_y >= ground_y,
            "repaired_from": str(
                item.get("repaired_from") or ""),
            "untouched_share": round(untouched, 6)})
    for index, row in enumerate(frame_rows):
        expected = None
        if row["lost"]:
            keepers = [
                (abs(j - index), j, other["id"])
                for j, other in enumerate(frame_rows)
                if j != index and all(
                    m in other["present"]
                    for m in row["lost"])]
            if keepers:
                expected = min(keepers)[2]
        row["expected_repair"] = expected
        row["repaired"] = bool(
            row["lost"] and row["repaired_from"]
            and row["repaired_from"] == expected)

    duplicate_marks = _duplicates(mark_ids)
    duplicate_frames = _duplicates(
        [r["id"] for r in frame_rows])
    duplicate_times = _duplicates(
        [r["t_s"] for r in frame_rows])
    times = [r["t_s"] for r in frame_rows]
    unsorted = times != sorted(times)
    ordered = sorted(frame_rows, key=lambda r: r["t_s"])
    gaps = [round(b["t_s"] - a["t_s"], 6)
            for a, b in zip(ordered, ordered[1:])]
    frame_interval = 1.0 / fps_n if fps_n > 0 else 0.0
    dropped = sum(1 for g in gaps
                  if frame_interval
                  and g > 2.5 * frame_interval)
    lost_cells = sum(len(r["lost"]) for r in frame_rows)
    cells = len(frame_rows) * len(mark_ids)
    loss_share = round(lost_cells / cells, 6) if cells \
        else 0.0
    unrepaired = [r["id"] for r in frame_rows
                  if r["lost"] and not r["repaired_from"]]
    repair_mismatch = [
        "%s:%s!=%s" % (r["id"], r["repaired_from"],
                       r["expected_repair"])
        for r in frame_rows
        if r["lost"] and r["repaired_from"]
        and r["repaired_from"] != r["expected_repair"]]
    no_keeper = [r["id"] for r in frame_rows
                 if r["lost"]
                 and r["expected_repair"] is None]
    untouched_low = [
        r["id"] for r in frame_rows
        if r["repaired_from"]
        and r["untouched_share"] < untouched_n]
    untouched_warn = [
        r["id"] for r in frame_rows
        if r["repaired_from"]
        and untouched_n <= r["untouched_share"] < 0.95]
    slide_steps, slide_severe = [], []
    for a, b in zip(ordered, ordered[1:]):
        if a["grounded"] and b["grounded"]:
            delta = round(abs(b["foot_x"] - a["foot_x"]), 6)
            if delta > slide_n:
                slide_steps.append(
                    "%s->%s:%spx" % (a["id"], b["id"], delta))
                if delta > 3 * slide_n:
                    slide_severe.append(b["id"])
    seam_mismatch, seam_detail = False, ""
    if loop and len(ordered) >= 2:
        first, last = ordered[0], ordered[-1]
        mark_diff = sorted(
            set(first["present"]) ^ set(last["present"]))
        foot_delta = round(
            abs(last["foot_x"] - first["foot_x"]), 6)
        if mark_diff or foot_delta > slide_n:
            seam_mismatch = True
            seam_detail = "marks %s foot %spx" % (
                mark_diff, foot_delta)
    kind_mix = {kind: sum(1 for r in mark_rows
                          if r["kind"] == kind)
                for kind in KEEPLIST_KINDS}
    labels = {}
    for row in frame_rows:
        if row["label"]:
            labels.setdefault(row["label"].lower(),
                              []).append(row["id"])
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError("keeplist probe must be a dict")
        t_s = round(_num(probe.get("t_s"), "probe t_s"), 6)
        expect = str(probe.get("expect_mark") or "")
        expect_present = bool(probe.get("expect_present",
                                        True))
        row = {"t_s": t_s, "expect_mark": expect,
               "expect_present": expect_present,
               "passed": False, "frame": None,
               "present": None}
        if expect not in mark_set:
            probe_unknown.append(expect or "?")
        elif t_s < 0 or t_s > duration:
            probe_outside.append("%s@%s" % (expect, t_s))
        else:
            state = _state_at(frame_rows, t_s)
            present = expect in (state["present"] or [])
            row.update({"frame": state["frame"],
                        "present": present})
            row["passed"] = present == expect_present
            if not row["passed"]:
                probe_mismatches.append(
                    "%s@%s" % (expect, t_s))
        probe_rows.append(row)
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _num(scene.get("start_s"), "caption start_s")
        end = _num(scene.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        caption_rows.append({"start_s": round(start, 6),
                             "end_s": round(end, 6),
                             "text": text})
        cspans.append((max(start, 0.0), min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(text.split()) / (end - start) > 4:
            fast_captions.append(text[:24])
    probes_passed = sum(1 for r in probe_rows if r["passed"])
    out = {
        "title": str(title), "duration_s": round(duration, 6),
        "fps": int(fps_n) if fps_n > 0 else 0,
        "confirmed": bool(confirmed), "loop": bool(loop),
        "max_foot_slide_px": round(slide_n, 6),
        "min_untouched": round(untouched_n, 6),
        "marks": mark_rows, "frames": frame_rows,
        "probes": probe_rows, "captions": caption_rows,
        "stats": {
            "marks": len(mark_rows), "kind_mix": kind_mix,
            "frames": len(frame_rows), "cells": cells,
            "lost_cells": lost_cells,
            "loss_share": loss_share,
            "face_lost_cells": sum(
                len(r["face_lost"]) for r in frame_rows),
            "frames_with_loss": sum(
                1 for r in frame_rows if r["lost"]),
            "repaired_frames": sum(
                1 for r in frame_rows if r["repaired"]),
            "unrepaired": unrepaired,
            "repair_mismatch": repair_mismatch,
            "no_keeper": no_keeper,
            "untouched_low": untouched_low,
            "untouched_warn": untouched_warn,
            "untouched_min": min(
                [r["untouched_share"] for r in frame_rows
                 if r["repaired_from"]], default=1.0),
            "slide_steps": slide_steps,
            "slide_severe": slide_severe,
            "seam_mismatch": seam_mismatch,
            "seam_detail": seam_detail,
            "face_first": face_first,
            "probes": len(probe_rows),
            "probes_passed": probes_passed,
            "probes_failed": len(probe_rows) - probes_passed,
            "bad_format": bad_format,
            "bad_marks": sorted(set(bad_marks)),
            "bad_frames": sorted(set(bad_frames)),
            "outside": sorted(set(outside)),
            "duplicate_marks": duplicate_marks,
            "duplicate_frames": duplicate_frames,
            "duplicate_times": duplicate_times,
            "probe_mismatches": probe_mismatches,
            "probe_unknown": sorted(set(probe_unknown)),
            "probe_outside": probe_outside,
            "timeline_outside": sorted(set(timeline_outside)),
            "unlabelled": [r["id"] for r in frame_rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "unsorted": unsorted,
            "dropped_gaps": dropped,
            "max_gap_s": max(gaps) if gaps else 0.0,
            "loss_share_high": loss_share > 0.1,
            "caption_coverage": round(
                _covered_seconds(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_frames": not frame_rows,
            "no_marks": not mark_rows,
            "ship_ready": bool(
                frame_rows and mark_rows and confirmed
                and not bad_format and not bad_marks
                and not bad_frames and not outside
                and not duplicate_marks
                and not duplicate_frames
                and not duplicate_times
                and not unrepaired
                and not repair_mismatch
                and not untouched_low
                and not slide_severe
                and not seam_mismatch
                and not probe_mismatches
                and not probe_unknown
                and not probe_outside
                and not timeline_outside)}}
    out["sha256"] = _digest(out)
    return out


def keeplist_at(title, marks, frames, duration_s, t_s,
                **kwargs):
    """Computed sheet state at t_s: nearest frame, its
    present/lost kept marks, foot position and repair
    source, hashed; times outside the duration are
    refused."""
    req = keeplist_compile(title, marks, frames,
                           duration_s, **kwargs)
    t_n = _num(t_s, "t_s")
    if not 0 <= t_n <= req["duration_s"]:
        raise ValueError("t_s %r outside [0, %s]"
                         % (t_s, req["duration_s"]))
    state = _state_at(req["frames"], t_n)
    state["title"] = req["title"]
    state["summary"] = {
        "marks": req["stats"]["marks"],
        "frames": req["stats"]["frames"],
        "lost_cells": req["stats"]["lost_cells"],
        "loss_share": req["stats"]["loss_share"],
        "repaired_frames": req["stats"]["repaired_frames"],
        "probes_passed": req["stats"]["probes_passed"],
        "ship_ready": req["stats"]["ship_ready"]}
    return state


def keeplist_export_json_text(title, marks, frames,
                              duration_s, **kwargs):
    """Keep-list export as JSON text, frames grouped by
    loss state plus every mark, frame and probe row."""
    req = keeplist_compile(title, marks, frames,
                           duration_s, **kwargs)
    st = req["stats"]
    grouped = {
        "clean": [dict(r) for r in req["frames"]
                  if not r["lost"]],
        "repaired": [dict(r) for r in req["frames"]
                     if r["repaired"]],
        "lost": [dict(r) for r in req["frames"]
                 if r["lost"] and not r["repaired"]]}
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "confirmed": req["confirmed"],
               "loop": req["loop"],
               "marks": st["marks"],
               "kind_mix": st["kind_mix"],
               "frames": st["frames"],
               "lost_cells": st["lost_cells"],
               "loss_share": st["loss_share"],
               "repaired_frames": st["repaired_frames"],
               "unrepaired": st["unrepaired"],
               "slide_steps": st["slide_steps"],
               "seam_mismatch": st["seam_mismatch"],
               "probes": st["probes"],
               "probes_passed": st["probes_passed"],
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "mark_rows": req["marks"],
               "by_state": grouped,
               "frame_rows": req["frames"],
               "probe_rows": req["probes"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def keeplist_export_csv_text(title, marks, frames,
                             duration_s, **kwargs):
    """One row per frame as CSV, plus a totals row."""
    payload = json.loads(keeplist_export_json_text(
        title, marks, frames, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["frame", "label", "t_s", "present",
                     "lost", "foot_x", "repaired_from",
                     "untouched_share"])
    for row in payload["frame_rows"]:
        writer.writerow([row["id"], row["label"],
                         row["t_s"],
                         "|".join(row["present"]),
                         "|".join(row["lost"]),
                         row["foot_x"],
                         row["repaired_from"],
                         row["untouched_share"]])
    writer.writerow(["total", payload["fps"],
                     payload["frames"],
                     payload["marks"],
                     payload["lost_cells"],
                     payload["loss_share"],
                     payload["repaired_frames"],
                     payload["probes_passed"]])
    return buffer.getvalue()


def keeplist_chapters_text(title, marks, frames,
                           duration_s, **kwargs):
    """Per-kind report markdown: one heading per mark
    kind present, one line per mark with its loss
    frames, then every probe verdict."""
    req = keeplist_compile(title, marks, frames,
                           duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# keeplist %s %.3fs %dfps"
                % (req["title"], req["duration_s"],
                   req["fps"])]
    for kind in KEEPLIST_KINDS:
        kind_marks = [m for m in req["marks"]
                      if m["kind"] == kind]
        if not kind_marks:
            continue
        out_rows.append("## kind %s (%d marks)"
                        % (kind, len(kind_marks)))
        for mark in kind_marks:
            lost_in = [r["id"] for r in req["frames"]
                       if mark["id"] in r["lost"]]
            out_rows.append(
                "- %s %s lost in %s"
                % (mark["id"], mark["label"],
                   ",".join(lost_in) or "none"))
    for probe in req["probes"]:
        out_rows.append(
            "probe %s@%.3f present %s passed %s"
            % (probe["expect_mark"], probe["t_s"],
               probe["present"], probe["passed"]))
    out_rows.append(
        "frames %d marks %d lost %d/%d (%.1f%%) "
        "repaired %d probes %d/%d captions %.0f%%"
        % (st["frames"], st["marks"], st["lost_cells"],
           st["cells"], 100 * st["loss_share"],
           st["repaired_frames"], st["probes_passed"],
           st["probes"], 100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def keeplist_manifest_text(title, marks, frames,
                           duration_s, **kwargs):
    """Keep-list manifest with every mark/frame/probe
    row."""
    req = keeplist_compile(title, marks, frames,
                           duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# keeplist %s %.3fs %dfps confirmed %s "
                "loop %s marks %d frames %d lost %d "
                "repaired %d probes %d/%d ship %s "
                "captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   req["fps"], req["confirmed"],
                   req["loop"], st["marks"], st["frames"],
                   st["lost_cells"],
                   st["repaired_frames"],
                   st["probes_passed"], st["probes"],
                   st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for mark in req["marks"]:
        out_rows.append("mark %s %s %s"
                        % (mark["id"], mark["kind"],
                           mark["label"]))
    for row in req["frames"]:
        out_rows.append(
            "frame %s %s t %.3fs present %d lost %s "
            "foot %.1f repaired %s untouched %.2f"
            % (row["id"], row["label"], row["t_s"],
               len(row["present"]),
               ",".join(row["lost"]) or "none",
               row["foot_x"],
               row["repaired_from"] or "none",
               row["untouched_share"]))
    for probe in req["probes"]:
        out_rows.append("probe %s@%.3f passed %s"
                        % (probe["expect_mark"],
                           probe["t_s"], probe["passed"]))
    out_rows.append(
        "unrepaired %s slide %s seam %s"
        % (st["unrepaired"] or "none",
           st["slide_steps"] or "none",
           st["seam_detail"] or "ok"))
    return "\n".join(out_rows) + "\n"


def keeplist_png_bytes(title, marks, frames, duration_s,
                       **kwargs):
    """Keep-list sheet: frames x marks grid (present
    green, lost red, repaired amber), foot-slide
    markers, and the computed state at the middle
    time."""
    from PIL import Image, ImageDraw
    req = keeplist_compile(title, marks, frames,
                           duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "keeplist %s: %d marks %d frames %dfps "
              "confirmed %s ship %s"
              % (req["title"], st["marks"], st["frames"],
                 req["fps"], req["confirmed"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "lost %d/%d (%.1f%%) repaired %d "
              "unrepaired %d slide %d probes %d/%d"
              % (st["lost_cells"], st["cells"],
                 100 * st["loss_share"],
                 st["repaired_frames"],
                 len(st["unrepaired"]),
                 len(st["slide_steps"]),
                 st["probes_passed"], st["probes"]),
              fill=(200, 210, 230))
    rows = req["frames"]
    mark_ids = [m["id"] for m in req["marks"]]
    cell_h = 300.0 / max(len(mark_ids), 1)
    for mi, mid in enumerate(mark_ids):
        y = 80.0 + mi * cell_h
        draw.text((30, y), mid[:18],
                  fill=(180, 190, 210))
        for index, row in enumerate(rows):
            x = 180.0 + index * (860.0
                                 / max(len(rows), 1))
            w = 860.0 / max(len(rows), 1)
            if mid in row["present"]:
                colour = (53, 165, 140)
            elif row["repaired"]:
                colour = (233, 196, 106)
            else:
                colour = (231, 111, 81)
            draw.rectangle(
                [x, y, x + max(w - 2, 1),
                 y + max(cell_h - 4, 2)], fill=colour)
    for index, row in enumerate(rows):
        x = 180.0 + index * (860.0 / max(len(rows), 1))
        if any(s.startswith(row["id"] + "->")
               or ("->" + row["id"] + ":") in s
               for s in st["slide_steps"]):
            draw.ellipse([x, 396, x + 10, 406],
                         fill=(240, 240, 245))
        if index % max(1, len(rows) // 12 or 1) == 0:
            draw.text((x, 416), "%.1fs" % row["t_s"],
                      fill=(180, 190, 210))
            draw.text((x, 436), row["id"][:6],
                      fill=(180, 190, 210))
    mid = req["duration_s"] / 2.0
    state = _state_at(rows, mid)
    notes = ["t %.2fs frame %s lost %s repaired %s "
             "captions %.0f%%"
             % (mid, state["frame"],
                ",".join(state["lost"] or []) or "none",
                state["repaired_from"] or "none",
                100 * st["caption_coverage"]),
             "keeplist sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def keeplist_svg_text(title, marks, frames, duration_s,
                      **kwargs):
    """Frames x marks grid as SVG: present green, lost
    red, repaired amber."""
    req = keeplist_compile(title, marks, frames,
                           duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    rows = req["frames"]
    mark_ids = [m["id"] for m in req["marks"]]
    cell_w = 860.0 / max(len(rows), 1)
    cell_h = 300.0 / max(len(mark_ids), 1)
    for mi, mid in enumerate(mark_ids):
        y = 40.0 + mi * cell_h
        out.append(
            '<text x="30" y="%.0f" fill="#b4bed2" '
            'font-size="12">%s</text>' % (y + 12, mid))
        for index, row in enumerate(rows):
            x = 180.0 + index * cell_w
            if mid in row["present"]:
                colour = "#35a58c"
            elif row["repaired"]:
                colour = "#e9c46a"
            else:
                colour = "#e76f51"
            out.append(
                '<rect id="cell-%s-%s" x="%.0f" '
                'y="%.0f" width="%.0f" height="%.0f" '
                'fill="%s"/>'
                % (row["id"], mid, x, y,
                   max(cell_w - 2, 1),
                   max(cell_h - 4, 2), colour))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">keeplist %s: %d marks, '
        '%d frames, lost %d, repaired %d, '
        'probes %d/%d</text>'
        % (req["title"], req["stats"]["marks"],
           req["stats"]["frames"],
           req["stats"]["lost_cells"],
           req["stats"]["repaired_frames"],
           req["stats"]["probes_passed"],
           req["stats"]["probes"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _keeplist_kwargs(d):
    return {"probes": d.get("probes"),
            "captions": d.get("captions"),
            "fps": d.get("fps", 12),
            "confirmed": d.get("confirmed", True),
            "loop": d.get("loop", True),
            "max_foot_slide_px": d.get(
                "max_foot_slide_px", 2.0),
            "min_untouched": d.get("min_untouched", 0.85)}


def _keeplist_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("keeplist-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("keeplist-licence", "error",
            "licence %r is not contract-only "
            "(therwn/limberpix, MIT per README "
            "footer/listings, sprite-sheet keep-list "
            "contract; house pattern contract-only, "
            "host outside, no code or skill text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = keeplist_compile(
            d.get("title"), d.get("marks"),
            d.get("frames"), d.get("duration_s"),
            **_keeplist_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("keeplist-invalid-input", "error", str(exc),
            "declare a keep-list sheet the compiler "
            "can hold", "frames")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"marks": st["marks"],
                 "frames": st["frames"],
                 "lost_cells": st["lost_cells"],
                 "loss_share": st["loss_share"],
                 "repaired_frames": st["repaired_frames"],
                 "probes_passed": st["probes_passed"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_frames"] or st["no_marks"]:
            add("keeplist-empty", "error",
                "marks and frames must be declared",
                "declare the keep-list and the sheet "
                "frames", "frames")
        if st["bad_format"]:
            add("keeplist-format", "error",
                "declared fps/slide/untouched %s is "
                "not sane" % (st["bad_format"],),
                "declare fps, a foot-slide budget and "
                "an untouched floor honestly", "marks")
        if st["duplicate_marks"] or st["duplicate_frames"]:
            add("keeplist-duplicate-id", "error",
                "duplicate mark/frame id %s %s"
                % (st["duplicate_marks"],
                   st["duplicate_frames"]),
                "one id per mark and frame", "frames")
        if st["duplicate_times"]:
            add("keeplist-duplicate-time", "error",
                "duplicate frame time %s"
                % (st["duplicate_times"],),
                "one frame per t", "frames")
        if st["bad_marks"] or st["bad_frames"]:
            add("keeplist-bad-input", "error",
                "bad mark/frame %s %s"
                % (st["bad_marks"], st["bad_frames"]),
                "known kinds, present marks from the "
                "keep-list only, untouched share in "
                "[0,1] on every frame", "marks")
        if st["outside"]:
            add("keeplist-outside", "error",
                "frame outside the %.3fs piece: %s"
                % (proof["duration_s"], st["outside"]),
                "keep frame times inside the duration",
                "frames")
        if not proof["confirmed"]:
            add("keeplist-unconfirmed", "error",
                "keep-list not confirmed",
                "confirm the proposed keep-list (face "
                "marks first) before judging frames",
                "marks")
        if st["unrepaired"]:
            add("keeplist-loss-unrepaired", "error",
                "frame(s) lost a kept mark with no "
                "repair: %s" % (st["unrepaired"],),
                "redraw each lost mark from the "
                "nearest frame that kept it", "repair")
        if st["repair_mismatch"]:
            add("keeplist-repair-source", "error",
                "repair source is not the nearest "
                "keeper: %s" % (st["repair_mismatch"],),
                "repair from the nearest frame that "
                "kept every lost mark", "repair")
        if st["untouched_low"]:
            add("keeplist-untouched-low", "error",
                "repaired frame(s) changed more than "
                "the untouched floor allows: %s"
                % (st["untouched_low"],),
                "leave untouched pixels untouched; "
                "prove it per repaired frame", "repair")
        if st["slide_severe"]:
            add("keeplist-foot-slide", "error",
                "grounded foot slides severely on "
                "frame(s) %s: %s"
                % (st["slide_severe"],
                   st["slide_steps"][:8]),
                "plant the foot; slide stays inside "
                "the declared pixel budget", "losses")
        elif st["slide_steps"]:
            add("keeplist-foot-slide", "warning",
                "grounded foot slide step(s) %s"
                % (st["slide_steps"][:8],),
                "plant the foot; slide stays inside "
                "the declared pixel budget", "losses")
        if st["seam_mismatch"]:
            add("keeplist-loop-seam", "error",
                "loop seam does not close: %s"
                % st["seam_detail"],
                "first and last frames present the "
                "same kept marks with the foot home",
                "loop")
        if st["probe_unknown"] or st["probe_outside"]:
            add("keeplist-unknown-ref", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared marks inside the "
                "duration only", "loop")
        if st["probe_mismatches"]:
            add("keeplist-probe-mismatch", "error",
                "probe(s) whose computed presence "
                "differs from the declared "
                "expectation: %s"
                % (st["probe_mismatches"],),
                "fix the frame marks or the probe; "
                "evaluation is deterministic", "loop")
        if st["timeline_outside"]:
            add("keeplist-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("keeplist-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "exports")
        if st["unlabelled"]:
            add("keeplist-unlabelled", "warning",
                "unlabelled frame(s) %s"
                % (st["unlabelled"],),
                "label every frame", "frames")
        if st["duplicate_label_text"]:
            add("keeplist-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per frame", "frames")
        if st["unsorted"]:
            add("keeplist-unsorted", "warning",
                "frames not declared in time order",
                "declare frames sorted by t_s", "frames")
        if st["dropped_gaps"]:
            add("keeplist-dropped", "warning",
                "%d gap(s) over 2.5 frame intervals "
                "(max %.3fs)"
                % (st["dropped_gaps"], st["max_gap_s"]),
                "declare every sheet frame; fill the "
                "gaps", "frames")
        if not st["face_first"] and not st["no_marks"]:
            add("keeplist-face-not-first", "warning",
                "face marks are not first on the "
                "keep-list",
                "propose face marks first for "
                "confirmation", "marks")
        if st["untouched_warn"]:
            add("keeplist-untouched-warn", "warning",
                "repaired frame(s) under 95%% "
                "untouched: %s" % (st["untouched_warn"],),
                "touch only the lost mark's pixels",
                "repair")
        if st["loss_share_high"]:
            add("keeplist-loss-share-high", "warning",
                "lost %.1f%% of frame x mark cells"
                % (100 * st["loss_share"],),
                "the sheet loses too much; regenerate "
                "or repair more carefully", "losses")
        if st["fast_captions"]:
            add("keeplist-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "exports")
        if complete:
            if rendered != proof:
                add("keeplist-rendered-mismatch", "error",
                    "rendered keeplist compile differs "
                    "from keeplist_compile output",
                    "ship keeplist_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in KEEPLIST_STATUSES:
        add("keeplist-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("keeplist-output-failed", "error",
            "keeplist marked failed",
            "recompile the keep-list sheet; do not ship",
            "declared")
    return findings, complete, verified, facts


def _keeplist_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'keeplist', raw, accepted, errors_first=True)


def _keeplist_evaluate(d):
    return _gate_evaluate(_keeplist_raw_findings,
                          _keeplist_apply_accepted, d)


def _keeplist_normalise(d):
    return _gate_normalise(
        d, 'keeplist',
        ('board', 'licence', 'title', 'marks', 'frames',
         'duration_s'),
        _keeplist_kwargs)


def keeplist_plan(d):
    """Plan the keeplist gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "marks", "frames", "duration_s", "probes",
    "captions", "fps", "confirmed", "loop",
    "max_foot_slide_px", "min_untouched", "rendered":
    <keeplist_compile output>, "status", "accepted":
    [...]}. Ready needs zero errors AND completeness
    AND verification."""
    return _gate_plan("keeplist", _keeplist_normalise,
                      _keeplist_evaluate, d)


def keeplist_check(plan):
    """Validate a :func:`keeplist_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("keeplist", "a",
                       _keeplist_evaluate,
                       keeplist_coverage, plan)


def keeplist_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(keeplist_check, keeplist_text,
                        plan)


def keeplist_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("keeplist", keeplist_check, plan)


def keeplist_coverage():
    """The seven keeplist guarantees, all enforced, plus
    honest pipeline coverage: the Pen compiles and
    evaluates the declared sprite-sheet keep-list
    contract itself (confirmed keep-list, computed
    per-frame losses, nearest-keeper repair with
    untouched-pixel proof, foot slide, loop seam,
    probes, caption coverage); the limberpix host (MIT
    per README footer/listings, contract only), its
    skills and host file write stay outside."""
    return _gate_coverage(
        KEEPLIST_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('marks', 'covered',
          'confirmed keep-list, face first'),
         ('frames', 'covered',
          'id, label, t_s, present, foot'),
         ('losses', 'covered',
          'computed losses, foot slide'),
         ('repair', 'covered',
          'nearest keeper, untouched proof'),
         ('loop', 'covered',
          'seam closes, probes verified'),
         ('exports', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حكم film.keeplist على حزمة معلنة.

    بحمولة فيها title وmarks وframes وduration_s
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "keeplist needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("marks") is None \
                or bundle.get("frames") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "keeplist needs rendered, or "
                "title+marks+frames+duration_s")
        bundle["rendered"] = keeplist_compile(
            bundle["title"], bundle["marks"],
            bundle["frames"], bundle["duration_s"],
            **_keeplist_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = keeplist_report(keeplist_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة قائمة حفظ ورقة السبرايت: عقد "
        "علامات محفوظة بأنواع face وbody وprop "
        "وcolour وعلامات وجه أولًا وقائمة مؤكدة "
        "قبل الحكم وفقد محسوب لكل إطار وحصة "
        "فقد على خلايا إطار×علامة وفقد وجه "
        "مسمّى وإصلاح من أقرب إطار محتفظ بكل "
        "المفقود مع برهان بكسلات غير ملموسة "
        "وانزلاق قدم مؤرضة مقابل ميزانية بكسل "
        "وختم حلقة يغلق ومجسّات حضور علامة "
        "تُتحقق ضد أقرب إطار، وورقة شبكة PNG "
        "ومخطط SVG وتقرير مجمع بالنوع وبيان "
        "وتصدير JSON وCSV قبل الشحن (keeplist "
        "sprite sheet keep list marks face first "
        "confirmed loss repair nearest keeper "
        "untouched foot slide loop seam probe "
        "ship auditable)",
        "board{name}, licence, title, marks, "
        "frames, duration_s, probes?, captions?, "
        "fps?, confirmed?, loop?, "
        "max_foot_slide_px?, min_untouched?, "
        "rendered? | title+marks+frames+duration_s, "
        "accepted?"),
}
