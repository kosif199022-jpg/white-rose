"""بوابة لوحة اللقطات على طريقة Git ‏(film.gitboard).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``gitboard`` في القلم الحي (run147): لقطات
معلنة بمعرّف وعنوان وبداية ونهاية تُبلّط الخط
الزمني، ولكل لقطة محاولات (takes) معلنة بفرع
``cell/<shot>/take-N`` ودرجة واستمرارية (قيمة
منطقية أو درجة 0..1) وحالة وتكلفة؛ الفرع محاولة
لقطة واحدة والدمج هو طباعة محاولة، فيلزم مطبوعة
واحدة بالضبط لكل لقطة حتى تكون اللوحة جاهزة
للطباعة، والطباعة المزدوجة وغير المطبوعة وفشل
استمرارية المطبوعة ودون الحد الأدنى تحظر،
والمطبوعة غير الأفضل ورفض الأفضل يحذّران،
ويُجمَّع سجل وظائف (مفتوحة/مطبوعة/مغلقة) بتكلفة
المطبوع مقابل الكلي ويُصدَّر JSON وCSV، وتُقاس
تغطية التعليقات. نموذج patricktoohey/storyboard
مدروس منها (MIT موثقة في سجل اكتشاف القلم
STUDIED 311؛ نمط البيت يبقي المضيف خارجًا) —
عقد فقط، لا مضيف ولا كود منسوخ، ولا يُدّعى أن
عمليات Git حقيقية نُفّذت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.stripboard`` يجمّع لوحة إنتاج
مجدولة، و``film.blockingroom`` حجب لقطات،
و``film.retake`` وصل إعادة تصوير، وshot_board
لوحة لقطات؛ لا شيء قبلها نمذج اللوحة كمستودع
Git بفروع محاولات وطباعة واحدة بالضبط وسجل
وظائف بتكاليف وبوابة استمرارية.

- :func:`gitboard_compile` تجميع اللوحة والسجل.
- :func:`gitboard_at` اللقطة والمطبوعة عند لحظة.
- :func:`gitboard_ledger_json_text` سجل JSON.
- :func:`gitboard_ledger_csv_text` سجل CSV.
- :func:`gitboard_png_bytes` ورقة لوحة PNG.
- :func:`gitboard_svg_text` مخطط لوحة SVG.
- :func:`gitboard_chapters_text` فصول اللقطات.
- :func:`gitboard_manifest_text` بيان التجميع.
- البوابة ``gitboard_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, shots, takes, duration_s, fps, captions,
  min_score, min_continuity, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف patricktoohey/storyboard (MIT
موثقة، عقد فقط بنمط البيت) وعمليات Git وكتابة
ملفات المضيف يبقون خارجًا؛ البوابة تجمّع وتقيس
وتحكم هنا محليًا.
"""

import csv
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

CAPABILITY = "film.gitboard"

GITBOARD_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(patricktoohey/storyboard MIT verified in the "
     "discovery log STUDIED 311; house pattern keeps "
     "the host outside, no code copied, and a claimed "
     "non-contract licence blocks)"),
    ("shots", "every shot declares an id and a "
     "start/end tiling the timeline; duplicate ids, "
     "malformed shots, gaps and overlaps are "
     "measured, never guessed"),
    ("takes", "every take declares an id, a shot ref, "
     "a branch, a score, continuity, a status and a "
     "cost; duplicate ids/branches, unknown shot "
     "refs and bad score/cost/status are measured"),
    ("print", "branch is a take of one shot and merge "
     "is printing a take: exactly one printed take "
     "per shot is required for print-ready; "
     "double-print and unprinted shots block, a "
     "printed take that is not the best warns"),
    ("continuity", "continuity (bool or 0..1 score) "
     "gates the best take; a printed take failing "
     "continuity blocks and a rejected best warns"),
    ("ledger", "a jobs ledger row per take (open / "
     "printed / closed) with printed vs total cost "
     "is compiled and exports as JSON and CSV; "
     "branch names follow cell/<shot>/take-N"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
GITBOARD_STATUSES = ("completed", "failed")
GITBOARD_TAKE_STATUSES = ("candidate", "printed",
                          "rejected")
GITBOARD_MAX_ITEMS = 65536
GITBOARD_MIN_SCORE = 0.5
GITBOARD_MIN_CONTINUITY = 0.5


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
    if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) > GITBOARD_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _text(item, key):
    return str(item.get(key) or "").strip()


