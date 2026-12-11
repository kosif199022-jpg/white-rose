"""بوابة الستوري بورد كساعة الفيلم (film.boardclock).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``boardclock`` في القلم الحي (run156): اللوحة
المرسومة نفسها هي ساعة فيلم شرح تفكيكي — لقطات
(تفكيك، دوران، دفع، انفجار، تجميع، خلاصة) بترتيب
اللوحة تُبلّط المدة بلا فجوة ولا تداخل، وكل لقطة
بفصل وقالب، ووسوم مثبّتة تسمي الجزء والمرساة وتقع
داخل نافذة لقطتها، وتعليق صوتي بلقطة واحدة مقصوص
على نوافذ اللوحة، ولا شيء يُرندر قبل اعتماد اللوحة:
كل رندر مربوط بمراجعة اللوحة المعتمدة والرندر من
مراجعة أخرى بائت يحظر، وسكة فصول تُقرأ من اللوحة
نفسها ودفعة تصدير بكل لقطة مرندرة مربوطة. نموذج
zeative/motion-educator مدروس منها (MIT حسب
القائمة؛ نمط البيت يبقي المضيف خارجًا كما دوّن
القلم) — عقد فقط، لا مضيف ولا كود ولا نص مضمّن،
ولا يُدّعى أن قوالب أو صوتًا أو ملف مضيف شُغّلوا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث boardclock/storyboard clock لم يجد مكافئًا):
``film.revdeck`` يربط موافقات مراجعة بمراجعات
بطاقات، و``film.gitboard`` يطبع لقطات بدمج فروع،
و``film.liveboard`` لوحة حية، و``film.narrsync``
يزامن تعليقًا و``film.wordsync`` يوقّت كلمات؛ لا
شيء قبلها جعل اللوحة المرسومة ساعة الفيلم مع وسوم
مثبّتة داخل لقطاتها ورندرات مربوطة بمراجعة معتمدة
وسكة فصول من اللوحة في حزمة واحدة قابلة للتدقيق.

- :func:`boardclock_compile` تجميع لوحة الساعة.
- :func:`boardclock_at` لقطة ووسومها أو سكة الفصول.
- :func:`boardclock_export_json_text` تصدير JSON.
- :func:`boardclock_export_csv_text` تصدير CSV.
- :func:`boardclock_png_bytes` ورقة لقطات PNG.
- :func:`boardclock_svg_text` كتل لقطات SVG.
- :func:`boardclock_chapters_text` سكة الفصول.
- :func:`boardclock_manifest_text` بيان اللوحة.
- البوابة ``boardclock_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, shots, labels, narration, renders,
  duration_s, approved_revision, captions,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف motion-educator (MIT حسب القائمة،
عقد فقط بنمط البيت) ورندر القوالب والصوت وكتابة
ملفات المضيف يبقون خارجًا؛ البوابة تجمّع وتقيس
وتحكم هنا محليًا.
"""

import csv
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

CAPABILITY = "film.boardclock"

BOARDCLOCK_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (zeative/motion-educator, MIT "
     "per listing; house pattern keeps the host "
     "outside, no code or text copied, and a "
     "claimed non-contract licence blocks)"),
    ("boardclock", "the storyboard is the film "
     "clock: every shot declares id, label, kind, "
     "order, start and end, chapter and template; "
     "shots tile the duration with no gap or "
     "overlap and start times follow board order"),
    ("labels", "pinned labels name the shot, the "
     "part they pin and an anchor, and sit inside "
     "their shot window; a label on an unknown "
     "shot or outside its shot blocks"),
    ("narration", "one-take narration segments "
     "name their shot and take and sit inside "
     "their shot window, so the film is cut to "
     "the board and the single take; narration "
     "outside its shot blocks, extra takes warn"),
    ("approval", "nothing renders before the "
     "board is approved: every render binds to "
     "the approved board revision, a render made "
     "from another revision blocks, and every "
     "shot must have a render"),
    ("chapters", "the chapter rail is read from "
     "the board itself, one rail entry per "
     "chapter at its first shot, and the export "
     "batch lists every bound rendered shot"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half "
     "block; sheet, SVG, chapters, manifest and "
     "export JSON/CSV are compiled "
     "deterministically and hashed"),
)
BOARDCLOCK_STATUSES = ("completed", "failed")
BOARDCLOCK_MAX_ITEMS = 65536
BOARDCLOCK_KINDS = ("teardown", "orbit", "push_in",
                    "explode", "assemble", "recap")
