"""بوابة قفل فصول مقطع المستودع (film.actlock).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``actlock`` في القلم الحي (run170): عقد
قفل فصول لفيلم تعريفي قصير عن مستودع — جملة
قصة واحدة (ألم ثم حركة ثم انعطافة ثم عائد)
تُعلن قبل أي رسم، وفصول بأنواع pain وmove
وtwist وpayoff وother تُبلّط المدة ولكل فصل
وصف بصري يُقرأ والتعليقات صامتة وحالة draft
أو accepted أو frozen، وكل رقم يظهر على
الشاشة معلن بقيمة ومعروض ومصدر من المستودع
ومربوط بفصل معروف ويُعرض حرفيًا كما هو،
والفصول المقبولة تُجمّد بهاش بعد فحص ورقة
الاتصال والحركة وأي تغيير بعد التجميد يحظر،
وحزمة تصدير HTML مع MP4 أو GIF وانحراف
المدة عن الهدف المعلن مقاس، ومجسّات {t_s,
expect_act} تُتحقق ضد الفصل المحسوب عند
الزمن، وتغطية تعليقات مقاسة. نموذج
LeonChen7/video4repo مدروس منها (MIT per
README كما دوّن القلم، منشور 2026-12-11؛ مهارة
وكيل وCLI يحوّلان مستودعًا إلى فيلم تعريفي
ثنائي الأبعاد من 45 ثانية: جملة قصة قبل الرسم
وفصول تُقرأ صامتة وأرقام من المستودع وملف لكل
فصل وتجميد المقبول وفحص ورقة اتصال وحركة
وحزمة مشغّل HTML وتصدير MP4/GIF؛ عقد فقط،
المضيف خارجًا) — لا مضيف ولا كود ولا نص
مضمّن، ولا يُدّعى أن تصيير المضيف أو كتابة
ملفاته شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث actlock وvideo4repo في white_rose
لم يجد شيئًا): ``film.boardclock`` اللوحة
كساعة فيلم، و``film.revdeck`` موافقات مراجعة
على نسخ، و``film.demoreel`` بكرة سيناريو؛ لا
شيء قبلها قفل فصول قصة بأربعة أنواع مرتبة
وأرقام مصدرية حرفية وتجميد بهاش وحزمة تصدير
وانحراف هدف في بوابة واحدة.

- :func:`actlock_compile` تجميع العقد.
- :func:`actlock_at` حالة المقطع عند زمن.
- :func:`actlock_export_json_text` تصدير JSON.
- :func:`actlock_export_csv_text` تصدير CSV.
- :func:`actlock_png_bytes` ورقة فصول PNG.
- :func:`actlock_svg_text` كتل فصول SVG.
- :func:`actlock_chapters_text` تقرير مجمع
  بنوع الفصل markdown.
- :func:`actlock_manifest_text` بيان القفل.
- البوابة ``actlock_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, acts, numbers, duration_s, story,
  probes, captions, target_s, exports, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات
  بكود دقيق + سبب.

حد صريح: مضيف video4repo (MIT per README،
عقد فقط) وتصييره وكتابة ملفات المضيف يبقون
خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا محليًا.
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

CAPABILITY = "film.actlock"

ACTLOCK_GUARANTEES = (
    ("declared", "a named board and a contract-only "
     "licence are required (LeonChen7/video4repo, "
     "MIT per README, published 2026-12-11; an "
     "agent skill plus CLI that turns a repository "
     "into a 45-second 2D trailer: story sentence "
     "first, muted-readable acts, numbers sourced "
     "from the repo, one scaffold file per act, "
     "accepted acts frozen, contact-sheet and "
     "motion checks, HTML player bundle, MP4/GIF "
     "export; house pattern contract-only, host "
     "outside, nothing copied, and claiming a "
     "non-contract licence blocks)"),
    ("story", "one story sentence is declared before "
     "any act is judged: a missing sentence blocks, "
     "an over-long one warns, and the pain, move, "
     "twist and payoff acts must all be present in "
     "that order"),
    ("acts", "each act declares id, label, kind "
     "(pain/move/twist/payoff/other), start/end, a "
     "visual that reads with captions muted and a "
     "status (draft/accepted/frozen); acts tile the "
     "duration in order, overlaps and acts outside "
     "the duration block, tiling gaps warn, a "
     "missing visual blocks and a thin one warns"),
    ("numbers", "real data only: each on-screen "
     "number declares id, label, value, shown value "
     "and repo source and binds to a known act; an "
     "unsourced number, a shown value that differs "
     "from the sourced value, or an unknown act "
     "blocks"),
    ("freeze", "accepted acts lock: a frozen act "
     "keeps the hash it froze at and any later "
     "change blocks; accepted and frozen acts must "
     "have passed both contact-sheet and motion "
     "checks, and draft acts warn"),
    ("exports", "the bundle is complete: an HTML "
     "player plus MP4 or GIF is declared, unknown "
     "export kinds block, duration drift from the "
     "declared target is measured (far blocks, off "
     "warns), and probes {t_s, expect_act} are "
     "verified against the computed act"),
    ("totals", "totals are measured: acts by kind "
     "and status, frozen/accepted/draft counts, "
     "sourced and mismatched numbers, tiling "
     "coverage, contact/motion checks, probes "
     "passed, caption coverage and reading speed "
     "with captions under half blocking; the "
     "per-act report, sheet, SVG, manifest and "
     "export JSON/CSV are compiled deterministically "
     "and hashed"),
)
ACTLOCK_STATUSES = ("completed", "failed")
ACTLOCK_MAX_ITEMS = 65536
ACTLOCK_KINDS = ("pain", "move", "twist", "payoff",
                 "other")
ACTLOCK_STORY_KINDS = ("pain", "move", "twist",
                       "payoff")
ACTLOCK_ACT_STATUSES = ("draft", "accepted", "frozen")
ACTLOCK_EXPORTS = ("html", "mp4", "gif")


def _num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("actlock %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("actlock %s must be a number"
                         % what)
    if out != out or out in (float("inf"), float("-inf")):
        raise ValueError("actlock %s must be finite" % what)
    return out


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _state_at(acts, t_s):
    """Computed trailer state at t_s: the containing
    act (the last act at the exact end), its kind and
    status and progress through it; hashed."""
    ordered = sorted(acts, key=lambda r: r["start_s"])
    current = None
    for row in ordered:
        if row["start_s"] <= t_s < row["end_s"]:
            current = row
            break
    if current is None and ordered \
            and t_s == ordered[-1]["end_s"]:
        current = ordered[-1]
    state = {"t_s": round(t_s, 6),
             "act": current["id"] if current else None,
             "kind": current["kind"] if current else None,
             "status": current["status"]
             if current else None,
             "progress": round(
                 (t_s - current["start_s"])
                 / max(current["end_s"]
                       - current["start_s"], 1e-9), 6)
             if current else None}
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


def actlock_compile(title, acts, numbers, duration_s,
                    story="", probes=None, captions=None,
                    target_s=45.0, exports=None):
    """Compile a repo-trailer act-lock contract: one
    story sentence declared before drawing, acts
    tiling the film that each read muted, every
    on-screen number sourced and shown verbatim,
    accepted acts frozen by hash after contact-sheet
    and motion checks, and a complete HTML plus
    MP4/GIF bundle. Distinct from boardclock (board
    as film clock) and revdeck (review approvals):
    this compiles the trailer's act lock and its
    real-data rule."""
    if not str(title or "").strip():
        raise ValueError("actlock title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("actlock duration_s must be > 0")
    for name, value in (("acts", acts),
                        ("numbers", numbers),
                        ("probes", probes),
                        ("captions", captions),
                        ("exports", exports)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > ACTLOCK_MAX_ITEMS):
            raise ValueError("actlock %s must be a list"
                             % name)
    target = _num(target_s, "target_s")
    bad_format = []
    if target <= 0:
        bad_format.append("target_s")
    story_text = str(story or "").strip()
    story_words = len(story_text.split())

    act_rows, bad_acts, outside = [], [], []
    for item in acts or []:
        if not isinstance(item, dict):
            raise ValueError("actlock act must be a dict")
        aid = str(item.get("id") or "")
        kind = str(item.get("kind") or "")
        status = str(item.get("status") or "")
        start = round(_num(item.get("start_s"),
                           "start_s"), 6)
        end = round(_num(item.get("end_s"), "end_s"), 6)
        visual = str(item.get("visual") or "").strip()
        if not aid or kind not in ACTLOCK_KINDS \
                or status not in ACTLOCK_ACT_STATUSES \
                or end <= start:
            bad_acts.append(aid or "?")
        if start < 0 or end > duration:
            outside.append(aid or "?")
        act_rows.append({
            "id": aid,
            "label": str(item.get("label") or ""),
            "kind": kind, "status": status,
            "start_s": start, "end_s": end,
            "visual": visual,
            "visual_words": len(visual.split()),
            "hash": str(item.get("hash") or ""),
            "frozen_hash": str(
                item.get("frozen_hash") or ""),
            "contact_sheet": bool(
                item.get("contact_sheet")),
            "motion_checked": bool(
                item.get("motion_checked"))})
    act_ids = [r["id"] for r in act_rows if r["id"]]
    act_set = set(act_ids)
    ordered = sorted(act_rows, key=lambda r: r["start_s"])
    starts = [r["start_s"] for r in act_rows]
    unsorted = starts != sorted(starts)
    overlaps, gaps = [], []
    for a, b in zip(ordered, ordered[1:]):
        if b["start_s"] < a["end_s"]:
            overlaps.append("%s/%s" % (a["id"], b["id"]))
        elif b["start_s"] > a["end_s"]:
            gaps.append("%s->%s" % (a["id"], b["id"]))
    if ordered and ordered[0]["start_s"] > 0:
        gaps.append("start")
    if ordered and ordered[-1]["end_s"] < duration:
        gaps.append("end")
    story_positions = {}
    for index, row in enumerate(ordered):
        if row["kind"] in ACTLOCK_STORY_KINDS \
                and row["kind"] not in story_positions:
            story_positions[row["kind"]] = index
    missing_kinds = [k for k in ACTLOCK_STORY_KINDS
                     if k not in story_positions]
    kind_order_ok = not missing_kinds and [
        story_positions[k]
        for k in ACTLOCK_STORY_KINDS] == sorted(
            story_positions[k]
            for k in ACTLOCK_STORY_KINDS)
    no_visual = [r["id"] for r in act_rows
                 if not r["visual"]]
    thin_visual = [r["id"] for r in act_rows
                   if 0 < r["visual_words"] < 4]
    frozen_changed = [
        r["id"] for r in act_rows
        if r["status"] == "frozen"
        and (not r["frozen_hash"]
             or r["hash"] != r["frozen_hash"])]
    unchecked = [
        r["id"] for r in act_rows
        if r["status"] in ("accepted", "frozen")
        and not (r["contact_sheet"]
                 and r["motion_checked"])]
    draft = [r["id"] for r in act_rows
             if r["status"] == "draft"]

    number_rows, bad_numbers = [], []
    unsourced, mismatched, unknown_act = [], [], []
    for item in numbers or []:
        if not isinstance(item, dict):
            raise ValueError(
                "actlock number must be a dict")
        nid = str(item.get("id") or "")
        value = str(item.get("value") or "")
        shown = str(item.get("shown", value) or "")
        source = str(item.get("source") or "").strip()
        act = str(item.get("act") or "")
        if not nid or not value:
            bad_numbers.append(nid or "?")
        if not source:
            unsourced.append(nid or "?")
        if shown != value:
            mismatched.append(
                "%s:%s!=%s" % (nid, shown, value))
        if act not in act_set:
            unknown_act.append(nid or "?")
        number_rows.append({
            "id": nid,
            "label": str(item.get("label") or ""),
            "value": value, "shown": shown,
            "source": source, "act": act})
    export_rows = [str(e).strip().lower()
                   for e in (exports or [])]
    bad_exports = sorted({e for e in export_rows
                          if e not in ACTLOCK_EXPORTS})
    missing_exports = []
    if "html" not in export_rows:
        missing_exports.append("html")
    if not ({"mp4", "gif"} & set(export_rows)):
        missing_exports.append("mp4|gif")

    duplicate_acts = _duplicates(act_ids)
    duplicate_numbers = _duplicates(
        [r["id"] for r in number_rows if r["id"]])
    labels = {}
    for row in act_rows:
        if row["label"]:
            labels.setdefault(row["label"].lower(),
                              []).append(row["id"])
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError(
                "actlock probe must be a dict")
        t_s = round(_num(probe.get("t_s"),
                         "probe t_s"), 6)
        expect = str(probe.get("expect_act") or "")
        row = {"t_s": t_s, "expect_act": expect,
               "passed": False, "act": None}
        if expect not in act_set:
            probe_unknown.append(expect or "?")
        elif t_s < 0 or t_s > duration:
            probe_outside.append("%s@%s" % (expect, t_s))
        else:
            state = _state_at(act_rows, t_s)
            row["act"] = state["act"]
            row["passed"] = state["act"] == expect
            if not row["passed"]:
                probe_mismatches.append(
                    "%s@%s" % (expect, t_s))
        probe_rows.append(row)
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _num(scene.get("start_s"),
                     "caption start_s")
        end = _num(scene.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        caption_rows.append({"start_s": round(start, 6),
                             "end_s": round(end, 6),
                             "text": text})
        cspans.append((max(start, 0.0),
                       min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(text.split()) / (end - start) > 4:
            fast_captions.append(text[:24])
    covered = _covered_seconds(
        [(r["start_s"], r["end_s"]) for r in act_rows])
    probes_passed = sum(1 for r in probe_rows
                        if r["passed"])
    drift = (abs(duration - target) / target
             if target > 0 else 0.0)
    out = {
        "title": str(title),
        "duration_s": round(duration, 6),
        "target_s": round(target, 6),
        "story": story_text,
        "exports": export_rows,
        "acts": act_rows, "numbers": number_rows,
        "probes": probe_rows, "captions": caption_rows,
        "stats": {
            "acts": len(act_rows),
            "kind_mix": {k: sum(
                1 for r in act_rows if r["kind"] == k)
                for k in ACTLOCK_KINDS},
            "status_mix": {s: sum(
                1 for r in act_rows
                if r["status"] == s)
                for s in ACTLOCK_ACT_STATUSES},
            "frozen": sum(1 for r in act_rows
                          if r["status"] == "frozen"),
            "accepted": sum(1 for r in act_rows
                            if r["status"]
                            == "accepted"),
            "draft": draft,
            "numbers": len(number_rows),
            "sourced": len(number_rows)
            - len(unsourced),
            "unsourced": unsourced,
            "mismatched": mismatched,
            "unknown_act": unknown_act,
            "story_words": story_words,
            "story_missing": not story_text,
            "story_long": story_words > 30,
            "missing_kinds": missing_kinds,
            "kind_order_ok": kind_order_ok,
            "coverage": round(covered / duration, 6),
            "overlaps": overlaps, "gaps": gaps,
            "no_visual": no_visual,
            "thin_visual": thin_visual,
            "frozen_changed": frozen_changed,
            "unchecked": unchecked,
            "contact_checked": sum(
                1 for r in act_rows
                if r["contact_sheet"]),
            "motion_checked": sum(
                1 for r in act_rows
                if r["motion_checked"]),
            "bad_exports": bad_exports,
            "missing_exports": missing_exports,
            "drift": round(drift, 6),
            "drift_block": drift > 0.25,
            "drift_warn": 0.1 < drift <= 0.25,
            "probes": len(probe_rows),
            "probes_passed": probes_passed,
            "probes_failed": len(probe_rows)
            - probes_passed,
            "bad_format": bad_format,
            "bad_acts": sorted(set(bad_acts)),
            "bad_numbers": sorted(set(bad_numbers)),
            "outside": sorted(set(outside)),
            "duplicate_acts": duplicate_acts,
            "duplicate_numbers": duplicate_numbers,
            "probe_mismatches": probe_mismatches,
            "probe_unknown": sorted(set(probe_unknown)),
            "probe_outside": probe_outside,
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in act_rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "unsorted": unsorted,
            "caption_coverage": round(
                _covered_seconds(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_acts": not act_rows,
            "ship_ready": bool(
                act_rows and story_text
                and not bad_format and not bad_acts
                and not bad_numbers and not outside
                and not duplicate_acts
                and not duplicate_numbers
                and not missing_kinds
                and kind_order_ok and not overlaps
                and not no_visual and not unsourced
                and not mismatched and not unknown_act
                and not frozen_changed
                and not unchecked
                and not bad_exports
                and not missing_exports
                and drift <= 0.25
                and not probe_mismatches
                and not probe_unknown
                and not probe_outside
                and not timeline_outside)}}
    out["sha256"] = _digest(out)
    return out


def actlock_at(title, acts, numbers, duration_s, t_s,
               **kwargs):
    """Computed trailer state at t_s: containing act,
    kind, status and progress, hashed; times outside
    the duration are refused."""
    req = actlock_compile(title, acts, numbers,
                          duration_s, **kwargs)
    t_n = _num(t_s, "t_s")
    if not 0 <= t_n <= req["duration_s"]:
        raise ValueError("t_s %r outside [0, %s]"
                         % (t_s, req["duration_s"]))
    state = _state_at(req["acts"], t_n)
    state["title"] = req["title"]
    state["summary"] = {
        "acts": req["stats"]["acts"],
        "frozen": req["stats"]["frozen"],
        "numbers": req["stats"]["numbers"],
        "sourced": req["stats"]["sourced"],
        "probes_passed": req["stats"]["probes_passed"],
        "ship_ready": req["stats"]["ship_ready"]}
    return state


def actlock_export_json_text(title, acts, numbers,
                             duration_s, **kwargs):
    """Act-lock export as JSON text, acts grouped by
    status plus every act, number and probe row."""
    req = actlock_compile(title, acts, numbers,
                          duration_s, **kwargs)
    st = req["stats"]
    grouped = {s: [dict(r) for r in req["acts"]
                   if r["status"] == s]
               for s in ACTLOCK_ACT_STATUSES}
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "target_s": req["target_s"],
               "story": req["story"],
               "exports": req["exports"],
               "acts": st["acts"],
               "kind_mix": st["kind_mix"],
               "status_mix": st["status_mix"],
               "frozen": st["frozen"],
               "numbers": st["numbers"],
               "sourced": st["sourced"],
               "coverage": st["coverage"],
               "probes": st["probes"],
               "probes_passed": st["probes_passed"],
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "by_status": grouped,
               "act_rows": req["acts"],
               "number_rows": req["numbers"],
               "probe_rows": req["probes"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def actlock_export_csv_text(title, acts, numbers,
                            duration_s, **kwargs):
    """One row per act as CSV, plus a totals row."""
    payload = json.loads(actlock_export_json_text(
        title, acts, numbers, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["act", "label", "kind", "status",
                     "start_s", "end_s",
                     "contact_sheet", "motion_checked"])
    for row in payload["act_rows"]:
        writer.writerow([row["id"], row["label"],
                         row["kind"], row["status"],
                         row["start_s"], row["end_s"],
                         row["contact_sheet"],
                         row["motion_checked"]])
    writer.writerow(["total", payload["target_s"],
                     payload["acts"],
                     payload["frozen"],
                     payload["numbers"],
                     payload["sourced"],
                     payload["coverage"],
                     payload["probes_passed"]])
    return buffer.getvalue()


def actlock_chapters_text(title, acts, numbers,
                          duration_s, **kwargs):
    """Per-kind report markdown: the story sentence,
    one heading per kind present, one line per act
    with its numbers, then every probe verdict."""
    req = actlock_compile(title, acts, numbers,
                          duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# actlock %s %.3fs target %.3fs"
                % (req["title"], req["duration_s"],
                   req["target_s"]),
                "story: %s" % req["story"]]
    for kind in ACTLOCK_KINDS:
        kind_acts = [a for a in req["acts"]
                     if a["kind"] == kind]
        if not kind_acts:
            continue
        out_rows.append("## kind %s (%d acts)"
                        % (kind, len(kind_acts)))
        for act in kind_acts:
            nums = [n["id"] for n in req["numbers"]
                    if n["act"] == act["id"]]
            out_rows.append(
                "- %s %s %.1f-%.1fs %s numbers %s"
                % (act["id"], act["label"],
                   act["start_s"], act["end_s"],
                   act["status"],
                   ",".join(nums) or "none"))
    for probe in req["probes"]:
        out_rows.append(
            "probe %s@%.3f act %s passed %s"
            % (probe["expect_act"], probe["t_s"],
               probe["act"], probe["passed"]))
    out_rows.append(
        "acts %d frozen %d numbers %d/%d sourced "
        "coverage %.0f%% probes %d/%d captions %.0f%%"
        % (st["acts"], st["frozen"], st["sourced"],
           st["numbers"], 100 * st["coverage"],
           st["probes_passed"], st["probes"],
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def actlock_manifest_text(title, acts, numbers,
                          duration_s, **kwargs):
    """Act-lock manifest with every act/number/probe
    row."""
    req = actlock_compile(title, acts, numbers,
                          duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# actlock %s %.3fs target %.3fs "
                "acts %d frozen %d numbers %d/%d "
                "exports %s probes %d/%d ship %s "
                "captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   req["target_s"], st["acts"],
                   st["frozen"], st["sourced"],
                   st["numbers"],
                   ",".join(req["exports"]),
                   st["probes_passed"], st["probes"],
                   st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16]),
                "story: %s" % req["story"]]
    for row in req["acts"]:
        out_rows.append(
            "act %s %s %s %s %.1f-%.1fs visual %dw "
            "contact %s motion %s"
            % (row["id"], row["kind"], row["status"],
               row["label"], row["start_s"],
               row["end_s"], row["visual_words"],
               row["contact_sheet"],
               row["motion_checked"]))
    for row in req["numbers"]:
        out_rows.append(
            "number %s %s shown %s source %s act %s"
            % (row["id"], row["value"], row["shown"],
               row["source"] or "none", row["act"]))
    for probe in req["probes"]:
        out_rows.append("probe %s@%.3f passed %s"
                        % (probe["expect_act"],
                           probe["t_s"], probe["passed"]))
    out_rows.append(
        "frozen_changed %s unchecked %s gaps %s"
        % (st["frozen_changed"] or "none",
           st["unchecked"] or "none",
           st["gaps"] or "none"))
    return "\n".join(out_rows) + "\n"


def actlock_png_bytes(title, acts, numbers, duration_s,
                      **kwargs):
    """Act-lock sheet: acts as timeline blocks (frozen
    green, accepted amber, draft red) with kind
    labels, sourced-number ticks, and the computed
    state at the middle time."""
    from PIL import Image, ImageDraw
    req = actlock_compile(title, acts, numbers,
                          duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "actlock %s: %d acts %.0fs target %.0fs "
              "ship %s"
              % (req["title"], st["acts"],
                 req["duration_s"], req["target_s"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "frozen %d accepted %d draft %d "
              "numbers %d/%d sourced probes %d/%d"
              % (st["frozen"], st["accepted"],
                 len(st["draft"]), st["sourced"],
                 st["numbers"], st["probes_passed"],
                 st["probes"]),
              fill=(200, 210, 230))
    draw.text((30, 68), ("story: " + req["story"])[:96],
              fill=(180, 190, 210))
    colours = {"frozen": (53, 165, 140),
               "accepted": (233, 196, 106),
               "draft": (231, 111, 81)}
    span = max(req["duration_s"], 1e-9)
    for index, row in enumerate(req["acts"]):
        x = 30.0 + 1040.0 * row["start_s"] / span
        w = 1040.0 * (row["end_s"]
                      - row["start_s"]) / span
        y = 120.0 + index * 52.0
        draw.rectangle(
            [x, y, x + max(w - 3, 2), y + 36],
            fill=colours.get(row["status"],
                             (160, 160, 170)))
        draw.text((x + 6, y + 4),
                  "%s %s %s" % (row["id"], row["kind"],
                                 row["status"]),
                  fill=(20, 20, 28))
        draw.text((x + 6, y + 20),
                  "%.0f-%.0fs contact %s motion %s"
                  % (row["start_s"], row["end_s"],
                     row["contact_sheet"],
                     row["motion_checked"]),
                  fill=(20, 20, 28))
    for n_index, row in enumerate(req["numbers"]):
        act = next((a for a in req["acts"]
                    if a["id"] == row["act"]), None)
        if act is None:
            continue
        x = 30.0 + 1040.0 * act["start_s"] / span
        y = 440 + n_index * 16
        draw.ellipse([x, y, x + 10, y + 10],
                     fill=(240, 240, 245))
        draw.text((x + 14, y - 2),
                  "%s=%s" % (row["id"], row["shown"]),
                  fill=(180, 190, 210))
    mid = req["duration_s"] / 2.0
    state = _state_at(req["acts"], mid)
    notes = ["t %.2fs act %s kind %s status %s "
             "captions %.0f%%"
             % (mid, state["act"], state["kind"],
                state["status"],
                100 * st["caption_coverage"]),
             "exports %s actlock sha %s"
             % (",".join(req["exports"]),
                req["sha256"][:16])]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def actlock_svg_text(title, acts, numbers, duration_s,
                     **kwargs):
    """Acts as timeline blocks as SVG: frozen green,
    accepted amber, draft red."""
    req = actlock_compile(title, acts, numbers,
                          duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    colours = {"frozen": "#35a58c",
               "accepted": "#e9c46a",
               "draft": "#e76f51"}
    span = max(req["duration_s"], 1e-9)
    for index, row in enumerate(req["acts"]):
        x = 30.0 + 1040.0 * row["start_s"] / span
        w = 1040.0 * (row["end_s"]
                      - row["start_s"]) / span
        y = 40.0 + index * 52.0
        out.append(
            '<rect id="act-%s" x="%.0f" y="%.0f" '
            'width="%.0f" height="36" fill="%s"/>'
            % (row["id"], x, y, max(w - 3, 2),
               colours.get(row["status"], "#a0a0aa")))
        out.append(
            '<text x="%.0f" y="%.0f" fill="#14141c" '
            'font-size="12">%s %s %s</text>'
            % (x + 6, y + 22, row["id"], row["kind"],
               row["status"]))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">actlock %s: %d acts, '
        'frozen %d, numbers %d/%d, probes %d/%d</text>'
        % (req["title"], req["stats"]["acts"],
           req["stats"]["frozen"],
           req["stats"]["sourced"],
           req["stats"]["numbers"],
           req["stats"]["probes_passed"],
           req["stats"]["probes"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _actlock_kwargs(d):
    return {"story": d.get("story", ""),
            "probes": d.get("probes"),
            "captions": d.get("captions"),
            "target_s": d.get("target_s", 45.0),
            "exports": d.get("exports")}


def _actlock_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("actlock-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("actlock-licence", "error",
            "licence %r is not contract-only "
            "(LeonChen7/video4repo, MIT per README, "
            "repo-trailer act-lock contract; house "
            "pattern contract-only, host outside, no "
            "code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = actlock_compile(
            d.get("title"), d.get("acts"),
            d.get("numbers"), d.get("duration_s"),
            **_actlock_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("actlock-invalid-input", "error", str(exc),
            "declare a trailer the compiler can hold",
            "acts")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"acts": st["acts"],
                 "frozen": st["frozen"],
                 "numbers": st["numbers"],
                 "sourced": st["sourced"],
                 "probes_passed": st["probes_passed"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_acts"]:
            add("actlock-empty", "error",
                "acts must be declared",
                "declare the trailer acts", "acts")
        if st["bad_format"]:
            add("actlock-format", "error",
                "declared target %s is not sane"
                % (st["bad_format"],),
                "declare a positive target_s", "exports")
        if st["story_missing"]:
            add("actlock-story-missing", "error",
                "no story sentence declared",
                "write pain-move-twist-payoff in one "
                "sentence before drawing", "story")
        if st["missing_kinds"] \
                or not st["kind_order_ok"]:
            add("actlock-story-acts", "error",
                "story acts missing %s or out of order"
                % (st["missing_kinds"],),
                "declare pain, move, twist, payoff "
                "acts in that order", "story")
        if st["duplicate_acts"] \
                or st["duplicate_numbers"]:
            add("actlock-duplicate-id", "error",
                "duplicate act/number id %s %s"
                % (st["duplicate_acts"],
                   st["duplicate_numbers"]),
                "one id per act and number", "acts")
        if st["bad_acts"] or st["bad_numbers"]:
            add("actlock-bad-input", "error",
                "bad act/number %s %s"
                % (st["bad_acts"], st["bad_numbers"]),
                "known kind/status, start<end, valued "
                "numbers on every row", "acts")
        if st["outside"]:
            add("actlock-outside", "error",
                "act outside the %.3fs piece: %s"
                % (proof["duration_s"], st["outside"]),
                "keep acts inside the duration", "acts")
        if st["overlaps"]:
            add("actlock-overlap", "error",
                "acts overlap: %s" % (st["overlaps"],),
                "tile acts without overlap", "acts")
        if st["no_visual"]:
            add("actlock-no-visual", "error",
                "act(s) with no visual %s cannot read "
                "with captions muted"
                % (st["no_visual"],),
                "describe what is seen in every act",
                "acts")
        if st["unsourced"]:
            add("actlock-unsourced", "error",
                "number(s) with no repo source: %s"
                % (st["unsourced"],),
                "every number on screen comes from "
                "the repo; declare its source",
                "numbers")
        if st["mismatched"]:
            add("actlock-number-mismatch", "error",
                "shown number differs from sourced "
                "value: %s" % (st["mismatched"],),
                "show the sourced value verbatim",
                "numbers")
        if st["unknown_act"]:
            add("actlock-unknown-act", "error",
                "number bound to unknown act: %s"
                % (st["unknown_act"],),
                "bind numbers to declared acts",
                "numbers")
        if st["frozen_changed"]:
            add("actlock-frozen-changed", "error",
                "frozen act changed after freeze: %s"
                % (st["frozen_changed"],),
                "unfreeze deliberately or restore the "
                "frozen act", "freeze")
        if st["unchecked"]:
            add("actlock-unchecked", "error",
                "accepted/frozen act without contact-"
                "sheet and motion checks: %s"
                % (st["unchecked"],),
                "run frames + motion check before "
                "accepting", "freeze")
        if st["bad_exports"] or st["missing_exports"]:
            add("actlock-exports", "error",
                "export bundle bad %s missing %s"
                % (st["bad_exports"],
                   st["missing_exports"]),
                "bundle HTML plus MP4 or GIF",
                "exports")
        if st["drift_block"]:
            add("actlock-drift", "error",
                "duration %.1fs drifts %.0f%% from "
                "target %.1fs"
                % (proof["duration_s"],
                   100 * st["drift"],
                   proof["target_s"]),
                "cut to near the declared target",
                "exports")
        if st["probe_unknown"] or st["probe_outside"]:
            add("actlock-unknown-ref", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared acts inside the "
                "duration only", "exports")
        if st["probe_mismatches"]:
            add("actlock-probe-mismatch", "error",
                "probe(s) whose computed act differs "
                "from the declared expectation: %s"
                % (st["probe_mismatches"],),
                "fix the act windows or the probe; "
                "evaluation is deterministic",
                "exports")
        if st["timeline_outside"]:
            add("actlock-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the duration",
                "totals")
        if st["caption_coverage"] < 0.5:
            add("actlock-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "totals")
        if st["unlabelled"]:
            add("actlock-unlabelled", "warning",
                "unlabelled act(s) %s"
                % (st["unlabelled"],),
                "label every act", "acts")
        if st["duplicate_label_text"]:
            add("actlock-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per act", "acts")
        if st["unsorted"]:
            add("actlock-unsorted", "warning",
                "acts not declared in time order",
                "declare acts sorted by start_s",
                "acts")
        if st["gaps"]:
            add("actlock-gap", "warning",
                "act tiling gaps: %s" % (st["gaps"],),
                "tile the whole duration", "acts")
        if st["thin_visual"]:
            add("actlock-thin-visual", "warning",
                "act(s) with a thin visual %s"
                % (st["thin_visual"],),
                "describe the muted read properly",
                "acts")
        if st["draft"]:
            add("actlock-draft", "warning",
                "draft act(s) not yet accepted: %s"
                % (st["draft"],),
                "check and freeze accepted acts",
                "freeze")
        if st["story_long"]:
            add("actlock-story-long", "warning",
                "story sentence is %d words"
                % st["story_words"],
                "one sentence, pain to payoff",
                "story")
        if st["drift_warn"]:
            add("actlock-drift", "warning",
                "duration drifts %.0f%% from target"
                % (100 * st["drift"],),
                "cut closer to the target", "exports")
        if st["fast_captions"]:
            add("actlock-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "totals")
        if complete:
            if rendered != proof:
                add("actlock-rendered-mismatch", "error",
                    "rendered actlock compile differs "
                    "from actlock_compile output",
                    "ship actlock_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ACTLOCK_STATUSES:
        add("actlock-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("actlock-output-failed", "error",
            "actlock marked failed",
            "recompile the trailer; do not ship",
            "declared")
    return findings, complete, verified, facts


def _actlock_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'actlock', raw, accepted, errors_first=True)


def _actlock_evaluate(d):
    return _gate_evaluate(_actlock_raw_findings,
                          _actlock_apply_accepted, d)


def _actlock_normalise(d):
    return _gate_normalise(
        d, 'actlock',
        ('board', 'licence', 'title', 'acts',
         'numbers', 'duration_s'),
        _actlock_kwargs)


def actlock_plan(d):
    """Plan the actlock gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "acts", "numbers", "duration_s", "story",
    "probes", "captions", "target_s", "exports",
    "rendered": <actlock_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("actlock", _actlock_normalise,
                      _actlock_evaluate, d)


