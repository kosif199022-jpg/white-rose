"""بوابة ضمان جودة المسح الحتمي (film.scrubqa).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``scrubqa`` في القلم الحي (run166): عقد
عينات تصيير عند زمن معلن — كل عينة بمعرف ووسم
وt_s وبذرة وهاش إطار وهاش تكرار وحكم
pass/fail/pending وخلية ورقة اتصال، وتطابق
هاش التكرار يثبت الحتمية، وحالة pseudo محسوبة
من البذرة والزمن فقط ومُهشّمة، وشبكة rows x cols
مغطاة كل خلية بعينة واحدة، ومجسّات
{t_s, expect_sample} تُتحقق ضد أقرب عينة محسوبة،
وتصدير fps وحجم وsupersample وفضاء لون محسوب،
وتغطية تعليقات مقاسة. نموذج r1vak/motion-harness
مدروس منها (MIT per aicrier listing كما دوّن
القلم؛ عقد فقط، المضيف خارجًا) — لا مضيف ولا
كود ولا نص مضمّن، ولا يُدّعى أن مُصيِّر المضيف
أو كتابة ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث scrubqa وmotion-harness في white_rose
لم يجد شيئًا): ``film.frameeval`` تقييم إطار
طبقات نقي، و``film.toontime`` جدول توقيت كرتون،
و``film.wordsync`` توقيت كلمات؛ لا شيء قبلها
عينات مسح حتمية بهاش تكرار وورقة اتصال وأحكام
خلايا ومجسّات أقرب عينة.

- :func:`scrubqa_compile` تجميع العقد.
- :func:`scrubqa_at` حالة عند زمن.
- :func:`scrubqa_export_json_text` تصدير JSON.
- :func:`scrubqa_export_csv_text` تصدير CSV.
- :func:`scrubqa_png_bytes` ورقة اتصال PNG.
- :func:`scrubqa_svg_text` خلايا SVG.
- :func:`scrubqa_chapters_text` تقرير ورقة اتصال
  markdown مجمع بالصف.
- :func:`scrubqa_manifest_text` بيان المسح.
- البوابة ``scrubqa_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, samples, duration_s, probes, captions,
  rows, cols, fps, width, height, supersample,
  colour_space, seed, wall_clock, random_unseeded,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف motion-harness (MIT per aicrier
listing، عقد فقط) ومُصيِّره وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا
محليًا.
"""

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

CAPABILITY = "film.scrubqa"

SCRUBQA_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(r1vak/motion-harness, MIT per aicrier listing; "
     "deterministic render-at-time contract, seeded PRNG, "
     "3x3 contact-sheet visual QA loop, supersampled "
     "60fps BT.709 MP4; house pattern contract-only, "
     "host outside, no code or text copied, and a "
     "claimed non-contract licence blocks)"),
    ("samples", "every scrub sample is declared with id, "
     "label, render-at time t_s, seed, frame hash, "
     "repeat hash, verdict pass/fail/pending and contact-"
     "sheet cell; duplicate ids, duplicate times, "
     "malformed samples and samples outside the duration "
     "block, unlabelled samples and unsorted times warn"),
    ("determinism", "rendering the same t twice must "
     "give the identical frame: repeat_hash must equal "
     "hash for every sample, wall-clock and unseeded-"
     "random flags block, the seeded pseudo state at any "
     "t is computed from seed+t alone and hashed, and "
     "declared probes {t_s, expect_sample} are verified "
     "against the computed nearest sample"),
    ("grid", "the contact sheet is a declared rows x "
     "cols grid (default 3x3); every sample names one "
     "unique in-grid cell, duplicate or out-of-grid "
     "cells block, cells left uncovered block, and more "
     "samples than cells block, so the sheet covers the "
     "piece exactly with a verdict per cell"),
    ("verdicts", "each cell carries its sample verdict: "
     "a fail verdict blocks shipping, a pending verdict "
     "blocks shipping until judged, and only an all-pass "
     "sheet is ship-ready; pass/fail/pending counts are "
     "measured, never asserted"),
    ("export", "the export is declared and measured: "
     "fps, width, height, supersample >= 1 and colour "
     "space bt709/srgb/bt2020; supersample below 1, an "
     "unknown colour space or a non-positive size/fps "
     "block, and the supersampled render size and total "
     "frame count are computed"),
    ("exports", "totals are measured: samples, cells "
     "covered, verdict mix, seeds, time span and gaps, "
     "probes passed, export size and frames, with "
     "caption coverage and reading speed measured and "
     "captions under half blocking; the contact-sheet "
     "report grouped by row, sheet, SVG, manifest and "
     "export JSON/CSV are compiled deterministically "
     "and hashed"),
)
SCRUBQA_STATUSES = ("completed", "failed")
SCRUBQA_MAX_ITEMS = 65536
SCRUBQA_VERDICTS = ("pass", "fail", "pending")
SCRUBQA_COLOURS = {"bt709": "bt709", "bt.709": "bt709",
                   "rec709": "bt709", "srgb": "srgb",
                   "s-rgb": "srgb", "bt2020": "bt2020",
                   "bt.2020": "bt2020"}


