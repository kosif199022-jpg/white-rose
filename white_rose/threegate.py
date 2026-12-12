"""بوابة بوابات المخرج الثلاث (film.threegate).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``threegate`` في القلم الحي: فيلم مصنوع
بالكود يُدار عبر ثلاث بوابات بشرية — (1) بطاقات
مفهوم 2-3، كل بطاقة إطار وخطّاف وفكرة وشكل،
واختيار واحدة يحسم الفكرة والشكل والخطّاف قبل
أي كود؛ (2) بوابة ستوري بورد تلزم إذا تجاوز
الفيلم ~90 ثانية أو كان تصيير 3D ثقيلًا أو خدمة
مدفوعة، بإطار مفتاحي لكل لقطة ومأخذ يجب أن
يستوعبه المشاهد بترتيبه ومدته، والصوت يُصنع
أولًا وكل كلمة ونبضة موقّتة والصورة تعلَّق على
تلك الأزمنة (تعليق فوق 0.25 ثانية يحظر وفوق
0.05 يحذّر)؛ (3) بوابة مسودة أولى: مسودة وورقة
اتصال وفحص ذاتي من 20 نقطة بإصلاح مسمّى لكل
فشل ومراجعة سياق جديد من 8 محاور وما يعجب
الصانع أقل، فإن لم يُسمَّ العيب تُصنع 2-3 نسخ من
مقطع واحد للاختيار بينها. مجسّات {t_s,
expect_shot} تُتحقق وحالة أي زمن (لقطة ومأخذ
وإشارات وكلمة تعليق وحالات البوابات ومتوسط
المراجعة) حتمية ومُجزّأة. نموذج
ZLHad/OpenVideoHarness مدروس منها (MIT verified
at study، 56 نجمة كما دوّن القلم؛ عقد فقط،
المضيف خارجًا) — لا مضيف ولا كود ولا نص مضمّن،
ولا يُدّعى أن استوديو المضيف أو تصييره أو كتابة
ملفاته شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث threegate وOpenVideoHarness في
white_rose لم يجد شيئًا): ``film.beatweave`` نسج
فحوص استمرارية لكل نبضة قصصية بالأقسام،
و``film.actlock`` قفل فصول تريلر، و``film.aidemo``
خطوات ستوري بورد لعرض، و``film.openscreen``
تحرير مشروع بشاشات؛ لا شيء قبلها جمّع بوابات
قرار المخرج الثلاث كاملة: بطاقات مفهوم باختيار
واحد وبوابة ستوري بورد شرطية وصوت أولًا معلّقة
عليه اللقطات وفحص 20 نقطة ومراجعة 8 محاور
وبوابة مسودة في عقد واحد.

- :func:`threegate_compile` تجميع العقد.
- :func:`threegate_at` حالة الفيلم عند زمن.
- :func:`threegate_export_json_text` تصدير JSON.
- :func:`threegate_export_csv_text` تصدير CSV.
- :func:`threegate_png_bytes` ورقة بوابات PNG.
- :func:`threegate_svg_text` أشرطة وخطوط SVG.
- :func:`threegate_chapters_text` فصول اللقطات.
- :func:`threegate_manifest_text` بيان البوابات.
- البوابة ``threegate_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, cards, shots, duration_s, fps, cues,
  sound_first, heavy_3d, paid_service,
  gate2_approved, checks, review, draft, probes,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف ZLHad/OpenVideoHarness (MIT
verified at study، عقد فقط) واستوديوه وتصييره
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

CAPABILITY = "film.threegate"

THREEGATE_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(ZLHad/OpenVideoHarness, MIT verified at study, "
     "56 stars; a code-made film directed through "
     "three human gates -- concept cards, a "
     "storyboard gate past ~90 s / heavy 3D / paid "
     "service, and a first-draft gate; house pattern "
     "contract-only, host outside, no code or text "
     "copied, and a claimed non-contract licence "
     "blocks)"),
    ("cards", "gate 1 holds 2-3 concept cards, each "
     "with a frame, a hook, an idea and a look, and "
     "exactly one picked card settles idea, look and "
     "hook before any code; zero or two picks block"),
    ("storyboard", "shots tile the piece, each with "
     "a keyframe and the takeaway the viewer must "
     "take in, in order and for how long; gate 2 "
     "approval is required past 90 s, for a heavy "
     "3D render or a paid service, and blocks when "
     "missing"),
    ("sound", "sound is declared first and every "
     "shot start hangs on a timed voice/music/beat/"
     "word cue: a hang past 0.25 s blocks, past "
     "0.05 s warns; probes {t_s, expect_shot} are "
     "verified, threegate_at is deterministic and "
     "hashed, out-of-range refused"),
    ("checks", "the 20-point self-check names a fix "
     "for every failure: failed or pending checks "
     "block, a failure without a named fix blocks, "
     "fewer than 20 checks warns; the fresh-context "
     "review scores 8 axes, a score under 5 blocks "
     "and a mean under 6.5 warns"),
    ("draft", "gate 3 holds a contact sheet and "
     "either names what is liked least or offers "
     "2-3 versions of one passage to pick from; "
     "neither blocks"),
    ("totals", "totals are measured: cards, shots, "
     "cue hangs, check pass share, review mean, "
     "caption coverage under half blocks and over "
     "4 words/s warns; report, sheet, SVG, chapters, "
     "manifest and export JSON/CSV are compiled "
     "deterministically and hashed"),
)
THREEGATE_STATUSES = ("completed", "failed")
THREEGATE_MAX_ITEMS = 65536
THREEGATE_CUE_KINDS = ("voice", "music", "beat", "word")
THREEGATE_CHECK_STATUSES = ("pass", "fail", "pending")
THREEGATE_REVIEW_AXES = 8
THREEGATE_CHECK_POINTS = 20


def _threegate_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("threegate %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("threegate %s must be a number"
                         % what)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("threegate %s must be finite"
                         % what)
    return out


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _threegate_state(req, t_s):
    """Computed film state at t_s: active shot and its
    takeaway, active sound cues, caption word, the three
    gate states and the review mean; hashed, deterministic."""
    shot = None
    for row in sorted(req["shots"],
                      key=lambda r: (r["start_s"], r["id"])):
        if row["start_s"] <= t_s < row["end_s"] or (
                t_s == row["end_s"] == req["duration_s"]):
            shot = row
    cues = [r["id"] for r in sorted(
        req["cues"], key=lambda r: (r["start_s"], r["id"]))
        if r["start_s"] <= t_s < r["end_s"]]
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            words = row["words"]
            span = max(row["end_s"] - row["start_s"], 1e-9)
            idx = min(int((t_s - row["start_s"]) / span
                          * len(words)), len(words) - 1) \
                if words else -1
            caption = {"word_index": idx,
                       "word": words[idx] if idx >= 0 else ""}
    state = {"t_s": round(t_s, 6),
             "shot_id": shot["id"] if shot else None,
             "takeaway": shot["takeaway"] if shot else None,
             "progress": round(min(max(
                 (t_s - shot["start_s"]) / max(
                     shot["end_s"] - shot["start_s"], 1e-9),
                 0.0), 1.0), 6) if shot else None,
             "cues": cues,
             "caption": caption,
             "picked_card": req["picked_card"],
             "gate2_required": req["gate2_required"],
             "gate2_approved": req["gate2_approved"],
             "review_mean": round(sum(r["score"] for r in req["review"]) / len(req["review"]), 6) if req["review"] else 0.0,
             "checks_passed": sum(1 for r in req["checks"] if r["status"] == "pass")}
    state["sha256"] = _digest(state)
    return state


def threegate_compile(title, cards, shots, duration_s,
                      fps=30, cues=None, sound_first=True,
                      heavy_3d=False, paid_service=False,
                      gate2_approved=False, checks=None,
                      review=None, draft=None, probes=None,
                      captions=None):
    """تجميع عقد بوابات المخرج الثلاث: بطاقات مفهوم
    باختيار واحد يحسم الفكرة والشكل والخطّاف قبل
    أي كود، وستوري بورد بإطار مفتاحي ومأخذ لكل
    لقطة تعلَّق بداياتها على إشارات صوت أولًا،
    وفحص ذاتي من 20 نقطة بإصلاح مسمّى لكل فشل،
    ومراجعة سياق جديد من 8 محاور، وبوابة مسودة
    أولى بورقة اتصال وأقل ما يعجب أو نسخ للاختيار.
    يختلف عن beatweave (استمرارية لكل نبضة) وactlock
    (قفل فصول تريلر): هنا بوابات قرار المخرج نفسها.
    """
    if not str(title or "").strip():
        raise ValueError("threegate title required")
    duration = _threegate_num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("threegate duration_s must be > 0")
    fps = _threegate_num(fps, "fps")
    for name, value in (("cards", cards), ("shots", shots),
                        ("cues", cues), ("checks", checks),
                        ("review", review),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > THREEGATE_MAX_ITEMS):
            raise ValueError("threegate %s must be a list"
                             % name)
    bad_format = ["fps"] if fps not in (24, 25, 30, 60) \
        else []
    card_rows, bad_cards = [], []
    for item in cards or []:
        if not isinstance(item, dict):
            raise ValueError("threegate card must be a dict")
        cid = str(item.get("id") or "")
        row = {"id": cid,
               "label": str(item.get("label") or ""),
               "hook": str(item.get("hook") or ""),
               "idea": str(item.get("idea") or ""),
               "look": str(item.get("look") or ""),
               "frame": bool(item.get("frame")),
               "picked": bool(item.get("picked"))}
        if not cid or not row["hook"] or not row["idea"] \
                or not row["look"] or not row["frame"]:
            bad_cards.append(cid or "?")
        card_rows.append(row)
    picked = [r["id"] for r in card_rows if r["picked"]]
    shot_rows, bad_shots, outside = [], [], []
    no_keyframe, no_takeaway = [], []
    for item in shots or []:
        if not isinstance(item, dict):
            raise ValueError("threegate shot must be a dict")
        sid = str(item.get("id") or "")
        start = round(_threegate_num(item.get("start_s"),
                                     "start_s"), 6)
        end = round(_threegate_num(item.get("end_s"),
                                   "end_s"), 6)
        takeaway = str(item.get("takeaway") or "")
        if not sid or end <= start:
            bad_shots.append(sid or "?")
        if not item.get("keyframe"):
            no_keyframe.append(sid or "?")
        if not takeaway.strip():
            no_takeaway.append(sid or "?")
        if start < 0 or end > duration:
            outside.append(sid or "?")
        shot_rows.append({
            "id": sid,
            "label": str(item.get("label") or ""),
            "start_s": start, "end_s": end,
            "keyframe": bool(item.get("keyframe")),
            "takeaway": takeaway,
            "hang_s": None})
    cue_rows, bad_cues, cue_outside = [], [], []
    for item in cues or []:
        if not isinstance(item, dict):
            raise ValueError("threegate cue must be a dict")
        cid = str(item.get("id") or "")
        kind = str(item.get("kind") or "").strip().lower()
        start = round(_threegate_num(item.get("start_s"),
                                     "cue start_s"), 6)
        end = round(_threegate_num(item.get("end_s"),
                                   "cue end_s"), 6)
        if not cid or kind not in THREEGATE_CUE_KINDS \
                or end <= start:
            bad_cues.append(cid or "?")
        if start < 0 or end > duration:
            cue_outside.append(cid or "?")
        cue_rows.append({
            "id": cid,
            "label": str(item.get("label") or ""),
            "kind": kind, "start_s": start, "end_s": end})
    hang_block, hang_warn = [], []
    cue_starts = sorted(r["start_s"] for r in cue_rows)
    for row in shot_rows:
        if cue_starts:
            row["hang_s"] = round(min(
                abs(row["start_s"] - c)
                for c in cue_starts), 6)
            if row["hang_s"] > 0.25:
                hang_block.append(row["id"] or "?")
            elif row["hang_s"] > 0.05:
                hang_warn.append(row["id"] or "?")
    ordered = sorted(shot_rows,
                     key=lambda r: (r["start_s"], r["id"]))
    overlaps, gaps = [], []
    for a, b in zip(ordered, ordered[1:]):
        if b["start_s"] < a["end_s"]:
            overlaps.append("%s/%s" % (a["id"], b["id"]))
        elif b["start_s"] > a["end_s"]:
            gaps.append("%s/%s" % (a["id"], b["id"]))
    check_rows, bad_checks = [], []
    check_fail, check_pending, fix_missing = [], [], []
    for item in checks or []:
        if not isinstance(item, dict):
            raise ValueError("threegate check must be a dict")
        cid = str(item.get("id") or "")
        status = str(item.get("status") or "") \
            .strip().lower()
        fix = str(item.get("fix") or "")
        if not cid or status not in THREEGATE_CHECK_STATUSES:
            bad_checks.append(cid or "?")
        if status == "fail":
            check_fail.append(cid or "?")
            if not fix.strip():
                fix_missing.append(cid or "?")
        elif status == "pending":
            check_pending.append(cid or "?")
        check_rows.append({
            "id": cid,
            "label": str(item.get("label") or ""),
            "scene": str(item.get("scene") or ""),
            "status": status, "fix": fix})
    review_rows, bad_review, review_low = [], [], []
    for item in review or []:
        if not isinstance(item, dict):
            raise ValueError("threegate review must be a dict")
        axis = str(item.get("axis") or "")
        score = round(_threegate_num(item.get("score"),
                                     "review score"), 6)
        if not axis or score < 0 or score > 10:
            bad_review.append(axis or "?")
        elif score < 5:
            review_low.append(axis)
        review_rows.append({"axis": axis, "score": score})
    review_mean = round(
        sum(r["score"] for r in review_rows)
        / len(review_rows), 6) if review_rows else 0.0
    draft = draft or {}
    if not isinstance(draft, dict):
        raise ValueError("threegate draft must be a dict")
    versions = draft.get("versions") or []
    if not isinstance(versions, (list, tuple)):
        raise ValueError("threegate versions must be a list")
    draft_row = {
        "contact_sheet": bool(draft.get("contact_sheet")),
        "least_liked": str(draft.get("least_liked") or ""),
        "versions": [str(v) for v in versions]}
    gate2_required = bool(duration > 90 or heavy_3d
                          or paid_service)
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _threegate_num(scene.get("start_s"),
                               "caption start_s")
        end = _threegate_num(scene.get("end_s"),
                             "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        words = text.split()
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words": words})
        cspans.append((max(start, 0.0), min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(words) / (end - start) > 4:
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

    def _dups(values):
        seen = {}
        for value in values:
            if value:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    out = {
        "title": str(title),
        "duration_s": round(duration, 6), "fps": fps,
        "frames": int(round(duration * fps)),
        "cards": card_rows, "shots": shot_rows,
        "cues": cue_rows, "checks": check_rows,
        "review": review_rows, "draft": draft_row,
        "picked_card": picked[0] if len(picked) == 1
        else None,
        "sound_first": bool(sound_first),
        "heavy_3d": bool(heavy_3d),
        "paid_service": bool(paid_service),
        "gate2_required": gate2_required,
        "gate2_approved": bool(gate2_approved),
        "probes": [], "captions": caption_rows,
        "stats": {}}
    shot_set = {r["id"] for r in shot_rows if r["id"]}
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError("threegate probe must be a dict")
        t_s = round(_threegate_num(probe.get("t_s"),
                                   "probe t_s"), 6)
        expect = str(probe.get("expect_shot") or "")
        row = {"t_s": t_s, "expect_shot": expect,
               "passed": False, "shot_id": None}
        if expect not in shot_set:
            probe_unknown.append(expect or "?")
        elif t_s < 0 or t_s > duration:
            probe_outside.append("%s@%s" % (expect, t_s))
        else:
            state = _threegate_state(out, t_s)
            row["shot_id"] = state["shot_id"]
            row["passed"] = state["shot_id"] == expect
            if not row["passed"]:
                probe_mismatches.append("%s@%s" % (expect, t_s))
        probe_rows.append(row)
    out["probes"] = probe_rows
    covered = _union([(r["start_s"], r["end_s"])
                      for r in shot_rows])
    checks_passed = sum(1 for r in check_rows
                        if r["status"] == "pass")
    out["stats"] = {
        "cards": len(card_rows), "picked": len(picked),
        "shots": len(shot_rows), "cues": len(cue_rows),
        "coverage": round(covered / duration, 6),
        "max_hang_s": max(
            [r["hang_s"] for r in shot_rows
             if r["hang_s"] is not None] or [0.0]),
        "checks": len(check_rows),
        "checks_passed": checks_passed,
        "check_pass_share": round(
            checks_passed / len(check_rows), 6)
        if check_rows else 0.0,
        "review_axes": len(review_rows),
        "review_mean": review_mean,
        "versions": len(draft_row["versions"]),
        "bad_format": bad_format,
        "bad_cards": sorted(set(bad_cards)),
        "card_count_bad": not 2 <= len(card_rows) <= 3,
        "pick_bad": len(picked) != 1,
        "bad_shots": sorted(set(bad_shots)),
        "bad_cues": sorted(set(bad_cues)),
        "bad_checks": sorted(set(bad_checks)),
        "bad_review": sorted(set(bad_review)),
        "outside": sorted(set(outside + cue_outside)),
        "no_keyframe": sorted(set(no_keyframe)),
        "no_takeaway": sorted(set(no_takeaway)),
        "overlaps": overlaps, "gaps": gaps,
        "sound_not_first": not sound_first or not cue_rows,
        "hang_block": sorted(set(hang_block)),
        "hang_warn": sorted(set(hang_warn)),
        "gate2_missing": gate2_required
        and not gate2_approved,
        "check_fail": sorted(set(check_fail)),
        "check_pending": sorted(set(check_pending)),
        "fix_missing": sorted(set(fix_missing)),
        "checks_short": len(check_rows)
        < THREEGATE_CHECK_POINTS,
        "review_axes_bad": len(review_rows)
        != THREEGATE_REVIEW_AXES,
        "review_low": sorted(set(review_low)),
        "review_mean_warn": bool(review_rows)
        and review_mean < 6.5,
        "draft_no_sheet": not draft_row["contact_sheet"],
        "draft_undecided": not draft_row["least_liked"]
        .strip() and not 2 <= len(draft_row["versions"]) <= 3,
        "duplicate_cards": _dups([r["id"] for r in card_rows]),
        "duplicate_shots": _dups([r["id"] for r in shot_rows]),
        "unlabelled": [r["id"] for r in
                       card_rows + shot_rows + cue_rows
                       + check_rows if not r["label"]],
        "probe_mismatches": probe_mismatches,
        "probe_unknown": sorted(set(probe_unknown)),
        "probe_outside": probe_outside,
        "timeline_outside": sorted(set(timeline_outside)),
        "caption_coverage": round(_union(cspans) / duration, 6),
        "fast_captions": fast_captions,
        "no_shots": not shot_rows,
        "ship_ready": bool(
            shot_rows and not bad_format and not bad_cards
            and 2 <= len(card_rows) <= 3 and len(picked) == 1
            and not bad_shots and not bad_cues
            and not bad_checks and not bad_review
            and not outside and not cue_outside
            and not no_keyframe and not no_takeaway
            and not overlaps and sound_first and cue_rows
            and not hang_block
            and not (gate2_required and not gate2_approved)
            and not check_fail and not check_pending
            and not fix_missing
            and len(review_rows) == THREEGATE_REVIEW_AXES
            and not review_low
            and draft_row["contact_sheet"]
            and (draft_row["least_liked"].strip()
                 or 2 <= len(draft_row["versions"]) <= 3)
            and not probe_mismatches and not probe_unknown
            and not probe_outside and not timeline_outside)}
    out["sha256"] = _digest(out)
    return out



def threegate_at(title, cards, shots, duration_s, t_s,
                 **kwargs):
    """Deterministic film state at t_s (shot, takeaway,
    cues, caption word, gate states, review mean), hashed;
    out-of-range refused."""
    req = threegate_compile(title, cards, shots,
                            duration_s, **kwargs)
    t_s = _threegate_num(t_s, "t_s")
    if t_s < 0 or t_s > req["duration_s"]:
        raise ValueError("threegate t_s outside duration")
    return _threegate_state(req, t_s)


def threegate_export_json_text(title, cards, shots,
                               duration_s, **kwargs):
    """The compiled three-gate contract as deterministic
    JSON."""
    import json as _json
    req = threegate_compile(title, cards, shots,
                            duration_s, **kwargs)
    return _json.dumps(req, sort_keys=True, indent=2) + "\n"


def threegate_export_csv_text(title, cards, shots,
                              duration_s, **kwargs):
    """One CSV row per shot with its cue hang."""
    req = threegate_compile(title, cards, shots,
                            duration_s, **kwargs)
    lines = ["id,start_s,end_s,keyframe,hang_s,takeaway"]
    for r in req["shots"]:
        lines.append("%s,%.3f,%.3f,%s,%s,%s" % (
            r["id"], r["start_s"], r["end_s"], r["keyframe"],
            r["hang_s"], r["takeaway"].replace(",", ";")))
    return "\n".join(lines) + "\n"


def threegate_chapters_text(title, cards, shots,
                            duration_s, **kwargs):
    """Chapter lines at each shot start, in time order."""
    req = threegate_compile(title, cards, shots,
                            duration_s, **kwargs)
    lines = []
    for r in sorted(req["shots"],
                    key=lambda c: (c["start_s"], c["id"])):
        lines.append("%02d:%02d %s %s -- %s" % (
            int(r["start_s"]) // 60, int(r["start_s"]) % 60,
            r["id"], r["label"] or r["id"], r["takeaway"]))
    return "\n".join(lines) + "\n"


def threegate_manifest_text(title, cards, shots,
                            duration_s, **kwargs):
    """Manifest: gates, counts, review mean, hash."""
    req = threegate_compile(title, cards, shots,
                            duration_s, **kwargs)
    st = req["stats"]
    return ("threegate %s\n"
            "duration %.3fs fps %s frames %d\n"
            "gate1 cards %d picked %s gate2 required %s "
            "approved %s gate3 sheet %s versions %d\n"
            "shots %d cues %d max hang %.3fs checks %d/%d "
            "review %.2f captions %.0f%%\n"
            "ship_ready %s sha256 %s\n"
            % (req["title"], req["duration_s"], req["fps"],
               req["frames"], st["cards"],
               req["picked_card"], req["gate2_required"],
               req["gate2_approved"],
               req["draft"]["contact_sheet"], st["versions"],
               st["shots"], st["cues"], st["max_hang_s"],
               st["checks_passed"], st["checks"],
               st["review_mean"],
               100 * st["caption_coverage"],
               st["ship_ready"], req["sha256"]))


def threegate_png_bytes(title, cards, shots, duration_s,
                        **kwargs):
    """Director sheet: concept cards, shot bars hanging on
    cue ticks, check/review rows and the mid-time state."""
    import io as _io
    from PIL import Image, ImageDraw
    req = threegate_compile(title, cards, shots,
                            duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "threegate %s: %d cards picked %s %d shots "
              "frames %d ship %s"
              % (req["title"], st["cards"],
                 req["picked_card"], st["shots"],
                 req["frames"], st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "gate2 required %s approved %s checks %d/%d "
              "review %.2f captions %.0f%%"
              % (req["gate2_required"],
                 req["gate2_approved"],
                 st["checks_passed"], st["checks"],
                 st["review_mean"],
                 100 * st["caption_coverage"]),
              fill=(200, 210, 230))
    for i, r in enumerate(req["cards"]):
        x = 30 + i * 350
        draw.rectangle([x, 76, x + 320, 150],
                       fill=(53, 165, 140) if r["picked"]
                       else (70, 76, 96))
        draw.text((x + 10, 86), "%s %s" % (
            r["id"], "PICKED" if r["picked"] else ""),
            fill=(20, 20, 28))
        draw.text((x + 10, 108), r["hook"][:42],
                  fill=(20, 20, 28))
        draw.text((x + 10, 128), r["look"][:42],
                  fill=(20, 20, 28))
    dur = max(req["duration_s"], 1e-9)
    draw.text((30, 176), "shots", fill=(200, 210, 230))
    colours = [(120, 170, 240), (233, 196, 106),
               (53, 165, 140), (190, 140, 230),
               (240, 150, 90), (170, 170, 180)]
    for i, r in enumerate(req["shots"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        draw.rectangle([x1, 170, max(x2, x1 + 3), 206],
                       fill=colours[i % len(colours)])
        draw.text((x1 + 4, 182), r["id"][:16],
                  fill=(20, 20, 28))
    draw.text((30, 226), "cues", fill=(200, 210, 230))
    for r in req["cues"]:
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        draw.rectangle([x1, 220, max(x2, x1 + 3), 242],
                       fill=(240, 150, 90))
        draw.line([x1, 160, x1, 242], fill=(120, 90, 60),
                  width=1)
    y = 262
    draw.text((30, y), "checks", fill=(200, 210, 230))
    for i, r in enumerate(req["checks"]):
        x = 170 + (i % 20) * 44
        yy = y + (i // 20) * 30
        draw.rectangle([x, yy, x + 36, yy + 22],
                       fill=(53, 165, 140)
                       if r["status"] == "pass"
                       else (220, 80, 80)
                       if r["status"] == "fail"
                       else (233, 196, 106))
        draw.text((x + 3, yy + 5), str(i + 1),
                  fill=(20, 20, 28))
    y += 30 * max(1, (len(req["checks"]) + 19) // 20) + 14
    draw.text((30, y), "review", fill=(200, 210, 230))
    for i, r in enumerate(req["review"]):
        x = 170 + i * 112
        h = int(70 * r["score"] / 10.0)
        draw.rectangle([x, y + 76 - h, x + 80, y + 76],
                       fill=(120, 170, 240))
        draw.text((x + 4, y + 80), "%s %.0f" % (
            r["axis"][:8], r["score"]),
            fill=(200, 210, 230))
    mid = req["duration_s"] / 2.0
    state = _threegate_state(req, mid)
    draw.text((30, 492),
              "t %.2fs shot %s cues %s review %.2f"
              % (mid, state["shot_id"],
                 ",".join(state["cues"]) or "-",
                 state["review_mean"]),
              fill=(180, 240, 200))
    draw.text((30, 516), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def threegate_svg_text(title, cards, shots, duration_s,
                       **kwargs):
    """Cards, shot bars and cue ticks as SVG."""
    req = threegate_compile(title, cards, shots,
                            duration_s, **kwargs)
    colours = ["#78aaf0", "#e9c46a", "#35a58c", "#be8ce6",
               "#f0965a", "#aaaab4"]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    for i, r in enumerate(req["cards"]):
        x = 30 + i * 350
        out.append(
            '<rect id="card-%s" x="%d" y="30" width="320" '
            'height="70" fill="%s"/>'
            % (r["id"], x,
               "#35a58c" if r["picked"] else "#464c60"))
        out.append('<text x="%d" y="70" fill="#14141c" '
                   'font-size="13">%s %s</text>'
                   % (x + 10, r["id"],
                      "PICKED" if r["picked"] else ""))
    dur = max(req["duration_s"], 1e-9)
    for i, r in enumerate(req["shots"]):
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        out.append(
            '<rect id="shot-%s" x="%.0f" y="150" '
            'width="%.0f" height="36" fill="%s"/>'
            % (r["id"], x1, max(x2 - x1, 3),
               colours[i % len(colours)]))
        out.append('<text x="%.0f" y="172" fill="#14141c" '
                   'font-size="12">%s</text>'
                   % (x1 + 4, r["id"]))
    for r in req["cues"]:
        x1 = 170 + 890 * r["start_s"] / dur
        out.append('<line x1="%.0f" y1="140" x2="%.0f" '
                   'y2="230" stroke="#f0965a"/>' % (x1, x1))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">threegate %s: %d cards, '
        '%d shots, checks %d/%d, review %.2f</text>'
        % (req["title"], req["stats"]["cards"],
           req["stats"]["shots"],
           req["stats"]["checks_passed"],
           req["stats"]["checks"],
           req["stats"]["review_mean"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _threegate_kwargs(d):
    return {"fps": d.get("fps", 30),
            "cues": d.get("cues"),
            "sound_first": d.get("sound_first", True),
            "heavy_3d": d.get("heavy_3d", False),
            "paid_service": d.get("paid_service", False),
            "gate2_approved": d.get("gate2_approved", False),
            "checks": d.get("checks"),
            "review": d.get("review"),
            "draft": d.get("draft"),
            "probes": d.get("probes"),
            "captions": d.get("captions")}


def _threegate_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("threegate-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("threegate-licence", "error",
            "licence %r is not contract-only "
            "(ZLHad/OpenVideoHarness, MIT verified at study, "
            "three-gate director contract; house pattern "
            "contract-only, host outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = threegate_compile(
            d.get("title"), d.get("cards"),
            d.get("shots"), d.get("duration_s"),
            **_threegate_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("threegate-invalid-input", "error", str(exc),
            "declare a film the compiler can hold",
            "storyboard")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"cards": st["cards"],
                 "shots": st["shots"],
                 "frames": proof["frames"],
                 "checks_passed": st["checks_passed"],
                 "review_mean": st["review_mean"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_shots"]:
            add("threegate-empty", "error",
                "shots must be declared",
                "declare the storyboard shots", "storyboard")
        if st["bad_format"]:
            add("threegate-format", "error",
                "declared format %s is not sane"
                % (st["bad_format"],),
                "fps 24|25|30|60", "storyboard")
        if st["duplicate_cards"] or st["duplicate_shots"]:
            add("threegate-duplicate-id", "error",
                "duplicate card/shot %s %s"
                % (st["duplicate_cards"],
                   st["duplicate_shots"]),
                "one id per row", "cards")
        if st["bad_cards"] or st["card_count_bad"]:
            add("threegate-cards", "error",
                "gate 1 needs 2-3 complete cards "
                "(hook, idea, look, frame): %s"
                % (st["bad_cards"],),
                "declare 2-3 complete concept cards",
                "cards")
        if st["pick_bad"]:
            add("threegate-pick", "error",
                "exactly one concept card must be picked, "
                "got %d" % st["picked"],
                "pick one card before code", "cards")
        if st["bad_shots"] or st["bad_cues"] \
                or st["bad_checks"] or st["bad_review"]:
            add("threegate-bad-input", "error",
                "bad shot/cue/check/review %s %s %s %s"
                % (st["bad_shots"], st["bad_cues"],
                   st["bad_checks"], st["bad_review"]),
                "known kinds/statuses, start<end, "
                "scores 0-10", "storyboard")
        if st["outside"]:
            add("threegate-outside", "error",
                "shot/cue outside the %.3fs film: %s"
                % (proof["duration_s"], st["outside"]),
                "keep rows inside the duration",
                "storyboard")
        if st["no_keyframe"] or st["no_takeaway"]:
            add("threegate-storyboard", "error",
                "shot(s) without keyframe %s or takeaway %s"
                % (st["no_keyframe"], st["no_takeaway"]),
                "one keyframe and one takeaway per shot",
                "storyboard")
        if st["overlaps"]:
            add("threegate-overlap", "error",
                "shots overlap: %s" % (st["overlaps"],),
                "one shot at a time", "storyboard")
        if st["gate2_missing"]:
            add("threegate-gate2", "error",
                "gate 2 approval required (past 90 s, "
                "heavy 3D or paid service) and missing",
                "approve the storyboard gate first",
                "storyboard")
        if st["sound_not_first"]:
            add("threegate-sound-first", "error",
                "sound is not declared first with timed cues",
                "make voice/music first, time every cue",
                "sound")
        if st["hang_block"]:
            add("threegate-hang", "error",
                "shot start(s) hang past 0.25 s from any "
                "sound cue: %s" % (st["hang_block"],),
                "hang picture on the sound times", "sound")
        if st["check_fail"] or st["check_pending"]:
            add("threegate-checks", "error",
                "self-check failed %s or pending %s"
                % (st["check_fail"], st["check_pending"]),
                "pass every self-check point", "checks")
        if st["fix_missing"]:
            add("threegate-fix-missing", "error",
                "failed check(s) without a named fix: %s"
                % (st["fix_missing"],),
                "name a way out of each failure", "checks")
        if st["review_axes_bad"] or st["review_low"]:
            add("threegate-review", "error",
                "fresh-context review needs 8 axes and no "
                "score under 5: axes %d low %s"
                % (st["review_axes"], st["review_low"]),
                "score 8 axes, fix the low ones", "checks")
        if st["draft_no_sheet"] or st["draft_undecided"]:
            add("threegate-draft", "error",
                "gate 3 needs a contact sheet and either "
                "a least-liked passage or 2-3 versions",
                "show the draft, name the fault or offer "
                "versions", "draft")
        if st["probe_unknown"] or st["probe_outside"]:
            add("threegate-unknown-probe", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared shots inside the duration",
                "sound")
        if st["probe_mismatches"]:
            add("threegate-probe-mismatch", "error",
                "probe shot not active at its time: %s"
                % (st["probe_mismatches"],),
                "fix shot windows or the probe; evaluation "
                "is deterministic", "sound")
        if st["timeline_outside"]:
            add("threegate-timeline-outside", "error",
                "caption outside the %.3fs film: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the duration",
                "totals")
        if st["caption_coverage"] < 0.5:
            add("threegate-caption-coverage", "error",
                "captions cover only %.0f%% of the film"
                % (100 * st["caption_coverage"],),
                "caption at least half the film",
                "totals")
        if st["hang_warn"]:
            add("threegate-hang-warn", "warning",
                "shot start(s) more than 0.05 s from a "
                "cue: %s" % (st["hang_warn"],),
                "snap shots to the sound", "sound")
        if st["gaps"]:
            add("threegate-gap", "warning",
                "gap(s) between shots %s" % (st["gaps"],),
                "tile the film without holes", "storyboard")
        if st["checks_short"]:
            add("threegate-checks-short", "warning",
                "self-check has %d points, under 20"
                % st["checks"],
                "run the full 20-point check", "checks")
        if st["review_mean_warn"]:
            add("threegate-review-warn", "warning",
                "review mean %.2f under 6.5"
                % st["review_mean"],
                "lift the weak axes", "checks")
        if st["unlabelled"]:
            add("threegate-unlabelled", "warning",
                "unlabelled row(s) %s" % (st["unlabelled"],),
                "label every card, shot, cue and check",
                "cards")
        if st["fast_captions"]:
            add("threegate-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "totals")
        if complete:
            if rendered != proof:
                add("threegate-rendered-mismatch", "error",
                    "rendered threegate compile differs "
                    "from threegate_compile output",
                    "ship threegate_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in THREEGATE_STATUSES:
        add("threegate-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("threegate-output-failed", "error",
            "threegate marked failed",
            "recompile the gates; do not ship",
            "declared")
    return findings, complete, verified, facts


def _threegate_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'threegate', raw, accepted, errors_first=True)


def _threegate_evaluate(d):
    return _gate_evaluate(_threegate_raw_findings,
                          _threegate_apply_accepted, d)


def _threegate_normalise(d):
    return _gate_normalise(
        d, 'threegate',
        ('board', 'licence', 'title', 'cards',
         'shots', 'duration_s'),
        _threegate_kwargs)


def threegate_plan(d):
    """Plan the threegate gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "cards", "shots", "duration_s", "fps", "cues",
    "sound_first", "heavy_3d", "paid_service",
    "gate2_approved", "checks", "review", "draft",
    "probes", "captions", "rendered":
    <threegate_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("threegate", _threegate_normalise,
                      _threegate_evaluate, d)