def actlock_check(plan):
    """Validate an :func:`actlock_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("actlock", "an",
                       _actlock_evaluate,
                       actlock_coverage, plan)


def actlock_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(actlock_check, actlock_text,
                        plan)


def actlock_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("actlock", actlock_check, plan)


def actlock_coverage():
    """The seven actlock guarantees, all enforced,
    plus honest pipeline coverage: White Rose
    compiles and evaluates the declared repo-trailer
    act-lock contract itself (story sentence,
    story-act order, muted-readable acts, sourced
    numbers shown verbatim, frozen-act hash lock,
    contact/motion checks, export bundle, target
    drift, probes, caption coverage); the video4repo
    host (MIT per README, contract only), its
    rendering and host file write stay outside."""
    return _gate_coverage(
        ACTLOCK_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('story', 'covered',
          'one sentence, four acts in order'),
         ('acts', 'covered',
          'tiling, muted visual, status'),
         ('numbers', 'covered',
          'sourced, shown verbatim, act-bound'),
         ('freeze', 'covered',
          'hash lock, contact + motion checks'),
         ('exports', 'covered',
          'HTML + MP4/GIF, drift, probes'),
         ('totals', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حكم film.actlock على حزمة معلنة.

    بحمولة فيها title وacts وnumbers وduration_s
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "actlock needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("acts") is None \
                or bundle.get("numbers") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "actlock needs rendered, or "
                "title+acts+numbers+duration_s")
        bundle["rendered"] = actlock_compile(
            bundle["title"], bundle["acts"],
            bundle["numbers"], bundle["duration_s"],
            **_actlock_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = actlock_report(actlock_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة قفل فصول مقطع المستودع: عقد جملة "
        "قصة واحدة قبل الرسم وفصول pain وmove "
        "وtwist وpayoff مرتبة تُبلّط المدة وتُقرأ "
        "والتعليقات صامتة وأرقام شاشة مصدرية من "
        "المستودع تُعرض حرفيًا ومربوطة بفصولها "
        "وتجميد المقبول بهاش بعد فحص ورقة اتصال "
        "وحركة وحزمة HTML مع MP4 أو GIF وانحراف "
        "مدة عن هدف معلن ومجسّات فصل عند زمن "
        "تُتحقق ضد المحسوب، وورقة كتل PNG ومخطط "
        "SVG وتقرير مجمع بالنوع وبيان وتصدير "
        "JSON وCSV قبل الشحن (actlock repo trailer "
        "story sentence pain move twist payoff acts "
        "muted sourced numbers verbatim frozen hash "
        "contact motion exports drift probe ship "
        "auditable)",
        "board{name}, licence, title, acts, "
        "numbers, duration_s, story?, probes?, "
        "captions?, target_s?, exports?, "
        "rendered? | title+acts+numbers+duration_s, "
        "accepted?"),
}