def _dups(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _shot_rows(shots, duration, fps):
    rows, bad, outside = [], [], []
    for item in shots or []:
        if not isinstance(item, dict):
            raise ValueError("shot must be a dict")
        sid = _text(item, "id")
        start = _num(item.get("start_s",
                              item.get("start")),
                     "shot start_s")
        end = _num(item.get("end_s", item.get("end")),
                   "shot end_s")
        if not sid or end <= start:
            bad.append(sid or "?")
        if start < 0 or end > duration + 1e-9:
            outside.append(sid or "?")
        rows.append({
            "id": sid, "label": _text(item, "label"),
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "duration_s": round(end - start, 6),
            "frames": max(0, int(round(
                (end - start) * fps)))})
    return rows, bad, outside


def _take_rows(takes, shot_ids, cont_floor):
    rows, bad, unknown, branch_bad = [], [], [], []
    for item in takes or []:
        if not isinstance(item, dict):
            raise ValueError("take must be a dict")
        tid = _text(item, "id")
        shot = _text(item, "shot")
        branch = _text(item, "branch")
        score = _num(item.get("score"), "take score")
        cost = _num(item.get("cost", 0.0), "take cost")
        status = str(item.get("status")
                     or "candidate").strip().lower()
        raw_cont = item.get("continuity", True)
        if isinstance(raw_cont, bool):
            continuity = 1.0 if raw_cont else 0.0
            cont_ok, cont_bad = raw_cont, False
        else:
            continuity = _num(raw_cont,
                              "take continuity")
            cont_ok = continuity >= cont_floor
            cont_bad = not (0.0 <= continuity <= 1.0)
        if (not tid or not shot or not branch
                or not (0.0 <= score <= 1.0)
                or cost < 0 or cont_bad
                or status not in GITBOARD_TAKE_STATUSES):
            bad.append(tid or "?")
        if shot and shot not in shot_ids:
            unknown.append(tid or "?")
        want = r"^cell/%s/take-[0-9]+$" % re.escape(shot)
        if branch and shot and not re.match(want, branch):
            branch_bad.append(tid or "?")
        rows.append({
            "id": tid, "label": _text(item, "label"),
            "shot": shot, "branch": branch,
            "score": round(score, 6),
            "continuity": round(continuity, 6),
            "continuity_ok": bool(cont_ok),
            "status": status,
            "cost": round(cost, 6)})
    return rows, bad, unknown, branch_bad


def _tiling(shot_rows, duration):
    gaps, overlaps, cursor = [], [], 0.0
    ordered = sorted(shot_rows,
                     key=lambda r: (r["start_s"], r["id"]))
    for row in ordered:
        if row["start_s"] > cursor + 1e-9:
            gaps.append([round(cursor, 6),
                         row["start_s"]])
        elif row["start_s"] < cursor - 1e-9:
            overlaps.append([row["start_s"],
                             round(cursor, 6)])
        cursor = max(cursor, row["end_s"])
    if ordered and cursor < duration - 1e-9:
        gaps.append([round(cursor, 6),
                     round(duration, 6)])
    return gaps, overlaps


def _board_rows(shot_rows, take_rows, score_floor):
    board, double, unprinted = [], [], []
    not_best, cont_fail, below_min = [], [], []
    rejected_best = []
    for shot in shot_rows:
        mine = [t for t in take_rows
                if t["shot"] == shot["id"]]
        passing = [t for t in mine if t["continuity_ok"]
                   and 0.0 <= t["score"] <= 1.0]
        eligible = [t for t in passing
                    if t["status"] != "rejected"]
        best = max(eligible, key=lambda t: t["score"],
                   default=None)
        best_any = max(passing, key=lambda t: t["score"],
                       default=None)
        if best_any is not None \
                and best_any["status"] == "rejected":
            rejected_best.append(shot["id"])
        printed = [t for t in mine
                   if t["status"] == "printed"]
        if len(printed) > 1:
            double.append(shot["id"])
        if not printed:
            unprinted.append(shot["id"])
        for take in printed:
            if not take["continuity_ok"]:
                cont_fail.append(take["id"])
            if take["score"] < score_floor:
                below_min.append(take["id"])
            if best is not None \
                    and take["id"] != best["id"] \
                    and take["score"] < best["score"] - 1e-9 \
                    and take["continuity_ok"]:
                not_best.append(take["id"])
        board.append({
            "shot": shot["id"], "label": shot["label"],
            "start_s": shot["start_s"],
            "end_s": shot["end_s"],
            "frames": shot["frames"],
            "candidates": [t["id"] for t in mine],
            "best_take": best["id"] if best else None,
            "best_score": best["score"] if best else None,
            "printed_takes": [t["id"] for t in printed],
            "printed_take": printed[0]["id"]
            if len(printed) == 1 else None,
            "print_ready": len(printed) == 1
            and printed[0]["continuity_ok"]
            and printed[0]["score"] >= score_floor})
    flags = {"double": double, "unprinted": unprinted,
             "not_best": not_best, "cont_fail": cont_fail,
             "below_min": below_min,
             "rejected_best": rejected_best}
    return board, flags


def _ledger_rows(take_rows, board):
    best_ids = {r["best_take"] for r in board}
    state_of = {"printed": "printed",
                "candidate": "open",
                "rejected": "closed"}
    return [{
        "job": "JOB-%03d" % (index + 1),
        "take": take["id"], "shot": take["shot"],
        "branch": take["branch"],
        "state": state_of.get(take["status"], "unknown"),
        "status": take["status"],
        "score": take["score"],
        "continuity": take["continuity"],
        "continuity_ok": take["continuity_ok"],
        "cost": take["cost"],
        "is_best": take["id"] in best_ids,
        "is_printed": take["status"] == "printed"}
        for index, take in enumerate(take_rows)]


def _caption_rows(captions, duration, outside):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(item, "text")
        if start < 0 or end > duration + 1e-9:
            outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6), "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((start, end))
        if wps > 4.0:
            fast.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        start, end = max(0.0, start), min(duration, end)
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]
    return rows, covered, fast