def threegate_check(plan):
    """Validate a :func:`threegate_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("threegate", "a",
                       _threegate_evaluate,
                       threegate_coverage, plan)


def threegate_report(plan):
    """Gate result + per-code counts for one film."""
    return _gate_report(threegate_check, threegate_text,
                        plan)


def threegate_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("threegate", threegate_check, plan)


def threegate_coverage():
    """The seven threegate guarantees, all enforced,
    plus honest pipeline coverage: White Rose compiles
    and evaluates the declared three-gate director
    contract itself (concept-card pick, keyframed
    storyboard, conditional gate 2, sound-first cue
    hangs, 20-point self-check, 8-axis review, draft
    gate); the ZLHad/OpenVideoHarness host (MIT
    verified at study, 56 stars, contract only), its
    studio, rendering and host file write stay
    outside."""
    return _gate_coverage(
        THREEGATE_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('cards', 'covered',
          '2-3 concept cards, one pick'),
         ('storyboard', 'covered',
          'keyframe, takeaway, gate 2 rule'),
         ('sound', 'covered',
          'sound-first cues, hangs, probes'),
         ('checks', 'covered',
          '20-point check, named fixes, 8 axes'),
         ('draft', 'covered',
          'contact sheet, least-liked or versions'),
         ('totals', 'covered',
          'report, captions, sheet, renders')])

def _handler(payload):
    """حكم film.threegate على حزمة معلنة.

    بحمولة فيها title وcards وshots وduration_s
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "threegate needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("cards") is None \
                or bundle.get("shots") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "threegate needs rendered, or "
                "title+cards+shots+duration_s")
        bundle["rendered"] = threegate_compile(
            bundle["title"], bundle["cards"],
            bundle["shots"], bundle["duration_s"],
            **_threegate_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = threegate_report(threegate_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة بوابات المخرج الثلاث: بطاقات مفهوم "
        "2-3 باختيار واحد يحسم الفكرة والشكل "
        "والخطّاف قبل الكود، وستوري بورد بإطار "
        "مفتاحي ومأخذ لكل لقطة وبوابة ثانية شرطية "
        "فوق 90 ثانية أو 3D ثقيل أو خدمة مدفوعة، "
        "وصوت أولًا تعلَّق عليه بدايات اللقطات "
        "بتعليق مقاس، وفحص ذاتي 20 نقطة بإصلاح "
        "مسمّى ومراجعة سياق جديد 8 محاور، وبوابة "
        "مسودة بورقة اتصال وأقل ما يعجب أو 2-3 "
        "نسخ، ومجسّات لقطة نشطة عند زمن تُتحقق "
        "ضد المحسوب، وورقة PNG وأشرطة SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(threegate three director gates concept "
        "cards storyboard sound first self-check "
        "review draft ship auditable)",
        "board{name}, licence, title, cards, "
        "shots, duration_s, fps?, cues?, "
        "sound_first?, heavy_3d?, paid_service?, "
        "gate2_approved?, checks?, review?, "
        "draft?, probes?, captions?, rendered? | "
        "title+cards+shots+duration_s, accepted?"),
}