def _scrubqa_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("scrubqa %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("scrubqa %s must be a number"
                         % what)
    if out != out or out in (float("inf"), float("-inf")):
        raise ValueError("scrubqa %s must be finite" % what)
    return out


def _scrubqa_pseudo(seed, t_s):
    """Seeded pseudo state from seed+t alone: the same
    seed at the same t always gives the same values,
    whatever was rendered before (no wall clock, no
    unseeded randomness)."""
    import hashlib as _hashlib
    digest = _hashlib.sha256(
        ("%r:%.6f" % (seed, t_s)).encode()).hexdigest()
    nums = [int(digest[i:i + 8], 16) / 4294967295.0
            for i in range(0, 32, 8)]
    return {"x": round(nums[0], 6), "y": round(nums[1], 6),
            "angle": round(nums[2] * 360.0, 4),
            "scale": round(0.5 + nums[3], 6),
            "model_hash": digest[:16]}


def _scrubqa_cell(value, rows, cols):
    """Normalise a cell ref (index, [row, col] or
    'row,col') to (index, row, col), or None."""
    try:
        if isinstance(value, (list, tuple)) \
                and len(value) == 2:
            row, col = int(value[0]), int(value[1])
            if 0 <= row < rows and 0 <= col < cols:
                return row * cols + col, row, col
            return None
        if isinstance(value, str) and "," in value:
            row_s, col_s = value.split(",", 1)
            return _scrubqa_cell(
                [int(row_s), int(col_s)], rows, cols)
        index = int(_scrubqa_num(value, "cell"))
        if 0 <= index < rows * cols:
            return index, index // cols, index % cols
    except (TypeError, ValueError):
        return None
    return None