def gitboard_compile(title, shots, takes, duration_s,
                     fps=24, captions=None,
                     min_score=GITBOARD_MIN_SCORE,
                     min_continuity=(
                         GITBOARD_MIN_CONTINUITY)):
    """Compile a declared git-board contract.

    Structural problems raise; contract violations are
    measured in stats."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("gitboard title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    fps_value = _num(fps, "fps")
    if fps_value != int(fps_value) \
            or not (1 <= fps_value <= 120):
        raise ValueError("fps must be an integer 1..120")
    fps_value = int(fps_value)
    score_floor = _num(min_score, "min_score")
    if not (0.0 <= score_floor <= 1.0):
        raise ValueError("min_score must be 0..1")
    cont_floor = _num(min_continuity, "min_continuity")
    if not (0.0 <= cont_floor <= 1.0):
        raise ValueError("min_continuity must be 0..1")
    for name, value in (("shots", shots),
                        ("takes", takes),
                        ("captions", captions)):
        _check_list(name, value)

    shot_rows, bad_shots, outside = _shot_rows(
        shots, duration, fps_value)
    shot_ids = [r["id"] for r in shot_rows if r["id"]]
    take_rows, bad_takes, unknown, branch_bad = \
        _take_rows(takes, shot_ids, cont_floor)
    gaps, overlaps = _tiling(shot_rows, duration)
    board, flags = _board_rows(
        shot_rows, take_rows, score_floor)
    ledger = _ledger_rows(take_rows, board)
    caption_rows, cap_covered, fast = _caption_rows(
        captions, duration, outside)

    labels = {}
    for row in shot_rows + take_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    printed_rows = [t for t in take_rows
                    if t["status"] == "printed"]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps_value,
        "min_score": round(score_floor, 6),
        "min_continuity": round(cont_floor, 6),
        "shots": shot_rows,
        "takes": take_rows,
        "board": board,
        "ledger": ledger,
        "captions": caption_rows,
        "stats": {
            "shots": len(shot_rows),
            "takes": len(take_rows),
            "total_frames": max(1, int(round(
                duration * fps_value))),
            "printed": len(printed_rows),
            "candidates": sum(
                1 for t in take_rows
                if t["status"] == "candidate"),
            "rejected": sum(
                1 for t in take_rows
                if t["status"] == "rejected"),
            "print_ready": bool(board) and all(
                r["print_ready"] for r in board),
            "printed_cost": round(sum(
                t["cost"] for t in printed_rows), 6),
            "total_cost": round(sum(
                t["cost"] for t in take_rows), 6),
            "mean_printed_score": round(
                sum(t["score"] for t in printed_rows)
                / len(printed_rows), 6)
            if printed_rows else 0.0,
            "bad_shots": sorted(set(bad_shots)),
            "bad_takes": sorted(set(bad_takes)),
            "duplicate_shots": _dups(
                [r["id"] for r in shot_rows]),
            "duplicate_takes": _dups(
                [t["id"] for t in take_rows]),
            "duplicate_branches": _dups(
                [t["branch"] for t in take_rows]),
            "unknown_shot_takes": sorted(set(unknown)),
            "double_printed": sorted(set(flags["double"])),
            "unprinted_shots": sorted(
                set(flags["unprinted"])),
            "printed_not_best": sorted(
                set(flags["not_best"])),
            "printed_continuity_fail": sorted(
                set(flags["cont_fail"])),
            "printed_below_min": sorted(
                set(flags["below_min"])),
            "rejected_best_shots": sorted(
                set(flags["rejected_best"])),
            "branch_name_bad": sorted(set(branch_bad)),
            "tiling_gaps": gaps,
            "tiling_overlaps": overlaps,
            "timeline_outside": sorted(set(outside)),
            "unlabelled": [r["id"] for r in
                           shot_rows + take_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "unused_takes": [t["id"] for t in take_rows
                             if t["status"] == "rejected"],
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast,
            "no_shots": not shot_rows,
            "no_takes": not take_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def gitboard_at(title, shots, takes, duration_s, time_s,
                **kwargs):
    """Shot + printed take at one time; out-of-range
    refused, a tiling gap reports no shot."""
    req = gitboard_compile(title, shots, takes,
                           duration_s, **kwargs)
    when = _num(time_s, "time")
    if when < 0 or when > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (when, req["duration_s"]))
    row = None
    for cand in req["board"]:
        if cand["start_s"] <= when < cand["end_s"] or (
                when == req["duration_s"]
                and cand["end_s"] == req["duration_s"]):
            row = cand
            break
    printed = None
    if row is not None and row["printed_take"]:
        printed = next(
            (t for t in req["takes"]
             if t["id"] == row["printed_take"]), None)
    return {
        "t": round(when, 6),
        "frame": min(req["stats"]["total_frames"] - 1,
                     int(round(when * req["fps"]))),
        "shot": row["shot"] if row else None,
        "printed_take": row["printed_take"] if row else None,
        "printed": printed,
        "best_take": row["best_take"] if row else None,
        "candidates": row["candidates"] if row else [],
        "print_ready": req["stats"]["print_ready"]}


def gitboard_ledger_json_text(title, shots, takes,
                              duration_s, **kwargs):
    """Exportable jobs ledger + board as JSON text."""
    req = gitboard_compile(title, shots, takes,
                           duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "print_ready": req["stats"]["print_ready"],
               "printed_cost": req["stats"]["printed_cost"],
               "total_cost": req["stats"]["total_cost"],
               "sha256": req["sha256"],
               "board": req["board"],
               "ledger": req["ledger"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def gitboard_ledger_csv_text(title, shots, takes,
                             duration_s, **kwargs):
    """Jobs ledger rows as CSV text."""
    payload = json.loads(gitboard_ledger_json_text(
        title, shots, takes, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["job", "take", "shot", "branch",
                     "state", "score", "continuity",
                     "cost", "is_best", "is_printed"])
    for row in payload["ledger"]:
        writer.writerow(
            [row["job"], row["take"], row["shot"],
             row["branch"], row["state"], row["score"],
             row["continuity"], row["cost"],
             row["is_best"], row["is_printed"]])
    return buffer.getvalue()


def gitboard_chapters_text(title, shots, takes,
                           duration_s, **kwargs):
    """One chapter line per shot + print rows."""
    req = gitboard_compile(title, shots, takes,
                           duration_s, **kwargs)
    rows = []
    for row in req["board"]:
        rows.append(
            "shot %s %.2f-%.2f frames %d printed %s "
            "best %s candidates %d %s"
            % (row["shot"], row["start_s"], row["end_s"],
               row["frames"],
               row["printed_take"] or "none",
               row["best_take"] or "none",
               len(row["candidates"]), row["label"]))
    for job in req["ledger"]:
        rows.append(
            "job %s take %s branch %s state %s "
            "score %.2f cost %.2f"
            % (job["job"], job["take"], job["branch"],
               job["state"], job["score"], job["cost"]))
    rows.append("print-ready %s printed-cost %.2f "
                "total-cost %.2f"
                % (req["stats"]["print_ready"],
                   req["stats"]["printed_cost"],
                   req["stats"]["total_cost"]))
    return "\n".join(rows) + "\n"


def gitboard_manifest_text(title, shots, takes,
                           duration_s, **kwargs):
    """Gitboard manifest with print/ledger counts."""
    req = gitboard_compile(title, shots, takes,
                           duration_s, **kwargs)
    st = req["stats"]
    rows = ["# gitboard %s %.3fs %dfps %d shots "
            "%d takes printed %d ready %s "
            "printed-cost %.2f total-cost %.2f "
            "mean-printed %.3f captions %.0f%% sha %s"
            % (req["title"], req["duration_s"], req["fps"],
               st["shots"], st["takes"], st["printed"],
               st["print_ready"], st["printed_cost"],
               st["total_cost"], st["mean_printed_score"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["board"]:
        rows.append(
            "shot %s %.2f-%.2f printed %s best %s "
            "candidates %s %s"
            % (row["shot"], row["start_s"], row["end_s"],
               row["printed_take"] or "none",
               row["best_take"] or "none",
               ",".join(row["candidates"]) or "none",
               row["label"]))
    rows.append(
        "double %s unprinted %s not-best %s "
        "continuity-fail %s gaps %s overlaps %s"
        % (st["double_printed"] or "none",
           st["unprinted_shots"] or "none",
           st["printed_not_best"] or "none",
           st["printed_continuity_fail"] or "none",
           st["tiling_gaps"] or "none",
           st["tiling_overlaps"] or "none"))
    return "\n".join(rows) + "\n"


def gitboard_png_bytes(title, shots, takes, duration_s,
                       **kwargs):
    """Shot timeline + take score dots sheet."""
    from PIL import Image, ImageDraw
    req = gitboard_compile(title, shots, takes,
                           duration_s, **kwargs)
    st = req["stats"]
    height = 460 + min(len(req["board"]), 8) * 24
    img = Image.new("RGB", (1100, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "gitboard %s: %d shots %d takes printed %d "
              "ready %s cost %.2f/%.2f"
              % (req["title"], st["shots"], st["takes"],
                 st["printed"], st["print_ready"],
                 st["printed_cost"], st["total_cost"]),
              fill=(240, 240, 245))
    duration = max(req["duration_s"], 0.001)
    x0, x1, y0, y1 = 60, 1050, 80, 340
    draw.rectangle([x0, y0, x1, y1],
                   outline=(200, 200, 215), width=2)
    colours = [(242, 194, 48), (120, 220, 160),
               (130, 180, 250), (240, 130, 160),
               (180, 240, 200), (250, 170, 90)]
    for index, row in enumerate(req["board"]):
        sx0 = x0 + int((x1 - x0) * row["start_s"]
                       / duration)
        sx1 = x0 + int((x1 - x0) * row["end_s"]
                       / duration)
        colour = colours[index % len(colours)]
        draw.rectangle([sx0, y0, max(sx1, sx0 + 3), y1],
                       outline=colour, width=2)
        draw.text((sx0 + 6, y0 + 8),
                  "%s %s" % (row["shot"],
                             row["printed_take"]
                             or "unprinted"),
                  fill=colour)
        for take in req["takes"]:
            if take["shot"] != row["shot"]:
                continue
            tx = (sx0 + sx1) // 2
            ty = y1 - int((y1 - y0 - 40) * take["score"])
            fill = (120, 220, 160) \
                if take["status"] == "printed" else \
                (240, 90, 90) \
                if take["status"] == "rejected" else \
                (200, 200, 215)
            draw.ellipse([tx - 7, ty - 7, tx + 7, ty + 7],
                         fill=fill)
            draw.text((tx + 10, ty - 6),
                      "%s %.2f" % (take["id"],
                                   take["score"]),
                      fill=fill)
    for index, row in enumerate(req["board"][:8]):
        ey = y1 + 30 + index * 24
        draw.text((30, ey),
                  "%s %.2f-%.2fs printed %s best %s %s"
                  % (row["shot"], row["start_s"],
                     row["end_s"],
                     row["printed_take"] or "none",
                     row["best_take"] or "none",
                     row["label"]),
                  fill=(240, 240, 245))
    notes = [
        "double %s unprinted %s not-best %s "
        "captions %.0f%%"
        % (st["double_printed"] or "none",
           st["unprinted_shots"] or "none",
           st["printed_not_best"] or "none",
           100 * st["caption_coverage"]),
        "gitboard sha %s" % req["sha256"][:16]]
    y = height - 52
    for note in notes:
        draw.text((30, y), note[:88], fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def gitboard_svg_text(title, shots, takes, duration_s,
                      **kwargs):
    """Shot blocks + printed takes as SVG."""
    req = gitboard_compile(title, shots, takes,
                           duration_s, **kwargs)
    duration = max(req["duration_s"], 0.001)
    height = 420
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="%d">' % height,
           '<rect width="1100" height="%d" '
           'fill="#181820"/>' % height]
    for index, row in enumerate(req["board"]):
        sx = 60 + int(990 * row["start_s"] / duration)
        sw = max(3, int(990 * (row["end_s"]
                               - row["start_s"])
                        / duration))
        out.append(
            '<rect id="shot-%s" x="%d" y="60" width="%d" '
            'height="240" fill="none" stroke="#f2c230" '
            'stroke-width="2"/>'
            % (row["shot"], sx, sw))
        out.append(
            '<text x="%d" y="84" fill="#f2c230" '
            'font-size="12">%s printed %s</text>'
            % (sx + 6, row["shot"],
               row["printed_take"] or "none"))
        for take in req["takes"]:
            if take["shot"] != row["shot"]:
                continue
            ty = 300 - int(200 * take["score"])
            out.append(
                '<circle id="take-%s" cx="%d" cy="%d" '
                'r="7" fill="%s"/>'
                % (take["id"], sx + sw // 2, ty,
                   "#78dca0"
                   if take["status"] == "printed"
                   else "#c8c8d7"))
    out.append(
        '<text x="30" y="%d" fill="#b4f0c8" '
        'font-size="13">gitboard %s: %d shots, '
        '%d takes, printed %d, ready %s</text>'
        % (height - 20, req["title"],
           req["stats"]["shots"], req["stats"]["takes"],
           req["stats"]["printed"],
           req["stats"]["print_ready"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "captions": d.get("captions"),
            "min_score": d.get(
                "min_score", GITBOARD_MIN_SCORE),
            "min_continuity": d.get(
                "min_continuity",
                GITBOARD_MIN_CONTINUITY)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("gitboard-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("gitboard-licence", "error",
            "licence %r is not contract-only "
            "(patricktoohey/storyboard MIT verified in "
            "the discovery log STUDIED 311; house "
            "pattern keeps the host outside, no code "
            "copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = gitboard_compile(
            d.get("title"), d.get("shots"),
            d.get("takes"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("gitboard-invalid-input", "error", str(exc),
            "declare shots/takes the compiler can hold",
            "shots")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"shots": st["shots"],
                 "takes": st["takes"],
                 "printed": st["printed"],
                 "print_ready": st["print_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_shots"] or st["no_takes"],
             "gitboard-empty", "error",
             "no shots or no takes declared",
             "declare shots and takes", "shots"),
            (st["duplicate_shots"] or st["duplicate_takes"]
             or st["duplicate_branches"],
             "gitboard-duplicate-id", "error",
             "duplicate shot/take/branch %s %s %s"
             % (st["duplicate_shots"],
                st["duplicate_takes"],
                st["duplicate_branches"]),
             "one id and one branch per take", "takes"),
            (st["bad_shots"], "gitboard-bad-shot",
             "error", "bad shot(s) %s" % (st["bad_shots"],),
             "id and start < end", "shots"),
            (st["bad_takes"], "gitboard-bad-take",
             "error", "bad take(s) %s" % (st["bad_takes"],),
             "score/continuity 0..1, cost >= 0, "
             "known status", "takes"),
            (st["unknown_shot_takes"],
             "gitboard-unknown-shot", "error",
             "take(s) ref unknown shot %s"
             % (st["unknown_shot_takes"],),
             "branch takes from declared shots", "takes"),
            (st["double_printed"],
             "gitboard-double-print", "error",
             "shot(s) printed more than once %s"
             % (st["double_printed"],),
             "print exactly one take per shot", "print"),
            (st["unprinted_shots"], "gitboard-unprinted",
             "error", "shot(s) with no printed take %s"
             % (st["unprinted_shots"],),
             "merge one take per shot", "print"),
            (st["printed_continuity_fail"],
             "gitboard-continuity-fail", "error",
             "printed take(s) fail continuity %s"
             % (st["printed_continuity_fail"],),
             "print a continuity-passing take",
             "continuity"),
            (st["printed_below_min"],
             "gitboard-below-min-score", "error",
             "printed take(s) below min score %s"
             % (st["printed_below_min"],),
             "print a take at or above min_score",
             "print"),
            (st["tiling_gaps"] or st["tiling_overlaps"],
             "gitboard-tiling", "error",
             "shots do not tile: gaps %s overlaps %s"
             % (st["tiling_gaps"], st["tiling_overlaps"]),
             "tile the timeline exactly", "shots"),
            (st["timeline_outside"],
             "gitboard-timeline-outside", "error",
             "shot/caption outside the %.3fs "
             "piece: %s" % (proof["duration_s"],
                            st["timeline_outside"][:8]),
             "keep shots inside the duration",
             "captioned"),
            (st["caption_coverage"] < 0.5,
             "gitboard-caption-coverage", "error",
             "captions cover only %.0f%% of the "
             "timeline" % (100 * st["caption_coverage"]),
             "caption at least half the timeline",
             "captioned"),
            (st["unlabelled"], "gitboard-unlabelled",
             "warning", "unlabelled id(s) %s"
             % (st["unlabelled"],),
             "label every shot and take", "shots"),
            (st["printed_not_best"],
             "gitboard-printed-not-best", "warning",
             "printed take(s) not the best %s"
             % (st["printed_not_best"],),
             "print the best continuity-passing take",
             "print"),
            (st["rejected_best_shots"],
             "gitboard-rejected-best", "warning",
             "best take rejected for shot(s) %s"
             % (st["rejected_best_shots"],),
             "reopen or re-score the rejected best",
             "continuity"),
            (st["unused_takes"], "gitboard-unused",
             "warning", "rejected/unused take(s) %s"
             % (st["unused_takes"],),
             "closed jobs stay in the ledger", "ledger"),
            (st["duplicate_labels"],
             "gitboard-duplicate-label", "warning",
             "label(s) shared: %s"
             % (st["duplicate_labels"],),
             "one label per shot/take", "shots"),
            (st["branch_name_bad"],
             "gitboard-branch-name", "warning",
             "branch name(s) off cell/<shot>/take-N "
             "for take(s) %s" % (st["branch_name_bad"],),
             "name branches cell/<shot>/take-N",
             "ledger"),
            (st["fast_captions"],
             "gitboard-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captioned"),
        ]
        for flag, code, severity, message, hint, guarantee \
                in checks:
            if flag:
                add(code, severity, message, hint, guarantee)
        if complete:
            if rendered != proof:
                add("gitboard-rendered-mismatch", "error",
                    "rendered gitboard compile differs "
                    "from gitboard_compile output",
                    "ship gitboard_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in GITBOARD_STATUSES:
        add("gitboard-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("gitboard-output-failed", "error",
            "gitboard marked failed",
            "recompile the board; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "gitboard", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "gitboard",
        ("board", "licence", "title", "shots", "takes",
         "duration_s"),
        _compile_kwargs)


def gitboard_plan(d):
    """Plan the gitboard gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "shots", "takes", "duration_s", "fps", "captions",
    "min_score", "min_continuity", "rendered":
    <gitboard_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("gitboard", _normalise,
                      _evaluate, d)