BOARDCLOCK_KIND_ALIASES = {
    "push-in": "push_in", "pushin": "push_in",
    "exploded": "explode", "assembly": "assemble"}
BOARDCLOCK_RENDER_STATUSES = ("rendered", "stills",
                             "pending", "failed")


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _text(item, key):
    return str(item.get(key) or "").strip()


def boardclock_compile(title, shots, labels,
                       narration, renders, duration_s,
                       captions=None,
                       approved_revision=None):
    """Compile a storyboard-as-clock explainer board.

    Searched first: narrsync aligns narration,
    wordsync times words and revdeck binds review
    approvals, but nothing makes the drawn board
    itself the clock of a teardown explainer:
    shots tiling the duration in board order,
    pinned labels inside their shot, one-take
    narration cut to the board, renders bound to
    the approved board revision and a chapter
    rail read from the board. This gate compiles
    that deterministically. Structural problems
    raise; contract violations are measured. Gaps,
    overlaps, stale renders and unrendered shots
    block; extra takes and pending renders warn."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("boardclock title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    approved = str(approved_revision or "").strip() \
        or None
    for name, value in (("shots", shots),
                        ("labels", labels),
                        ("narration", narration),
                        ("renders", renders),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > BOARDCLOCK_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    shot_rows, bad_shots = [], []
    missing_chapter, missing_template = [], []
    for item in shots or []:
        if not isinstance(item, dict):
            raise ValueError("shot must be a dict")
        sid = _text(item, "id")
        label = _text(item, "label")
        kind = _text(item, "kind").lower()
        kind = BOARDCLOCK_KIND_ALIASES.get(kind, kind)
        order = _num(item.get("order"), "shot order")
        start = _num(item.get("start_s"),
                     "shot start_s")
        end = _num(item.get("end_s"), "shot end_s")
        chapter = _text(item, "chapter")
        template = _text(item, "template")
        bad = False
        if kind not in BOARDCLOCK_KINDS or not sid:
            bad = True
        if end <= start or start < 0:
            bad = True
        if not chapter:
            bad = True
            missing_chapter.append(sid or "?")
        if not template:
            bad = True
            missing_template.append(sid or "?")
        if bad:
            bad_shots.append(sid or "?")
        shot_rows.append({
            "id": sid, "label": label, "kind": kind,
            "order": order,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "chapter": chapter, "template": template,
            "labels": 0, "narration": 0,
            "render_status": None, "bound": False})
    shot_by_id = {}
    for row in shot_rows:
        if row["id"] and row["id"] not in shot_by_id:
            shot_by_id[row["id"]] = row
    ordered = sorted(shot_rows,
                     key=lambda r: (r["order"],
                                    r["start_s"],
                                    r["id"]))
    gaps, overlaps, order_breaks = [], [], []
    for prev, cur in zip(ordered, ordered[1:]):
        if cur["start_s"] > prev["end_s"] + 1e-9:
            gaps.append("%s>%s" % (prev["id"],
                                   cur["id"]))
        if cur["start_s"] < prev["end_s"] - 1e-9:
            overlaps.append("%s>%s" % (prev["id"],
                                       cur["id"]))
        if cur["start_s"] < prev["start_s"] - 1e-9:
            order_breaks.append(
                "%s>%s" % (prev["id"], cur["id"]))
    chapter_rail, seen_chapters = [], set()
    for row in ordered:
        if row["chapter"] and row["chapter"] \
                not in seen_chapters:
            seen_chapters.add(row["chapter"])
            chapter_rail.append({
                "chapter": row["chapter"],
                "shot": row["id"],
                "start_s": row["start_s"]})

    label_rows, bad_labels = [], []
    unknown_shots, label_outside = [], []
    for item in labels or []:
        if not isinstance(item, dict):
            raise ValueError("label must be a dict")
        lid = _text(item, "id")
        shot = _text(item, "shot")
        text = _text(item, "text")
        part = _text(item, "part")
        anchor = _text(item, "anchor")
        start = _num(item.get("start_s"),
                     "label start_s")
        end = _num(item.get("end_s"), "label end_s")
        bad = bool(not lid or not text or not part
                   or not anchor or end <= start)
        if bad:
            bad_labels.append(lid or "?")
        host = shot_by_id.get(shot)
        if shot and host is None:
            unknown_shots.append(shot)
        inside = bool(host is not None
                      and start >= host["start_s"]
                      - 1e-9
                      and end <= host["end_s"] + 1e-9)
        if host is not None and not inside:
            label_outside.append(lid or "?")
        if host is not None:
            host["labels"] += 1
        label_rows.append({
            "id": lid, "shot": shot, "text": text,
            "part": part, "anchor": anchor,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "inside_shot": inside})

    narration_rows, bad_narration = [], []
    narration_outside, takes = [], []
    for item in narration or []:
        if not isinstance(item, dict):
            raise ValueError("narration must be a dict")
        nid = _text(item, "id")
        shot = _text(item, "shot")
        take = _text(item, "take")
        text = _text(item, "text")
        start = _num(item.get("start_s"),
                     "narration start_s")
        end = _num(item.get("end_s"),
                   "narration end_s")
        bad = bool(not nid or not take or not text
                   or end <= start)
        if bad:
            bad_narration.append(nid or "?")
        if take and take not in takes:
            takes.append(take)
        host = shot_by_id.get(shot)
        if shot and host is None:
            unknown_shots.append(shot)
        inside = bool(host is not None
                      and start >= host["start_s"]
                      - 1e-9
                      and end <= host["end_s"] + 1e-9)
        if host is not None and not inside:
            narration_outside.append(nid or "?")
        if host is not None:
            host["narration"] += 1
        narration_rows.append({
            "id": nid, "shot": shot, "take": take,
            "text": text,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "inside_shot": inside})

    render_rows, bad_renders = [], []
    stale_renders, failed_renders = [], []
    pending_renders, double_renders = [], []
    seen_render_shots = {}
    for item in renders or []:
        if not isinstance(item, dict):
            raise ValueError("render must be a dict")
        rid = _text(item, "id")
        shot = _text(item, "shot")
        revision = _text(item, "board_revision")
        status = _text(item, "status").lower()
        bad = bool(not rid or not revision
                   or status
                   not in BOARDCLOCK_RENDER_STATUSES)
        if bad:
            bad_renders.append(rid or "?")
        seen_render_shots[shot] = \
            seen_render_shots.get(shot, 0) + 1
        if seen_render_shots[shot] > 1 and shot:
            double_renders.append(shot)
        host = shot_by_id.get(shot)
        if shot and host is None:
            unknown_shots.append(shot)
        bound = bool(approved is not None
                     and revision == approved)
        if revision and not bound:
            stale_renders.append(
                "%s:%s!=%s" % (rid or "?", revision,
                               approved))
        if status == "failed":
            failed_renders.append(rid or "?")
        if status == "pending":
            pending_renders.append(rid or "?")
        if host is not None and \
                seen_render_shots[shot] == 1:
            host["render_status"] = status
            host["bound"] = bound
        render_rows.append({
            "id": rid, "shot": shot,
            "board_revision": revision,
            "status": status, "bound": bound})

    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"),
                   "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(item, "text")
        if start < 0 or end > duration + 1e-9:
            timeline_outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        cspans.append((start, end))
        if wps > 4.0:
            fast_captions.append(text[:24])
    for row in shot_rows:
        if row["start_s"] < 0 or row["end_s"] \
                > duration + 1e-9:
            timeline_outside.append(row["id"] or "?")

    def _union(spans):
        covered, cur = 0.0, None
        for start, end in sorted(spans):
            start = max(0.0, start)
            end = min(duration, end)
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
        return covered

    def _dups(values):
        seen = {}
        for value in values:
            if value:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items()
                      if v > 1)

    def _mix(rows, key):
        out = {}
        for row in rows:
            if row[key]:
                out[row[key]] = out.get(row[key], 0) + 1
        return dict(sorted(out.items()))

    def _rollup(key):
        out = {}
        for row in shot_rows:
            name = row[key] or "(none)"
            lane = out.setdefault(name, {
                "shots": 0, "labels": 0,
                "narration": 0, "rendered": 0})
            lane["shots"] += 1
            lane["labels"] += row["labels"]
            lane["narration"] += row["narration"]
            if row["render_status"] in (
                    "rendered", "stills"):
                lane["rendered"] += 1
        return dict(sorted(out.items()))

    labels_by_text = {}
    for row in shot_rows:
        if row["label"]:
            labels_by_text.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    unrendered = [r["id"] for r in shot_rows
                  if r["render_status"] is None]
    rendered_shots = [
        r["id"] for r in shot_rows
        if r["render_status"] in ("rendered",
                                  "stills")
        and r["bound"]]
    export_batch = [{
        "shot": r["id"], "chapter": r["chapter"],
        "kind": r["kind"], "start_s": r["start_s"],
        "end_s": r["end_s"], "labels": r["labels"],
        "render_status": r["render_status"]}
        for r in ordered if r["id"] in rendered_shots]
    board_coverage = round(_union(
        [(r["start_s"], r["end_s"])
         for r in shot_rows]) / duration, 6)
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "approved_revision": approved,
        "shots": shot_rows,
        "labels": label_rows,
        "narration": narration_rows,
        "renders": render_rows,
        "captions": caption_rows,
        "stats": {
            "shots": len(shot_rows),
            "labels": len(label_rows),
            "narration": len(narration_rows),
            "renders": len(render_rows),
            "kind_mix": _mix(shot_rows, "kind"),
            "render_mix": _mix(render_rows, "status"),
            "chapters": _rollup("chapter"),
            "templates": _rollup("template"),
            "chapter_rail": chapter_rail,
            "chapter_count": len(chapter_rail),
            "board_coverage": board_coverage,
            "gaps": gaps,
            "overlaps": overlaps,
            "order_breaks": order_breaks,
            "takes": sorted(takes),
            "one_take": len(takes) == 1,
            "rendered_shots": rendered_shots,
            "export_batch": export_batch,
            "export_ready": len(export_batch),
            "ship_ready": bool(
                shot_rows and board_coverage >= 0.999
                and not gaps and not overlaps
                and not stale_renders
                and not unrendered
                and not failed_renders
                and len(rendered_shots)
                == len(shot_rows)),
            "stale_renders": sorted(set(stale_renders)),
            "failed_renders": sorted(
                set(failed_renders)),
            "pending_renders": sorted(
                set(pending_renders)),
            "unrendered_shots": unrendered,
            "double_renders": sorted(
                set(double_renders)),
            "unknown_shots": sorted(set(unknown_shots)),
            "label_outside_shot": sorted(
                set(label_outside)),
            "narration_outside_shot": sorted(
                set(narration_outside)),
            "bad_shots": sorted(set(bad_shots)),
            "bad_labels": sorted(set(bad_labels)),
            "bad_narration": sorted(set(bad_narration)),
            "bad_renders": sorted(set(bad_renders)),
            "missing_chapter": sorted(
                set(missing_chapter)),
            "missing_template": sorted(
                set(missing_template)),
            "duplicate_shots": _dups(
                [r["id"] for r in shot_rows]),
            "duplicate_labels": _dups(
                [r["id"] for r in label_rows]),
            "duplicate_orders": _dups(
                [str(r["order"]) for r in shot_rows]),
            "shots_without_labels": [
                r["id"] for r in shot_rows
                if r["labels"] == 0],
            "shots_without_narration": [
                r["id"] for r in shot_rows
                if r["narration"] == 0],
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in shot_rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(
                    labels_by_text.items())
                if len(v) > 1},
            "caption_coverage": round(
                _union(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_shots": not shot_rows,
            "no_renders": not render_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def boardclock_at(title, shots, labels, narration,
                  renders, duration_s, shot_id,
                  **kwargs):
    """Shot row + its labels/narration/renders (or
    the chapter-rail summary); unknown shot
    refused."""
    req = boardclock_compile(
        title, shots, labels, narration, renders,
        duration_s, **kwargs)
    wanted = str(shot_id or "").strip()
    if wanted.lower() == "rail":
        st = req["stats"]
        return {"rail": {
            "chapter_rail": st["chapter_rail"],
            "export_batch": st["export_batch"],
            "ready": st["export_ready"],
            "ship_ready": st["ship_ready"],
            "board_coverage": st["board_coverage"],
            "stale_renders": st["stale_renders"],
            "unrendered_shots":
                st["unrendered_shots"]},
            "shot_count": st["shots"],
            "label_count": st["labels"]}
    for row in req["shots"]:
        if row["id"] == wanted:
            return {"shot": dict(row),
                    "labels": [
                        dict(r) for r in req["labels"]
                        if r["shot"] == wanted],
                    "narration": [
                        dict(r)
                        for r in req["narration"]
                        if r["shot"] == wanted],
                    "renders": [
                        dict(r) for r in req["renders"]
                        if r["shot"] == wanted]}
    raise ValueError("unknown shot %r" % (shot_id,))


def boardclock_export_json_text(
        title, shots, labels, narration, renders,
        duration_s, **kwargs):
    """Board-clock export as JSON text, one row per
    bound rendered shot plus the chapter rail."""
    req = boardclock_compile(
        title, shots, labels, narration, renders,
        duration_s, **kwargs)
    st = req["stats"]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "approved_revision":
                   req["approved_revision"],
               "shots": st["shots"],
               "labels": st["labels"],
               "narration": st["narration"],
               "renders": st["renders"],
               "rendered": len(st["rendered_shots"]),
               "chapters": st["chapter_count"],
               "board_coverage": st["board_coverage"],
               "one_take": st["one_take"],
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "chapter_rail": st["chapter_rail"],
               "export_batch": st["export_batch"],
               "shot_rows": req["shots"],
               "label_rows": req["labels"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def boardclock_export_csv_text(
        title, shots, labels, narration, renders,
        duration_s, **kwargs):
    """One row per board shot as CSV, plus a totals
    row."""
    payload = json.loads(boardclock_export_json_text(
        title, shots, labels, narration, renders,
        duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["shot", "kind", "chapter",
                     "start_s", "end_s", "labels",
                     "render_status", "bound"])
    for row in payload["shot_rows"]:
        writer.writerow(
            [row["id"], row["kind"], row["chapter"],
             row["start_s"], row["end_s"],
             row["labels"],
             row["render_status"] or "unrendered",
             row["bound"]])
    writer.writerow(
        ["total", payload["shots"], payload["labels"],
         payload["narration"], payload["renders"],
         payload["rendered"], payload["chapters"],
         payload["ship_ready"]])
    return buffer.getvalue()


def boardclock_chapters_text(
        title, shots, labels, narration, renders,
        duration_s, **kwargs):
    """Chapter rail lines read from the board, one
    per chapter, plus a totals line."""
    req = boardclock_compile(
        title, shots, labels, narration, renders,
        duration_s, **kwargs)
    rows = []
    for entry in req["stats"]["chapter_rail"]:
        rows.append(
            "chapter %.3f %s first-shot %s"
            % (entry["start_s"], entry["chapter"],
               entry["shot"]))
    for row in req["shots"]:
        rows.append(
            "shot %s %s %.3f-%.3f chapter %s "
            "labels %d render %s %s"
            % (row["id"], row["kind"],
               row["start_s"], row["end_s"],
               row["chapter"], row["labels"],
               row["render_status"] or "unrendered",
               row["label"]))
    st = req["stats"]
    rows.append(
        "shots %d labels %d narration %d renders %d "
        "chapters %d board %.0f%% captions %.0f%%"
        % (st["shots"], st["labels"],
           st["narration"], st["renders"],
           st["chapter_count"],
           100 * st["board_coverage"],
           100 * st["caption_coverage"]))
    return "\n".join(rows) + "\n"


def boardclock_manifest_text(
        title, shots, labels, narration, renders,
        duration_s, **kwargs):
    """Board-clock manifest with the bound render
    per shot and the chapter rail."""
    req = boardclock_compile(
        title, shots, labels, narration, renders,
        duration_s, **kwargs)
    st = req["stats"]
    rows = ["# boardclock %s %.3fs %d shots "
            "%d labels chapters %d ship %s "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["shots"], st["labels"],
               st["chapter_count"], st["ship_ready"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["shots"]:
        rows.append(
            "shot %s order %s %.3f-%.3f %s "
            "chapter %s template %s labels %d "
            "narration %d render %s bound %s %s"
            % (row["id"], row["order"],
               row["start_s"], row["end_s"],
               row["kind"], row["chapter"],
               row["template"], row["labels"],
               row["narration"],
               row["render_status"] or "unrendered",
               row["bound"], row["label"]))
    for entry in st["chapter_rail"]:
        rows.append(
            "rail %.3f %s %s"
            % (entry["start_s"], entry["chapter"],
               entry["shot"]))
    rows.append(
        "board gaps %s overlaps %s stale-renders %s "
        "unrendered %s takes %s"
        % (st["gaps"] or "none",
           st["overlaps"] or "none",
           st["stale_renders"] or "none",
           st["unrendered_shots"] or "none",
           st["takes"] or "none"))
    return "\n".join(rows) + "\n"


def boardclock_png_bytes(
        title, shots, labels, narration, renders,
        duration_s, **kwargs):
    """Shot columns on the board clock + lanes."""
    from PIL import Image, ImageDraw
    req = boardclock_compile(
        title, shots, labels, narration, renders,
        duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "boardclock %s: %d shots %d labels "
              "chapters %d board %.0f%%"
              % (req["title"], st["shots"],
                 st["labels"], st["chapter_count"],
                 100 * st["board_coverage"]),
              fill=(240, 240, 245))
    rows = req["shots"][:7]
    col_w = 1000 // max(1, len(rows))
    palette = {"rendered": (53, 165, 140),
               "stills": (233, 196, 106),
               "pending": (120, 120, 140),
               "failed": (200, 60, 60)}
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        draw.rectangle([x, 60, x + col_w - 12, 330],
                       outline=(240, 240, 245), width=1)
        fill = palette.get(row["render_status"],
                           (90, 90, 105))
        draw.rectangle(
            [x + 8, 170, x + col_w - 20, 260],
            fill=fill)
        draw.text((x + 8, 70), row["id"][:16],
                  fill=(240, 240, 245))
        draw.text((x + 8, 90), row["kind"][:16],
                  fill=(200, 200, 215))
        draw.text((x + 8, 110),
                  "%.1f-%.1fs" % (row["start_s"],
                                  row["end_s"]),
                  fill=(200, 200, 215))
        draw.text((x + 8, 130),
                  row["chapter"][:16],
                  fill=(200, 200, 215))
        draw.text((x + 8, 268),
                  "labels %d" % row["labels"],
                  fill=(160, 160, 175))
        draw.text((x + 8, 286), row["label"][:16],
                  fill=(160, 160, 175))
    y = 356
    lane_rows = req["shots"][:8]
    lane_w = 860 // max(1, len(lane_rows))
    for status in BOARDCLOCK_RENDER_STATUSES:
        draw.text((50, y), status,
                  fill=(240, 240, 245))
        for index, shot in enumerate(lane_rows):
            x = 190 + index * lane_w
            if shot["render_status"] == status:
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    fill=palette.get(
                        status, (90, 90, 105)))
            else:
                draw.rectangle(
                    [x, y, x + lane_w - 12, y + 12],
                    outline=(90, 90, 105), width=1)
        y += 22
    notes = [
        "ship %s export %d one-take %s captions %.0f%%"
        % (st["ship_ready"], st["export_ready"],
           st["one_take"],
           100 * st["caption_coverage"]),
        "boardclock sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def boardclock_svg_text(
        title, shots, labels, narration, renders,
        duration_s, **kwargs):
    """Shot blocks on the board clock as SVG."""
    req = boardclock_compile(
        title, shots, labels, narration, renders,
        duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    rows = req["shots"][:7]
    col_w = 1000 // max(1, len(rows))
    fills = {"rendered": "#35a58c",
             "stills": "#e9c46a",
             "pending": "#78788c",
             "failed": "#c83c3c"}
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        out.append(
            '<rect id="shot-%s" x="%d" y="80" '
            'width="%d" height="140" fill="%s"/>'
            % (row["id"], x, col_w - 12,
               fills.get(row["render_status"],
                         "#5a5a69")))
        out.append(
            '<text x="%d" y="244" fill="#f0f0f5" '
            'font-size="12">%s %.1f-%.1fs</text>'
            % (x + 4, row["id"], row["start_s"],
               row["end_s"]))
        out.append(
            '<text x="%d" y="262" fill="#a0a0af" '
            'font-size="11">%s %s</text>'
            % (x + 4, row["kind"], row["chapter"]))
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">boardclock %s: %d shots, '
        '%d labels, chapters %d</text>'
        % (req["title"], req["stats"]["shots"],
           req["stats"]["labels"],
           req["stats"]["chapter_count"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "approved_revision":
                d.get("approved_revision")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("boardclock-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("boardclock-licence", "error",
            "licence %r is not contract-only "
            "(zeative/motion-educator, MIT per "
            "listing; house pattern keeps the host "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = boardclock_compile(
            d.get("title"), d.get("shots"),
            d.get("labels"), d.get("narration"),
            d.get("renders"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("boardclock-invalid-input", "error",
            str(exc),
            "declare shots/labels/narration/renders "
            "the compiler can hold",
            "shots")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"shots": st["shots"],
                 "labels": st["labels"],
                 "chapters": st["chapter_count"],
                 "export_ready": st["export_ready"],
                 "board_coverage":
                     st["board_coverage"],
                 "sha256": proof["sha256"]}
        if st["no_shots"] or st["no_renders"]:
            add("boardclock-empty", "error",
                "no shots or renders declared",
                "declare the board and its renders",
                "shots")
        if st["duplicate_shots"] \
                or st["duplicate_labels"] \
                or st["duplicate_orders"]:
            add("boardclock-duplicate-id", "error",
                "duplicate shot/label/order %s %s %s"
                % (st["duplicate_shots"],
                   st["duplicate_labels"],
                   st["duplicate_orders"]),
                "one id and order per board shot",
                "shots")
        if st["bad_shots"] or st["bad_labels"] \
                or st["bad_narration"] \
                or st["bad_renders"]:
            add("boardclock-bad-input", "error",
                "bad shot/label/narration/render "
                "%s %s %s %s, missing chapter %s, "
                "missing template %s"
                % (st["bad_shots"], st["bad_labels"],
                   st["bad_narration"],
                   st["bad_renders"],
                   st["missing_chapter"],
                   st["missing_template"]),
                "kinds, chapters and templates on "
                "shots; part and anchor on labels; "
                "take on narration; revision and "
                "status on renders",
                "shots")
        if st["gaps"] or st["overlaps"] \
                or st["order_breaks"]:
            add("boardclock-board-clock", "error",
                "board does not tile the clock: "
                "gaps %s overlaps %s order %s"
                % (st["gaps"], st["overlaps"],
                   st["order_breaks"]),
                "shots tile the duration in board "
                "order with no gap or overlap",
                "boardclock")
        if st["unknown_shots"]:
            add("boardclock-unknown-shot", "error",
                "label/narration/render on unknown "
                "shot(s) %s" % (st["unknown_shots"],),
                "pin and render declared shots only",
                "labels")
        if st["label_outside_shot"]:
            add("boardclock-label-outside", "error",
                "pinned label(s) outside their shot "
                "%s" % (st["label_outside_shot"],),
                "keep each label inside its shot "
                "window", "labels")
        if st["narration_outside_shot"]:
            add("boardclock-narration-outside",
                "error",
                "narration outside its shot %s"
                % (st["narration_outside_shot"],),
                "cut the take to the board windows",
                "narration")
        if st["stale_renders"]:
            add("boardclock-stale-render", "error",
                "render board revision differs from "
                "the approved revision %s"
                % (st["stale_renders"],),
                "approve the board first, then "
                "render from that revision",
                "approval")
        if st["unrendered_shots"] \
                or st["failed_renders"] \
                or st["double_renders"]:
            add("boardclock-unrendered", "error",
                "unrendered %s failed %s double %s"
                % (st["unrendered_shots"],
                   st["failed_renders"],
                   st["double_renders"]),
                "one finished render per board shot",
                "approval")
        if st["timeline_outside"]:
            add("boardclock-timeline-outside",
                "error",
                "shot/caption outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the board inside the duration",
                "captioned")
        if st["caption_coverage"] < 0.5:
            add("boardclock-caption-coverage",
                "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("boardclock-unlabelled", "warning",
                "unlabelled shot(s) %s"
                % (st["unlabelled"],),
                "label every board shot", "shots")
        if not st["one_take"]:
            add("boardclock-multi-take", "warning",
                "narration takes %s, not one take"
                % (st["takes"],),
                "record one take and cut it to the "
                "board", "narration")
        if st["pending_renders"]:
            add("boardclock-pending-render",
                "warning",
                "pending render(s) %s"
                % (st["pending_renders"],),
                "finish pending renders before "
                "shipping", "approval")
        if st["shots_without_labels"]:
            add("boardclock-no-pinned-labels",
                "warning",
                "shot(s) without pinned labels %s"
                % (st["shots_without_labels"],),
                "pin a label to the part each shot "
                "teaches", "labels")
        if st["shots_without_narration"]:
            add("boardclock-no-narration", "warning",
                "shot(s) without narration %s"
                % (st["shots_without_narration"],),
                "give every shot its narration "
                "segment", "narration")
        if st["duplicate_label_text"]:
            add("boardclock-duplicate-label",
                "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per board shot", "shots")
        if st["fast_captions"]:
            add("boardclock-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("boardclock-rendered-mismatch",
                    "error",
                    "rendered boardclock compile "
                    "differs from boardclock_compile "
                    "output",
                    "ship boardclock_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in BOARDCLOCK_STATUSES:
        add("boardclock-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("boardclock-output-failed", "error",
            "boardclock marked failed",
            "recompile the board; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'boardclock', raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'boardclock',
        ('board', 'licence', 'title', 'shots',
         'labels', 'narration', 'renders',
         'duration_s', 'approved_revision'),
        _compile_kwargs)


def boardclock_plan(d):
    """Plan the boardclock gate. ``d`` is
    {"board": {"name"}, "licence":
    "contract-only", "title", "shots", "labels",
    "narration", "renders", "duration_s",
    "approved_revision", "captions",
    "rendered": <boardclock_compile output>,
    "status", "accepted": [...]}. Ready needs
    zero errors AND completeness AND
    verification."""
    return _gate_plan("boardclock",
                      _normalise,
                      _evaluate, d)


def boardclock_check(plan):
    """Validate a :func:`boardclock_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("boardclock", "a",
                       _evaluate,
                       boardclock_coverage, plan)


def boardclock_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(boardclock_check,
                        boardclock_text, plan)


def boardclock_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("boardclock",
                      boardclock_check, plan)


def boardclock_coverage():
    """The seven boardclock guarantees, all
    enforced, plus honest pipeline coverage: the
    board compiles itself (shots tiling the clock
    in board order, pinned labels inside their
    shot, one-take narration cut to the board,
    renders bound to the approved board revision,
    chapter rail read from the board, caption
    coverage); the motion-educator host (MIT per
    listing, contract only by house pattern),
    template rendering, voice and host file write
    stay outside."""
    return _gate_coverage(
        BOARDCLOCK_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('boardclock', 'covered',
          'shots tile the clock in board order'),
         ('labels', 'covered',
          'pinned part labels inside their shot'),
         ('narration', 'covered',
          'one take cut to board windows'),
         ('approval', 'covered',
          'renders bound to approved revision'),
         ('chapters', 'covered',
          'rail and export read from the board'),
         ('captioned', 'covered',
          'coverage, reading speed, renders')])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    shots, labels, narration, renders, duration_s}
    فيُجمَّع هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "boardclock needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("shots") is None \
                or bundle.get("labels") is None \
                or bundle.get("narration") is None \
                or bundle.get("renders") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "boardclock needs rendered, or "
                "title+shots+labels+narration+"
                "renders+duration_s")
        bundle["rendered"] = boardclock_compile(
            bundle["title"], bundle["shots"],
            bundle["labels"], bundle["narration"],
            bundle["renders"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = boardclock_report(boardclock_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الستوري بورد كساعة الفيلم: لقطات "
        "تفكيك ودوران ودفع وانفجار وتجميع وخلاصة "
        "بترتيب اللوحة تُبلّط المدة بفصول وقوالب، "
        "ووسوم مثبّتة بأجزاء ومراسٍ داخل لقطاتها، "
        "وتعليق بلقطة واحدة مقصوص على اللوحة، "
        "ورندرات مربوطة بمراجعة اللوحة المعتمدة "
        "فالبائت يحظر، وسكة فصول من اللوحة ودفعة "
        "تصدير، وورقة لقطات PNG ومخطط SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(boardclock storyboard clock teardown "
        "orbit push_in explode assemble recap "
        "pinned labels one take approved revision "
        "stale render chapter rail export batch "
        "auditable)",
        "board{name}, licence, title, shots, "
        "labels, narration, renders, duration_s, "
        "approved_revision?, captions?, rendered? "
        "| title+shots+labels+narration+renders+"
        "duration_s, accepted?"),
}