def _scrubqa_state(samples, t_s):
    """Computed scrub state at one t: the active sample
    (latest at or before t), the nearest sample, its
    cell and the seeded pseudo values, hashed."""
    import hashlib as _hashlib
    import json as _json
    ordered = sorted(samples, key=lambda r: r["t_s"])
    active = None
    for row in ordered:
        if row["t_s"] <= t_s:
            active = row
    if active is None and ordered:
        active = ordered[0]
    nearest = min(ordered,
                  key=lambda r: (abs(r["t_s"] - t_s),
                                 r["t_s"])) if ordered else None
    state = {"t_s": round(t_s, 6),
             "active": active["id"] if active else None,
             "nearest": nearest["id"] if nearest else None,
             "cell": active["cell"] if active else None,
             "row": active["row"] if active else None,
             "col": active["col"] if active else None,
             "verdict": active["verdict"] if active else None,
             "seed": active["seed"] if active else None,
             "pseudo": _scrubqa_pseudo(
                 active["seed"], t_s) if active else None}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def scrubqa_compile(title, samples, duration_s,
                    probes=None, captions=None, rows=3,
                    cols=3, fps=60, width=1080,
                    height=1920, supersample=2,
                    colour_space="bt709", seed=1,
                    wall_clock=False,
                    random_unseeded=False):
    """Compile a deterministic scrub-QA contract:
    sampled render-at times with repeat-hash identity,
    seeded randomness declared, a rows x cols contact
    sheet covering every cell with a per-cell verdict,
    probes verified against the computed nearest
    sample, and a declared supersampled colour-space
    export. Distinct from frameeval (pure frame
    evaluation), determinism/seek_t_contract (adjacent
    contracts) and studio_review (contact-sheet notes):
    this compiles the scrub-QA loop itself."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("scrubqa title required")
    duration = _scrubqa_num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("scrubqa duration_s must be > 0")
    for name, value in (("samples", samples),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > SCRUBQA_MAX_ITEMS):
            raise ValueError("scrubqa %s must be a list"
                             % name)
    fps_n = _scrubqa_num(fps, "fps")
    width_n = _scrubqa_num(width, "width")
    height_n = _scrubqa_num(height, "height")
    rows_n = _scrubqa_num(rows, "rows")
    cols_n = _scrubqa_num(cols, "cols")
    super_n = _scrubqa_num(supersample, "supersample")
    colour = SCRUBQA_COLOURS.get(
        str(colour_space or "").strip().lower())
    bad_format = []
    if fps_n <= 0 or fps_n != int(fps_n):
        bad_format.append("fps")
    if width_n <= 0 or height_n <= 0:
        bad_format.append("size")
    if rows_n <= 0 or rows_n != int(rows_n) \
            or cols_n <= 0 or cols_n != int(cols_n):
        bad_format.append("grid")
    if super_n < 1:
        bad_format.append("supersample")
    if colour is None:
        bad_format.append("colour_space")
    rows_i = int(rows_n) if rows_n > 0 else 0
    cols_i = int(cols_n) if cols_n > 0 else 0
    cells_total = rows_i * cols_i
    sample_rows, bad_samples = [], []
    nondeterministic, outside = [], []
    if wall_clock:
        nondeterministic.append("wall_clock")
    if random_unseeded:
        nondeterministic.append("random_unseeded")
    for item in samples or []:
        if not isinstance(item, dict):
            raise ValueError("scrubqa sample must be a dict")
        sid = str(item.get("id") or "")
        t_s = round(_scrubqa_num(item.get("t_s"), "t_s"), 6)
        seed_v = item.get("seed", seed)
        verdict = str(item.get("verdict") or "pending") \
            .strip().lower()
        frame_hash = str(item.get("hash") or "")
        repeat_hash = str(item.get("repeat_hash") or "")
        cell = _scrubqa_cell(item.get("cell"),
                             rows_i, cols_i) \
            if cells_total else None
        seed_ok = isinstance(seed_v, int) \
            and not isinstance(seed_v, bool)
        if (not sid or not seed_ok
                or verdict not in SCRUBQA_VERDICTS
                or not frame_hash or not repeat_hash
                or cell is None):
            bad_samples.append(sid or "?")
        if frame_hash and repeat_hash \
                and frame_hash != repeat_hash:
            nondeterministic.append(sid or "?")
        if item.get("wall_clock"):
            nondeterministic.append("%s:wall_clock" % sid)
        if item.get("random_unseeded"):
            nondeterministic.append(
                "%s:random_unseeded" % sid)
        if t_s < 0 or t_s > duration:
            outside.append(sid or "?")
        index, row, col = cell if cell else (-1, -1, -1)
        sample_rows.append({
            "id": sid,
            "label": str(item.get("label") or ""),
            "t_s": t_s,
            "seed": seed_v if seed_ok else None,
            "hash": frame_hash,
            "repeat_hash": repeat_hash,
            "repeat_match": bool(frame_hash)
            and frame_hash == repeat_hash,
            "verdict": verdict,
            "cell": index, "row": row, "col": col,
            "pseudo": _scrubqa_pseudo(seed_v, t_s)
            if seed_ok else None})
    by_id = {r["id"]: r for r in sample_rows if r["id"]}

    def _dups(values):
        seen = {}
        for value in values:
            if value or value == 0:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    duplicate_samples = _dups(
        [r["id"] for r in sample_rows])
    duplicate_times = _dups(
        [r["t_s"] for r in sample_rows])
    duplicate_cells = _dups(
        [r["cell"] for r in sample_rows if r["cell"] >= 0])
    covered = sorted({r["cell"] for r in sample_rows
                      if r["cell"] >= 0})
    uncovered = [c for c in range(cells_total)
                 if c not in covered]
    times = [r["t_s"] for r in sample_rows]
    unsorted = times != sorted(times)
    ordered_times = sorted(times)
    gaps = [round(b - a, 6) for a, b in
            zip([0.0] + ordered_times,
                ordered_times + [duration])]
    max_gap = max(gaps) if gaps else duration
    labels = {}
    for row in sample_rows:
        if row["label"]:
            labels.setdefault(row["label"].lower(),
                              []).append(row["id"])
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError("scrubqa probe must be a dict")
        t_s = round(_scrubqa_num(probe.get("t_s"),
                                 "probe t_s"), 6)
        expect = str(probe.get("expect_sample") or "")
        row = {"t_s": t_s, "expect_sample": expect,
               "passed": False, "nearest": None,
               "active": None, "cell": None}
        if expect not in by_id:
            probe_unknown.append(expect or "?")
        elif t_s < 0 or t_s > duration:
            probe_outside.append("%s@%s" % (expect, t_s))
        else:
            state = _scrubqa_state(sample_rows, t_s)
            row.update({"nearest": state["nearest"],
                        "active": state["active"],
                        "cell": state["cell"]})
            row["passed"] = state["nearest"] == expect
            if not row["passed"]:
                probe_mismatches.append(
                    "%s@%s" % (expect, t_s))
        probe_rows.append(row)
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _scrubqa_num(scene.get("start_s"),
                             "caption start_s")
        end = _scrubqa_num(scene.get("end_s"),
                           "caption end_s")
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

    def _union(spans):
        covered_s, cur = 0.0, None
        for start, end in sorted(spans):
            if end <= start:
                continue
            if cur is None or start > cur[1]:
                if cur is not None:
                    covered_s += cur[1] - cur[0]
                cur = [start, end]
            else:
                cur[1] = max(cur[1], end)
        if cur is not None:
            covered_s += cur[1] - cur[0]
        return covered_s

    verdict_mix = {name: sum(
        1 for r in sample_rows if r["verdict"] == name)
        for name in SCRUBQA_VERDICTS}
    row_rollup = {}
    for row_i in range(rows_i):
        mine = [r for r in sample_rows if r["row"] == row_i]
        row_rollup[str(row_i)] = {
            "samples": len(mine),
            "pass": sum(1 for r in mine
                        if r["verdict"] == "pass"),
            "fail": sum(1 for r in mine
                        if r["verdict"] == "fail"),
            "pending": sum(1 for r in mine
                           if r["verdict"] == "pending")}
    probes_passed = sum(1 for r in probe_rows if r["passed"])
    out = {
        "title": str(title), "duration_s": round(duration, 6),
        "rows": rows_i, "cols": cols_i,
        "fps": int(fps_n), "width": int(width_n),
        "height": int(height_n),
        "supersample": round(super_n, 6),
        "colour_space": colour,
        "render_width": int(round(width_n * super_n)),
        "render_height": int(round(height_n * super_n)),
        "total_frames": int(round(duration * fps_n))
        if fps_n > 0 else 0,
        "seed": seed,
        "samples": sample_rows, "probes": probe_rows,
        "captions": caption_rows,
        "stats": {
            "samples": len(sample_rows),
            "cells_total": cells_total,
            "cells_covered": len(covered),
            "uncovered_cells": uncovered,
            "verdict_mix": verdict_mix,
            "seeds": sorted({r["seed"] for r in sample_rows
                             if r["seed"] is not None}),
            "repeat_matches": sum(
                1 for r in sample_rows if r["repeat_match"]),
            "time_span": [min(times), max(times)]
            if times else [],
            "max_gap_s": round(max_gap, 6),
            "row_rollup": row_rollup,
            "probes": len(probe_rows),
            "probes_passed": probes_passed,
            "probes_failed": len(probe_rows) - probes_passed,
            "bad_format": bad_format,
            "bad_samples": sorted(set(bad_samples)),
            "nondeterministic": sorted(
                set(nondeterministic)),
            "outside": sorted(set(outside)),
            "duplicate_samples": duplicate_samples,
            "duplicate_times": duplicate_times,
            "duplicate_cells": duplicate_cells,
            "grid_overflow": len(sample_rows) > cells_total
            if cells_total else bool(sample_rows),
            "verdict_fail": [r["id"] for r in sample_rows
                             if r["verdict"] == "fail"],
            "verdict_pending": [r["id"] for r in sample_rows
                                if r["verdict"] == "pending"],
            "probe_mismatches": probe_mismatches,
            "probe_unknown": sorted(set(probe_unknown)),
            "probe_outside": probe_outside,
            "timeline_outside": sorted(set(timeline_outside)),
            "unlabelled": [r["id"] for r in sample_rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "unsorted": unsorted,
            "sparse": bool(sample_rows)
            and max_gap > duration / 3.0,
            "caption_coverage": round(
                _union(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_samples": not sample_rows,
            "ship_ready": bool(
                sample_rows and not bad_format
                and not bad_samples
                and not nondeterministic and not outside
                and not duplicate_samples
                and not duplicate_times
                and not duplicate_cells and not uncovered
                and not verdict_mix["fail"]
                and not verdict_mix["pending"]
                and not probe_mismatches
                and not probe_unknown
                and not probe_outside
                and not timeline_outside)}}
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def scrubqa_at(title, samples, duration_s, t_s, **kwargs):
    """Computed scrub state at one t: active and nearest
    sample, contact-sheet cell, verdict and the seeded
    pseudo values from seed+t, hashed; times outside
    the duration are refused. Scrubbing to the same t
    twice, or after other times, returns the identical
    state."""
    req = scrubqa_compile(title, samples, duration_s,
                          **kwargs)
    t_n = _scrubqa_num(t_s, "t_s")
    if not 0 <= t_n <= req["duration_s"]:
        raise ValueError("t_s %r outside [0, %s]"
                         % (t_s, req["duration_s"]))
    state = _scrubqa_state(req["samples"], t_n)
    state["title"] = req["title"]
    state["summary"] = {
        "samples": req["stats"]["samples"],
        "cells_covered": req["stats"]["cells_covered"],
        "cells_total": req["stats"]["cells_total"],
        "verdict_mix": req["stats"]["verdict_mix"],
        "probes_passed": req["stats"]["probes_passed"],
        "ship_ready": req["stats"]["ship_ready"]}
    return state


def scrubqa_export_json_text(title, samples, duration_s,
                             **kwargs):
    """Scrub-QA export as JSON text, samples grouped by
    contact-sheet row plus every sample and probe row."""
    import json as _json
    req = scrubqa_compile(title, samples, duration_s,
                          **kwargs)
    st = req["stats"]
    grouped = {row: [dict(r) for r in req["samples"]
                     if str(r["row"]) == row]
               for row in sorted(st["row_rollup"])}
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "rows": req["rows"], "cols": req["cols"],
               "fps": req["fps"],
               "supersample": req["supersample"],
               "colour_space": req["colour_space"],
               "render_width": req["render_width"],
               "render_height": req["render_height"],
               "total_frames": req["total_frames"],
               "samples": st["samples"],
               "cells_covered": st["cells_covered"],
               "cells_total": st["cells_total"],
               "verdict_mix": st["verdict_mix"],
               "probes": st["probes"],
               "probes_passed": st["probes_passed"],
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "by_row": grouped,
               "sample_rows": req["samples"],
               "probe_rows": req["probes"]}
    return _json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def scrubqa_export_csv_text(title, samples, duration_s,
                            **kwargs):
    """One row per sample as CSV, plus a totals row."""
    import csv as _csv
    import io as _io
    import json as _json
    payload = _json.loads(scrubqa_export_json_text(
        title, samples, duration_s, **kwargs))
    buffer = _io.StringIO()
    writer = _csv.writer(buffer, lineterminator="\n")
    writer.writerow(["sample", "label", "t_s", "seed",
                     "cell", "verdict", "hash",
                     "repeat_match"])
    for row in payload["sample_rows"]:
        writer.writerow([row["id"], row["label"],
                         row["t_s"], row["seed"],
                         row["cell"], row["verdict"],
                         row["hash"], row["repeat_match"]])
    writer.writerow(["total", payload["fps"],
                     payload["samples"],
                     payload["cells_covered"],
                     payload["cells_total"],
                     payload["verdict_mix"]["pass"],
                     payload["probes_passed"],
                     payload["probes"]])
    return buffer.getvalue()


def scrubqa_chapters_text(title, samples, duration_s,
                          **kwargs):
    """Contact-sheet report markdown grouped by grid
    row: one heading per row, one line per cell naming
    its sample, time, seed and verdict, then every
    probe verdict."""
    req = scrubqa_compile(title, samples, duration_s,
                          **kwargs)
    st = req["stats"]
    out_rows = ["# scrubqa contact sheet %s %dx%d"
                % (req["title"], req["rows"], req["cols"])]
    for row_i in sorted(st["row_rollup"]):
        roll = st["row_rollup"][row_i]
        out_rows.append(
            "## row %s (%d samples, %d pass, %d fail, "
            "%d pending)"
            % (row_i, roll["samples"], roll["pass"],
               roll["fail"], roll["pending"]))
        for row in req["samples"]:
            if str(row["row"]) != row_i:
                continue
            out_rows.append(
                "- cell %d %s %s t %.3fs seed %s %s "
                "hash %s repeat %s"
                % (row["cell"], row["id"], row["label"],
                   row["t_s"], row["seed"],
                   row["verdict"], row["hash"],
                   row["repeat_match"]))
    for probe in req["probes"]:
        out_rows.append(
            "probe %s@%.3f nearest %s passed %s"
            % (probe["expect_sample"], probe["t_s"],
               probe["nearest"], probe["passed"]))
    out_rows.append(
        "samples %d cells %d/%d pass %d fail %d "
        "pending %d probes %d/%d captions %.0f%%"
        % (st["samples"], st["cells_covered"],
           st["cells_total"], st["verdict_mix"]["pass"],
           st["verdict_mix"]["fail"],
           st["verdict_mix"]["pending"],
           st["probes_passed"], st["probes"],
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def scrubqa_manifest_text(title, samples, duration_s,
                          **kwargs):
    """Scrub-QA manifest with every sample/probe row."""
    req = scrubqa_compile(title, samples, duration_s,
                          **kwargs)
    st = req["stats"]
    out_rows = ["# scrubqa %s %.3fs grid %dx%d cells "
                "%d/%d samples %d pass %d fail %d "
                "pending %d probes %d/%d export %dfps "
                "%dx%d x%s %s ship %s captions %.0f%% "
                "sha %s"
                % (req["title"], req["duration_s"],
                   req["rows"], req["cols"],
                   st["cells_covered"], st["cells_total"],
                   st["samples"],
                   st["verdict_mix"]["pass"],
                   st["verdict_mix"]["fail"],
                   st["verdict_mix"]["pending"],
                   st["probes_passed"], st["probes"],
                   req["fps"], req["render_width"],
                   req["render_height"],
                   req["supersample"],
                   req["colour_space"], st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for row in req["samples"]:
        out_rows.append(
            "sample %s %s t %.3fs seed %s cell %d %s "
            "hash %s repeat %s"
            % (row["id"], row["label"], row["t_s"],
               row["seed"], row["cell"], row["verdict"],
               row["hash"], row["repeat_match"]))
    for probe in req["probes"]:
        out_rows.append("probe %s@%.3f passed %s"
                        % (probe["expect_sample"],
                           probe["t_s"], probe["passed"]))
    out_rows.append(
        "nondeterministic %s uncovered %s fail %s "
        "pending %s probe-mismatch %s"
        % (st["nondeterministic"] or "none",
           st["uncovered_cells"] or "none",
           st["verdict_fail"] or "none",
           st["verdict_pending"] or "none",
           st["probe_mismatches"] or "none"))
    return "\n".join(out_rows) + "\n"


def scrubqa_png_bytes(title, samples, duration_s, **kwargs):
    """Contact sheet: one cell per grid position,
    coloured by verdict, with the computed state at
    the middle time."""
    import io as _io
    from PIL import Image, ImageDraw
    req = scrubqa_compile(title, samples, duration_s,
                          **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "scrubqa %s: grid %dx%d cells %d/%d "
              "samples %d ship %s"
              % (req["title"], req["rows"], req["cols"],
                 st["cells_covered"], st["cells_total"],
                 st["samples"], st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "pass %d fail %d pending %d probes %d/%d "
              "export %dfps %dx%d x%s %s"
              % (st["verdict_mix"]["pass"],
                 st["verdict_mix"]["fail"],
                 st["verdict_mix"]["pending"],
                 st["probes_passed"], st["probes"],
                 req["fps"], req["render_width"],
                 req["render_height"],
                 req["supersample"], req["colour_space"]),
              fill=(200, 210, 230))
    colours = {"pass": (53, 165, 140),
               "fail": (231, 111, 81),
               "pending": (233, 196, 106)}
    by_cell = {r["cell"]: r for r in req["samples"]}
    cell_w = 1040.0 / max(req["cols"], 1)
    cell_h = 300.0 / max(req["rows"], 1)
    for index in range(st["cells_total"]):
        row_i, col_i = divmod(index, max(req["cols"], 1))
        x = 30.0 + col_i * cell_w
        y = 80.0 + row_i * cell_h
        sample = by_cell.get(index)
        fill = colours.get(sample["verdict"],
                           (90, 100, 128)) if sample \
            else (60, 60, 72)
        draw.rectangle([x, y, x + cell_w - 8,
                        y + cell_h - 8], fill=fill)
        if sample:
            draw.text((x + 6, y + 8),
                      "cell %d %s" % (index,
                                      sample["id"][:12]),
                      fill=(24, 24, 32))
            draw.text((x + 6, y + 30),
                      "t %.2fs seed %s" % (sample["t_s"],
                                           sample["seed"]),
                      fill=(24, 24, 32))
            draw.text((x + 6, y + 52),
                      "%s %s" % (sample["verdict"],
                                 sample["label"][:16]),
                      fill=(24, 24, 32))
    mid = req["duration_s"] / 2.0
    state = _scrubqa_state(req["samples"], mid)
    notes = ["t %.2fs active %s nearest %s cell %s "
             "captions %.0f%%"
             % (mid, state["active"], state["nearest"],
                state["cell"],
                100 * st["caption_coverage"]),
             "scrubqa sha %s" % req["sha256"][:16]]
    y = 516
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def scrubqa_svg_text(title, samples, duration_s, **kwargs):
    """Contact-sheet cells coloured by verdict as SVG."""
    req = scrubqa_compile(title, samples, duration_s,
                          **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    colours = {"pass": "#35a58c", "fail": "#e76f51",
               "pending": "#e9c46a"}
    cell_w = 1040.0 / max(req["cols"], 1)
    cell_h = 300.0 / max(req["rows"], 1)
    for row in req["samples"]:
        x = 30.0 + row["col"] * cell_w
        y = 40.0 + row["row"] * cell_h
        out.append(
            '<rect id="sample-%s" x="%.0f" y="%.0f" '
            'width="%.0f" height="%.0f" fill="%s"/>'
            % (row["id"], x, y, cell_w - 8, cell_h - 8,
               colours.get(row["verdict"], "#5a6480")))
        out.append(
            '<text x="%.0f" y="%.0f" fill="#f0f0f5" '
            'font-size="12">%s t %.2fs</text>'
            % (x + 4, y + cell_h + 14, row["id"][:12],
               row["t_s"]))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">scrubqa %s: %dx%d, %d samples, '
        'probes %d/%d</text>'
        % (req["title"], req["rows"], req["cols"],
           req["stats"]["samples"],
           req["stats"]["probes_passed"],
           req["stats"]["probes"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _scrubqa_kwargs(d):
    return {"probes": d.get("probes"),
            "captions": d.get("captions"),
            "rows": d.get("rows", 3),
            "cols": d.get("cols", 3),
            "fps": d.get("fps", 60),
            "width": d.get("width", 1080),
            "height": d.get("height", 1920),
            "supersample": d.get("supersample", 2),
            "colour_space": d.get("colour_space", "bt709"),
            "seed": d.get("seed", 1),
            "wall_clock": d.get("wall_clock", False),
            "random_unseeded": d.get("random_unseeded",
                                     False)}


def _scrubqa_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("scrubqa-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("scrubqa-licence", "error",
            "licence %r is not contract-only "
            "(r1vak/motion-harness, MIT per aicrier "
            "listing, deterministic scrub-QA contract; "
            "house pattern contract-only, host outside, "
            "no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = scrubqa_compile(
            d.get("title"), d.get("samples"),
            d.get("duration_s"), **_scrubqa_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("scrubqa-invalid-input", "error", str(exc),
            "declare a scrub-QA sheet the compiler "
            "can hold", "samples")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"samples": st["samples"],
                 "cells_covered": st["cells_covered"],
                 "cells_total": st["cells_total"],
                 "verdict_mix": st["verdict_mix"],
                 "probes_passed": st["probes_passed"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_samples"]:
            add("scrubqa-empty", "error",
                "samples must be declared",
                "declare the scrub samples", "samples")
        if st["bad_format"]:
            add("scrubqa-format", "error",
                "declared grid/fps/size/supersample/"
                "colour %s is not sane"
                % (st["bad_format"],),
                "declare rows, cols, fps, width, height, "
                "supersample >= 1 and a known colour "
                "space honestly", "export")
        if st["duplicate_samples"]:
            add("scrubqa-duplicate-id", "error",
                "duplicate sample id %s"
                % (st["duplicate_samples"],),
                "one id per sample", "samples")
        if st["duplicate_times"]:
            add("scrubqa-duplicate-time", "error",
                "duplicate render-at time %s"
                % (st["duplicate_times"],),
                "one sample per t", "samples")
        if st["bad_samples"]:
            add("scrubqa-bad-input", "error",
                "bad sample %s" % (st["bad_samples"],),
                "seed, hash, repeat hash, verdict "
                "pass/fail/pending and an in-grid cell "
                "on every sample", "samples")
        if st["nondeterministic"]:
            add("scrubqa-nondeterministic", "error",
                "repeat render differs or wall-clock/"
                "unseeded randomness declared: %s"
                % (st["nondeterministic"],),
                "same t must render identically; seed "
                "all randomness", "determinism")
        if st["duplicate_cells"] or st["grid_overflow"]:
            add("scrubqa-grid-duplicate", "error",
                "duplicate contact-sheet cell %s "
                "overflow %s"
                % (st["duplicate_cells"],
                   st["grid_overflow"]),
                "one sample per cell; enlarge the grid",
                "grid")
        if st["uncovered_cells"] and not st["no_samples"]:
            add("scrubqa-grid-uncovered", "error",
                "contact-sheet cell(s) uncovered: %s"
                % (st["uncovered_cells"],),
                "sample every cell of the grid", "grid")
        if st["outside"]:
            add("scrubqa-outside", "error",
                "sample outside the %.3fs piece: %s"
                % (proof["duration_s"], st["outside"]),
                "keep render-at times inside the "
                "duration", "samples")
        if st["verdict_fail"]:
            add("scrubqa-verdict-fail", "error",
                "cell verdict fail: %s"
                % (st["verdict_fail"],),
                "fix the frame and re-scrub", "verdicts")
        if st["verdict_pending"]:
            add("scrubqa-verdict-pending", "error",
                "cell verdict still pending: %s"
                % (st["verdict_pending"],),
                "judge every cell before shipping",
                "verdicts")
        if st["probe_unknown"] or st["probe_outside"]:
            add("scrubqa-unknown-ref", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared samples inside the "
                "duration only", "determinism")
        if st["probe_mismatches"]:
            add("scrubqa-probe-mismatch", "error",
                "probe(s) whose computed nearest sample "
                "differs from the declared expectation: "
                "%s" % (st["probe_mismatches"],),
                "fix the sample times or the probe "
                "expectation; evaluation is deterministic",
                "determinism")
        if st["timeline_outside"]:
            add("scrubqa-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("scrubqa-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "exports")
        if st["unlabelled"]:
            add("scrubqa-unlabelled", "warning",
                "unlabelled sample(s) %s"
                % (st["unlabelled"],),
                "label every sample", "samples")
        if st["duplicate_label_text"]:
            add("scrubqa-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per sample", "samples")
        if st["unsorted"]:
            add("scrubqa-unsorted", "warning",
                "samples not declared in time order",
                "declare samples sorted by t_s",
                "samples")
        if st["sparse"]:
            add("scrubqa-sparse", "warning",
                "largest scrub gap %.3fs is over a "
                "third of the piece" % st["max_gap_s"],
                "sample the piece more evenly", "samples")
        if st["fast_captions"]:
            add("scrubqa-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "exports")
        if complete:
            if rendered != proof:
                add("scrubqa-rendered-mismatch", "error",
                    "rendered scrubqa compile differs "
                    "from scrubqa_compile output",
                    "ship scrubqa_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SCRUBQA_STATUSES:
        add("scrubqa-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("scrubqa-output-failed", "error",
            "scrubqa marked failed",
            "recompile the scrub-QA sheet; do not ship",
            "declared")
    return findings, complete, verified, facts


def _scrubqa_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'scrubqa', raw, accepted, errors_first=True)


def _scrubqa_evaluate(d):
    return _gate_evaluate(_scrubqa_raw_findings,
                          _scrubqa_apply_accepted, d)


def _scrubqa_normalise(d):
    return _gate_normalise(
        d, 'scrubqa',
        ('board', 'licence', 'title', 'samples',
         'duration_s'),
        _scrubqa_kwargs)


def scrubqa_plan(d):
    """Plan the scrubqa gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "samples", "duration_s", "probes", "captions",
    "rows", "cols", "fps", "width", "height",
    "supersample", "colour_space", "seed",
    "wall_clock", "random_unseeded", "rendered":
    <scrubqa_compile output>, "status", "accepted":
    [...]}. Ready needs zero errors AND completeness
    AND verification."""
    return _gate_plan("scrubqa", _scrubqa_normalise,
                      _scrubqa_evaluate, d)


def scrubqa_check(plan):
    """Validate a :func:`scrubqa_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("scrubqa", "a", _scrubqa_evaluate,
                       scrubqa_coverage, plan)


def scrubqa_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(scrubqa_check, scrubqa_text, plan)


def scrubqa_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("scrubqa", scrubqa_check, plan)


def scrubqa_coverage():
    """The seven scrubqa guarantees, all enforced, plus
    honest pipeline coverage: the Pen compiles and
    evaluates the declared deterministic scrub-QA
    contract itself (sampled render-at times, repeat-
    hash identity, seeded pseudo state, contact-sheet
    grid coverage, per-cell verdicts, probes, export
    declaration, caption coverage); the motion-harness
    host (MIT per aicrier listing, contract only), its
    renderer and host file write stay outside."""
    return _gate_coverage(
        SCRUBQA_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('samples', 'covered',
          'id, label, t_s, seed, cell'),
         ('determinism', 'covered',
          'repeat hash, seeded pseudo, probes'),
         ('grid', 'covered',
          'rows x cols, every cell covered'),
         ('verdicts', 'covered',
          'pass/fail/pending per cell'),
         ('export', 'covered',
          'fps, size, supersample, colour'),
         ('exports', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حكم film.scrubqa على حزمة معلنة.

    بحمولة فيها title وsamples وduration_s بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "scrubqa needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("samples") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "scrubqa needs rendered, or "
                "title+samples+duration_s")
        bundle["rendered"] = scrubqa_compile(
            bundle["title"], bundle["samples"],
            bundle["duration_s"],
            **_scrubqa_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = scrubqa_report(scrubqa_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة ضمان جودة المسح الحتمي: عقد "
        "عينات تصيير عند زمن معلن ببذرة وهاش "
        "إطار وهاش تكرار متطابق وحكم "
        "pass وfail وpending لكل خلية في ورقة "
        "اتصال rows x cols مغطاة بالكامل وحالة "
        "pseudo محسوبة من البذرة والزمن ومجسّات "
        "أقرب عينة تُتحقق وتصدير fps وحجم "
        "وsupersample وفضاء لون محسوب، وورقة "
        "اتصال PNG ومخطط SVG وتقرير مجمع بالصف "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(scrubqa deterministic scrub QA "
        "render-at-time seed repeat hash contact "
        "sheet grid verdict pass fail pending "
        "probe supersample bt709 ship auditable)",
        "board{name}, licence, title, samples, "
        "duration_s, probes?, captions?, rows?, "
        "cols?, fps?, width?, height?, "
        "supersample?, colour_space?, seed?, "
        "wall_clock?, random_unseeded?, rendered? "
        "| title+samples+duration_s, accepted?"),
}