def gitboard_check(plan):
    """Validate a :func:`gitboard_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("gitboard", "a", _evaluate,
                       gitboard_coverage, plan)


def gitboard_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(gitboard_check,
                        gitboard_text, plan)


def gitboard_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("gitboard",
                      gitboard_check, plan)


def gitboard_coverage():
    """The seven gitboard guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared board itself (shot tiling, take
    branches, best/printed selection, continuity
    gating, jobs ledger JSON/CSV, caption coverage);
    the storyboard host (patricktoohey/storyboard
    MIT verified in the discovery log STUDIED 311,
    contract only by house pattern), git operations
    and host file write stay outside."""
    return _gate_coverage(
        GITBOARD_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("shots", "covered",
             "tiling, gaps, overlaps, duplicate checks"),
            ("takes", "covered",
             "branch, score, continuity, status, cost"),
            ("print", "covered",
             "exactly one printed take per shot"),
            ("continuity", "covered",
             "bool/score gating, rejected best"),
            ("ledger", "covered",
             "jobs ledger, costs, JSON/CSV export"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, shots,
    takes, duration_s} فيُجمَّع هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("gitboard needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("shots") is None \
                or bundle.get("takes") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "gitboard needs rendered, or "
                "title+shots+takes+duration_s")
        bundle["rendered"] = gitboard_compile(
            bundle["title"], bundle["shots"],
            bundle["takes"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = gitboard_report(gitboard_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة لوحة اللقطات على طريقة Git: لقطات "
        "معلنة تُبلّط الخط الزمني ومحاولات بفروع "
        "cell/<shot>/take-N ودرجة واستمرارية "
        "وحالة وتكلفة، وطباعة واحدة بالضبط لكل "
        "لقطة وسجل وظائف مفتوحة/مطبوعة/مغلقة "
        "بتكلفة المطبوع مقابل الكلي وسجل JSON "
        "وCSV، والمزدوج وغير المطبوع وفشل "
        "الاستمرارية ودون الحد يحظرون، وورقة "
        "لوحة PNG ومخطط SVG وفصول وبيان قبل "
        "الشحن (gitboard git board shots takes "
        "branch print printed continuity ledger "
        "jobs cost storyboard)",
        "board{name}, licence, title, shots, "
        "takes, duration_s, fps?, captions?, "
        "min_score?, min_continuity?, rendered? | "
        "title+shots+takes+duration_s, accepted?"),
}
