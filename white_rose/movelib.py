"""بوابة عقد مكتبة الحركة: دراسة المرجعيات
والريمكس الأصيل (film.movelib).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``movelib`` في القلم الحي: موجز معلن
(منتج وجمهور وخطاف وبطاقة ختام)، ومرجعيات
مدروسة فريدة مبصومة من رفعات رسمية فقط
(official_upload وstudy_only معًا، تُدرس ولا
تُشحن) بتفكيك إطار بإطار يغطي 90% على الأقل
من إطارات المرجع، وحركات فريدة مسماة وموسومة
بالوظيفة التي تؤديها (hook/reveal/transition/
emphasis/cta/loop) داخل مرجعها المعروف ومقاسة
(مدة مقاسة تطابق النهاية ناقص البداية وتخفيف
معلن وسرعة ذروة غير سالبة) مرتبة غير متداخلة
لكل مرجع، ومقاطع ريمكس تبلط القطعة من الطرف
للطرف محاذاة للإطارات وكل منها يسحب من حركات
معروفة بقائمة تحويل غير فارغة وتشابه 0..1
بحد أقصى 0.65 وcopied_assets باطلة (ريمكس
أصيل، النسخ يحجب) ومن مرجعين متميزين على
الأقل (حركة غير مستعملة أو مقطع بلا وسم
يحذّر)، ولوحة إطلاق 4-6 إطارات مرتبة داخل
القطعة وكل إطار على مقطعه عند t_s ووصف لقطة
وui_source حقيقية (واجهة المنتج الحقيقية)
وأول إطار داخل الثانية الأولى (خطاف) وآخر
إطار داخل الثانية الأخيرة (بطاقة ختام)،
وتصدير MP4 مبصوم بنسبة 9:16/16:9/1:1 بمقاس
يطابقها وإطارات تحقق تساوي المدة × المعدل
وبصمة مطابقة، وتعليقات محدودة القطع تغطي
نصف القطعة على الأقل، ومجسّات {t_s,
expect_segment, expect_move} تتحقق ضد الحالة
المحسوبة، وحالة أي زمن حتمية ومُجزّأة. نموذج
ronkenx9/motion-library-skill مدروس منها (MIT
موثقة ببحث ويب 2026-12-12، 73 نجمة، كما
دوّنها القلم؛ عقد فقط، المضيف خارجًا) — لا
وكيل ولا موقع مكتبة ولا كود ولا نص مضمّن،
ولا يُدّعى أن المضيف أو وكيله شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث movelib وmotion-library في
white_rose لم يجد شيئًا): ``film.motionpack``
حزمة حركة قابلة للتحرير، و``film.tackdiff``
مراجعة فروق تحرير وكيل، و``film.stagetime``
توقيت مسرح، وبوابة مطالبات الموجز؛ لا شيء
قبلها جمّع تفكيك مرجعيات رفعات رسمية بحركات
مقاسة وموسومة مع ريمكس محدود الأصالة ولوحة
إطلاق بواجهة حقيقية في بوابة واحدة.

- :func:`movelib_compile` تجميع العقد.
- :func:`movelib_at` حالة القطعة عند زمن.
- :func:`movelib_png_bytes` ورقة مقاطع PNG.
- :func:`movelib_svg_text` أشرطة مقاطع SVG.
- :func:`movelib_chapters_text` فصول المقاطع.
- :func:`movelib_manifest_text` بيان الدراسة.
- :func:`movelib_export_json_text` تصدير JSON.
- :func:`movelib_export_csv_text` تصدير CSV.
- البوابة ``movelib_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, brief, remix, references, moves,
  storyboard, exports, verification, captions,
  probes, duration_s, fps, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق
  + سبب.

حد صريح: مضيف ronkenx9/motion-library-skill
(MIT كما دوّنها القلم، عقد فقط) ووكيله وموقع
المكتبة يبقون خارجًا؛ البوابة تجمّع وتقيّم
وتحكم هنا محليًا.
"""

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report_fn as _gate_report_fn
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

CAPABILITY = "film.movelib"

MOVELIB_GUARANTEES = (
    ("declared", "title and contract-only licence are declared; a claimed non-contract licence blocks"),
    ("brief", "the brief declares product, audience, hook and end_card as non-empty strings, so the remix is made for a stated job"),
    ("references", "studied references are unique, titled and hashed with positive duration, official_upload and study_only both true (official brand uploads only, studied never shipped), rights declared, and the frame-by-frame breakdown covers at least 90% of the reference frames"),
    ("moves", "every move is unique, named, tagged by the job it does (hook/reveal/transition/emphasis/cta/loop), sits inside its known reference, and is measured: measured duration_s matches end-start, easing declared, peak_speed non-negative; moves per reference are sorted and non-overlapping"),
    ("remix", "remix segments tile the piece end to end frame-aligned at fps, each drawing on known moves with a non-empty transformation list, similarity in 0..1 and at most 0.65 with copied_assets false (original remix, copying blocks), drawing on at least two distinct references; an unused move or unlabelled segment warns"),
    ("storyboard", "the launch storyboard boards 4-6 frames sorted inside the piece, each frame's segment matching the remix segment at its t_s, shot described, ui_source real (the product's real UI), first frame within the first second (hook) and last frame within the final second (end card)"),
    ("ship", "hashed mp4 export at aspect 9:16/16:9/1:1 sized to the ratio, verification frames equal duration times fps with matching hash; bounded captions cover at least half the piece; probes {t_s, expect_segment, expect_move} verify state, movelib_at deterministic and hashed, out-of-range refused; report, sheet, SVG, manifest and export JSON/CSV compiled deterministically and hashed"),
)
MOVELIB_STATUSES = ("completed", "failed")
MOVELIB_MAX_ITEMS = 65536
MOVELIB_TAGS = ("hook", "reveal", "transition", "emphasis", "cta", "loop")
MOVELIB_ASPECTS = {"9:16": (9, 16), "16:9": (16, 9), "1:1": (1, 1)}
MOVELIB_MAX_SIMILARITY = 0.65
MOVELIB_MIN_STUDY_COVERAGE = 0.9


def _movelib_num(value, what):
    what = "movelib " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError(
            "%s must be a finite number" % what)
    return out


def _movelib_sha(value):
    import re as _re
    return bool(_re.fullmatch(r"[0-9a-f]{64}", str(value or "")))


def _movelib_state(req, t_s):
    import hashlib as _hashlib
    import json as _json
    segment = next((r for r in req["remix"]
                    if r["start_s"] <= t_s < r["end_s"]), None)
    caption = next((r["text"] for r in req["captions"]
                    if r["start_s"] <= t_s < r["end_s"]), None)
    move_ids = list(segment["move_ids"]) if segment else []
    state = {"t_s": round(t_s, 6), "frame": int(t_s * req["fps"]),
             "segment": segment["id"] if segment else None,
             "label": segment["label"] if segment else None,
             "moves": move_ids,
             "tags": sorted({req["moves_by_id"][m]["tag"]
                             for m in move_ids
                             if m in req["moves_by_id"]}),
             "references": sorted({req["moves_by_id"][m]["reference"]
                                   for m in move_ids
                                   if m in req["moves_by_id"]}),
             "caption": caption}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return state


def movelib_compile(title, brief, remix, references=None, moves=None,
                    storyboard=None, exports=None, verification=None,
                    captions=None, probes=None, duration_s=None, fps=24):
    """Compile a motion-library contract: a declared brief, official
    references broken down frame by frame, named measured moves tagged
    by job, an originality-bounded remix tiling the piece, a 4-6 frame
    real-UI launch storyboard, a hashed mp4 export, verification,
    captions and probes. Raises ValueError on malformed shapes;
    semantic violations land in ``stats``."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("movelib title required")
    fps = _movelib_num(fps, "fps")
    if fps <= 0:
        raise ValueError("movelib fps must be positive")
    for name, value in (("remix", remix), ("references", references),
                        ("moves", moves), ("storyboard", storyboard),
                        ("exports", exports), ("captions", captions),
                        ("probes", probes)):
        if value is not None and not isinstance(value, list):
            raise ValueError("movelib %s must be a list" % name)
        if isinstance(value, list) and len(value) > MOVELIB_MAX_ITEMS:
            raise ValueError("movelib %s too large" % name)
    bad_brief = []
    brief_row = None
    if not isinstance(brief, dict):
        bad_brief.append("brief")
    else:
        brief_row = {}
        for key in ("product", "audience", "hook", "end_card"):
            if not str(brief.get(key) or "").strip():
                bad_brief.append(key)
            brief_row[key] = str(brief.get(key) or "").strip()
    ref_rows, bad_references, duplicate_references = {}, [], []
    unofficial, thin_study = [], []
    for row in references or []:
        try:
            span = _movelib_num(row.get("duration_s"),
                                "reference duration_s") \
                if isinstance(row, dict) else None
            studied = _movelib_num(row.get("frames_studied"),
                                   "frames_studied") \
                if isinstance(row, dict) else None
            total = _movelib_num(row.get("frames_total"), "frames_total") \
                if isinstance(row, dict) else None
        except Exception:
            span = studied = total = None
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or not str(row.get("title") or "").strip() \
                or not _movelib_sha(row.get("sha256")) \
                or span is None or span <= 0 \
                or not str(row.get("rights") or "").strip() \
                or studied is None or total is None or total <= 0 \
                or studied < 0 or studied > total:
            bad_references.append(str(row.get("id"))
                                  if isinstance(row, dict)
                                  else repr(row)); continue
        if row["id"] in ref_rows:
            duplicate_references.append(row["id"]); continue
        if row.get("official_upload") is not True \
                or row.get("study_only") is not True:
            unofficial.append(row["id"])
        coverage = studied / total
        if coverage < MOVELIB_MIN_STUDY_COVERAGE:
            thin_study.append(row["id"])
        ref_rows[row["id"]] = {"id": row["id"],
                               "title": str(row["title"]).strip(),
                               "sha256": row["sha256"],
                               "duration_s": span,
                               "official_upload":
                                   row.get("official_upload") is True,
                               "study_only":
                                   row.get("study_only") is True,
                               "frames_studied": studied,
                               "frames_total": total,
                               "study_coverage": coverage,
                               "rights": str(row["rights"]).strip()}
    if not ref_rows:
        bad_references.append("references")
    move_rows, bad_moves, duplicate_moves, move_overlap = {}, [], [], []
    for row in moves or []:
        try:
            start = _movelib_num(row.get("start_s"), "move start_s")
            end = _movelib_num(row.get("end_s"), "move end_s")
            measured = row.get("measured") if isinstance(row, dict) else None
            m_dur = _movelib_num(measured.get("duration_s"),
                                 "measured duration_s") \
                if isinstance(measured, dict) else None
            peak = _movelib_num(measured.get("peak_speed"),
                                "measured peak_speed") \
                if isinstance(measured, dict) else None
        except Exception:
            bad_moves.append(str(row.get("id")) if isinstance(row, dict)
                             else repr(row)); continue
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or row.get("reference") not in ref_rows \
                or not str(row.get("name") or "").strip() \
                or row.get("tag") not in MOVELIB_TAGS \
                or end <= start or start < 0 \
                or end > ref_rows[row["reference"]]["duration_s"] \
                or not isinstance(measured, dict) \
                or m_dur is None or abs(m_dur - (end - start)) > 1e-6 \
                or not str(measured.get("easing") or "").strip() \
                or peak is None or peak < 0:
            bad_moves.append(str(row.get("id")) if isinstance(row, dict)
                             else repr(row)); continue
        if row["id"] in move_rows:
            duplicate_moves.append(row["id"]); continue
        move_rows[row["id"]] = {"id": row["id"],
                                "reference": row["reference"],
                                "name": str(row["name"]).strip(),
                                "tag": row["tag"],
                                "start_s": start, "end_s": end,
                                "measured": {
                                    "duration_s": m_dur,
                                    "easing":
                                        str(measured["easing"]).strip(),
                                    "peak_speed": peak}}
    if not move_rows:
        bad_moves.append("moves")
    for ref_id in ref_rows:
        owned = sorted((r for r in move_rows.values()
                        if r["reference"] == ref_id),
                       key=lambda r: r["start_s"])
        for a, b in zip(owned, owned[1:]):
            if b["start_s"] < a["end_s"] - 1e-9:
                move_overlap.append(a["id"] + "/" + b["id"])
    segment_rows, bad_segments, duplicate_segments = [], [], []
    copying, unlabelled, unaligned = [], [], []
    seen = set()
    for row in remix or []:
        try:
            start = _movelib_num(row.get("start_s"), "segment start_s")
            end = _movelib_num(row.get("end_s"), "segment end_s")
            similarity = _movelib_num(row.get("similarity"),
                                      "segment similarity")
        except Exception:
            bad_segments.append(str(row.get("id")) if isinstance(row, dict)
                                else repr(row)); continue
        move_ids = row.get("move_ids") if isinstance(row, dict) else None
        transform = row.get("transformation") \
            if isinstance(row, dict) else None
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or end <= start or start < 0 \
                or not isinstance(move_ids, list) or not move_ids \
                or any(m not in move_rows for m in move_ids) \
                or not isinstance(transform, list) or not transform \
                or not all(str(x or "").strip() for x in transform) \
                or not 0 <= similarity <= 1 \
                or not isinstance(row.get("copied_assets"), bool):
            bad_segments.append(str(row.get("id")) if isinstance(row, dict)
                                else repr(row)); continue
        if row["id"] in seen:
            duplicate_segments.append(row["id"]); continue
        seen.add(row["id"])
        if similarity > MOVELIB_MAX_SIMILARITY \
                or row["copied_assets"] is not False:
            copying.append(row["id"])
        if abs(start * fps - round(start * fps)) > 1e-6 \
                or abs(end * fps - round(end * fps)) > 1e-6:
            unaligned.append(row["id"])
        if not str(row.get("label") or "").strip():
            unlabelled.append(row["id"])
        segment_rows.append({"id": row["id"], "start_s": start,
                             "end_s": end,
                             "label": str(row.get("label") or ""),
                             "move_ids": list(move_ids),
                             "transformation":
                                 [str(x).strip() for x in transform],
                             "similarity": similarity,
                             "copied_assets": row["copied_assets"]})
    segment_rows.sort(key=lambda r: r["start_s"])
    duration = max([r["end_s"] for r in segment_rows], default=0.0)
    if duration <= 0:
        raise ValueError("movelib duration_s must be positive")
    bad_duration = []
    if duration_s is not None and abs(_movelib_num(duration_s, "duration_s")
                                      - duration) > 1e-6:
        bad_duration.append("duration_s")
    tiling = []
    cursor_s = 0.0
    for r in segment_rows:
        if abs(r["start_s"] - cursor_s) > 1e-6:
            tiling.append(r["id"])
        cursor_s = r["end_s"]
    if segment_rows and abs(cursor_s - duration) > 1e-6:
        tiling.append("end")
    used_moves = {m for r in segment_rows for m in r["move_ids"]}
    unused_moves = sorted(set(move_rows) - used_moves)
    references_used = sorted({move_rows[m]["reference"]
                              for m in used_moves if m in move_rows})
    single_reference = len(references_used) < 2
    board_rows, bad_storyboard = [], []
    frames_in = storyboard or []
    if not 4 <= len(frames_in) <= 6:
        bad_storyboard.append("frame-count")
    last_t = None
    for row in frames_in:
        try:
            t_s = _movelib_num(row.get("t_s"), "storyboard t_s")
        except Exception:
            bad_storyboard.append(repr(row)); continue
        at = next((r for r in segment_rows
                   if r["start_s"] <= t_s < r["end_s"]), None)
        if not isinstance(row, dict) \
                or not 0 <= t_s < duration \
                or at is None or row.get("segment") != at["id"] \
                or not str(row.get("shot") or "").strip() \
                or row.get("ui_source") != "real" \
                or (last_t is not None and t_s < last_t):
            bad_storyboard.append(str(row.get("segment"))
                                  if isinstance(row, dict)
                                  else repr(row)); continue
        last_t = t_s
        board_rows.append({"t_s": t_s, "segment": row["segment"],
                           "shot": str(row["shot"]).strip(),
                           "ui_source": row["ui_source"]})
    if board_rows:
        if board_rows[0]["t_s"] > 1.0:
            bad_storyboard.append("hook-late")
        if board_rows[-1]["t_s"] < duration - 1.0:
            bad_storyboard.append("end-card-early")
    frames = int(round(duration * fps))
    export_rows, bad_exports = [], []
    for row in exports or []:
        aspect = row.get("aspect") if isinstance(row, dict) else None
        width = row.get("width") if isinstance(row, dict) else None
        height = row.get("height") if isinstance(row, dict) else None
        ratio_ok = aspect in MOVELIB_ASPECTS \
            and isinstance(width, int) and not isinstance(width, bool) \
            and isinstance(height, int) and not isinstance(height, bool) \
            and width > 0 and height > 0 \
            and abs(width * MOVELIB_ASPECTS[aspect][1]
                    - height * MOVELIB_ASPECTS[aspect][0]) \
            <= max(MOVELIB_ASPECTS[aspect])
        if not isinstance(row, dict) or row.get("kind") != "mp4" \
                or not _movelib_sha(row.get("sha256")) or not ratio_ok:
            bad_exports.append(str(row.get("kind"))
                               if isinstance(row, dict)
                               else repr(row)); continue
        export_rows.append({"kind": "mp4", "sha256": row["sha256"],
                            "aspect": aspect, "width": width,
                            "height": height})
    mp4 = export_rows[0] if export_rows else None
    bad_verification = []
    if not isinstance(verification, dict) \
            or not verification.get("verified") \
            or verification.get("frames") != frames or mp4 is None \
            or verification.get("sha256") != mp4["sha256"]:
        bad_verification.append("verification")
    caption_rows, big_chunks, fast_captions, timeline_outside = [], [], [], []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            timeline_outside.append(repr(row)); continue
        try:
            start = _movelib_num(row.get("start_s"), "caption start_s")
            end = _movelib_num(row.get("end_s"), "caption end_s")
        except Exception:
            timeline_outside.append(str(row.get("text"))); continue
        text = str(row.get("text") or "")
        if end <= start or start < 0 or end > duration or not text.strip():
            timeline_outside.append(text[:24]); continue
        if len(text) > 42:
            big_chunks.append(text[:24])
        if len(text.split()) / max(end - start, 1e-9) > 4:
            fast_captions.append(text[:24])
        covered += end - start
        caption_rows.append({"start_s": start, "end_s": end, "text": text})
    coverage = min(covered / duration, 1.0) if duration else 0.0
    probe_rows, probe_unknown, probe_mismatches = [], [], []
    for row in probes or []:
        if not isinstance(row, dict):
            probe_unknown.append(repr(row)); continue
        try:
            t_s = _movelib_num(row.get("t_s"), "probe t_s")
        except Exception:
            probe_unknown.append(str(row.get("t_s"))); continue
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(str(t_s)); continue
        state = _movelib_state(
            {"remix": segment_rows, "captions": caption_rows,
             "moves_by_id": move_rows, "fps": fps}, t_s)
        passed = (row.get("expect_segment") is None
                  or row["expect_segment"] == state["segment"]) and \
                 (row.get("expect_move") is None
                  or row["expect_move"] in state["moves"])
        if not passed:
            probe_mismatches.append([t_s, row.get("expect_segment"),
                                     state["segment"],
                                     row.get("expect_move"),
                                     state["moves"]])
        probe_rows.append({"t_s": t_s,
                           "expect_segment": row.get("expect_segment"),
                           "expect_move": row.get("expect_move"),
                           "segment": state["segment"],
                           "moves": state["moves"], "passed": passed})
    stats = {"references": len(ref_rows), "moves": len(move_rows),
             "segments": len(segment_rows),
             "storyboard_frames": len(board_rows),
             "tags": sorted({r["tag"] for r in move_rows.values()}),
             "references_used": references_used,
             "max_similarity": max([r["similarity"]
                                    for r in segment_rows], default=0.0),
             "min_study_coverage": min(
                 [r["study_coverage"] for r in ref_rows.values()],
                 default=0.0),
             "aspect": mp4["aspect"] if mp4 else None,
             "caption_coverage": coverage,
             "caption_chunks": len(caption_rows), "duration_s": duration,
             "bad_brief": bad_brief, "bad_references": bad_references,
             "duplicate_references": duplicate_references,
             "unofficial": unofficial, "thin_study": thin_study,
             "bad_moves": bad_moves, "duplicate_moves": duplicate_moves,
             "move_overlap": move_overlap, "bad_segments": bad_segments,
             "duplicate_segments": duplicate_segments, "copying": copying,
             "unaligned": unaligned, "tiling": tiling,
             "bad_duration": bad_duration,
             "single_reference": single_reference,
             "bad_storyboard": bad_storyboard, "bad_exports": bad_exports,
             "missing_mp4": mp4 is None,
             "bad_verification": bad_verification,
             "big_chunks": big_chunks, "fast_captions": fast_captions,
             "timeline_outside": timeline_outside,
             "probe_unknown": probe_unknown,
             "probe_mismatches": probe_mismatches,
             "unused_moves": unused_moves, "unlabelled": unlabelled}
    stats["ship_ready"] = not any((bad_brief, bad_references,
        duplicate_references, unofficial, thin_study, bad_moves,
        duplicate_moves, move_overlap, bad_segments, duplicate_segments,
        copying, unaligned, tiling, bad_duration, single_reference,
        bad_storyboard, bad_exports, stats["missing_mp4"],
        bad_verification, big_chunks, timeline_outside, probe_unknown,
        probe_mismatches, coverage < 0.5))
    req = {"title": str(title).strip(), "brief": brief_row,
           "references": [ref_rows[k] for k in sorted(ref_rows)],
           "moves": [move_rows[k] for k in sorted(move_rows)],
           "moves_by_id": move_rows, "remix": segment_rows,
           "storyboard": board_rows, "exports": export_rows,
           "verification": verification if isinstance(verification, dict)
           else None,
           "captions": caption_rows, "probes": probe_rows,
           "duration_s": duration, "fps": fps, "frames": frames,
           "stats": stats}
    req["sha256"] = _hashlib.sha256(_json.dumps(
        req, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return req


def movelib_at(title, brief, remix, t_s, **kwargs):
    """State at ``t_s``; out-of-range refused."""
    req = movelib_compile(title, brief, remix, **kwargs)
    t_s = _movelib_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError("movelib t_s %r outside the piece" % (t_s,))
    return _movelib_state(req, t_s)


def movelib_png_bytes(title, brief, remix, **kwargs):
    """Reference/move/remix/storyboard/caption sheet as PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = movelib_compile(title, brief, remix, **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16), "movelib %s" % req["title"][:52],
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106), (120, 160, 230),
               (220, 120, 140)]
    rows = (("remix", [(r["start_s"], r["end_s"], r["id"])
                       for r in req["remix"]], 50),
            ("storyboard", [(r["t_s"], r["t_s"] + 0.4, r["segment"])
                            for r in req["storyboard"]], 100),
            ("captions", [(r["start_s"], r["end_s"], r["text"])
                          for r in req["captions"]], 150))
    for label, items, y in rows:
        draw.text((30, y + 5), label, fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26], fill=(52, 56, 72))
        for i, (start, end, name) in enumerate(items):
            x0 = 150 + 610 * start / total
            x1 = 150 + 610 * end / total
            draw.rectangle([x0, y + 3, max(x1, x0 + 2), y + 23],
                           fill=colours[i % len(colours)])
            if x1 - x0 > 45:
                draw.text((x0 + 3, y + 6), str(name)[:12],
                          fill=(20, 20, 28))
    st = req["stats"]
    draw.text((30, 210), "references %d moves %d segments %d storyboard %d"
              % (st["references"], st["moves"], st["segments"],
                 st["storyboard_frames"]), fill=(180, 240, 200))
    draw.text((30, 240), "tags %s max similarity %.2f study %.0f%%"
              % (",".join(st["tags"]), st["max_similarity"],
                 100 * st["min_study_coverage"]), fill=(180, 240, 200))
    draw.text((30, 270), "aspect %s frames %d captions %.0f%%"
              % (st["aspect"], req["frames"],
                 100 * st["caption_coverage"]), fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def movelib_svg_text(title, brief, remix, **kwargs):
    req = movelib_compile(title, brief, remix, **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" '
           'height="300">',
           '<rect width="1100" height="300" fill="#181820"/>']
    rows = (([(r["start_s"], r["end_s"], r["id"]) for r in req["remix"]],
             "#35a58c"),
            ([(r["start_s"], r["end_s"], r["text"][:12])
              for r in req["captions"]], "#e9c46a"))
    for i, (items, colour) in enumerate(rows):
        y = 40 + i * 50
        out.append('<rect x="150" y="%d" width="610" height="30" '
                   'fill="#343848"/>' % y)
        for start, end, name in items:
            x = 150 + 610 * start / total
            w = max(610 * (end - start) / total, 2)
            out.append('<rect x="%.1f" y="%d" width="%.1f" height="24" '
                       'fill="%s"/>' % (x, y + 3, w, colour))
            out.append('<text x="%.1f" y="%d" fill="#f0f0f5" '
                       'font-size="11">%s</text>' % (x + 3, y + 18, name))
    st = req["stats"]
    out.append('<text x="30" y="220" fill="#b4f0c8" font-size="13">'
               'movelib %s: %d references, %d moves, %s, captions %.0f%%'
               '</text>' % (req["title"], st["references"], st["moves"],
                            st["aspect"], 100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def movelib_chapters_text(title, brief, remix, **kwargs):
    req = movelib_compile(title, brief, remix, **kwargs)
    lines = ["# movelib chapters: %s" % req["title"]]
    for r in req["remix"]:
        lines.append("%.3f %s moves %s similarity %.2f %s"
                     % (r["start_s"], r["id"], ",".join(r["move_ids"]),
                        r["similarity"], r["label"]))
    return "\n".join(lines) + "\n"


def movelib_manifest_text(title, brief, remix, **kwargs):
    req = movelib_compile(title, brief, remix, **kwargs)
    st = req["stats"]
    lines = ["movelib manifest: %s" % req["title"],
             "references: %d moves: %d segments: %d storyboard: %d"
             % (st["references"], st["moves"], st["segments"],
                st["storyboard_frames"]),
             "aspect: %s max similarity: %.2f study: %.0f%%"
             % (st["aspect"], st["max_similarity"],
                100 * st["min_study_coverage"]),
             "sha256: %s" % req["sha256"]]
    for r in req["references"]:
        lines.append("reference %s %s study %.0f%%"
                     % (r["id"], r["title"], 100 * r["study_coverage"]))
    for r in req["exports"]:
        lines.append("export %s %s %s" % (r["kind"], r["aspect"],
                                          r["sha256"][:16]))
    return "\n".join(lines) + "\n"


def movelib_export_json_text(title, brief, remix, **kwargs):
    import json as _json
    return _json.dumps(movelib_compile(title, brief, remix, **kwargs),
                       indent=2, sort_keys=True) + "\n"


def movelib_export_csv_text(title, brief, remix, **kwargs):
    req = movelib_compile(title, brief, remix, **kwargs)
    lines = ["segment,start_s,end_s,moves,similarity"]
    for r in req["remix"]:
        lines.append("%s,%.3f,%.3f,%s,%.2f"
                     % (r["id"], r["start_s"], r["end_s"],
                        "+".join(r["move_ids"]), r["similarity"]))
    return "\n".join(lines) + "\n"


def _movelib_kwargs(d):
    return {"references": d.get("references"), "moves": d.get("moves"),
            "storyboard": d.get("storyboard"),
            "exports": d.get("exports"),
            "verification": d.get("verification"),
            "captions": d.get("captions"), "probes": d.get("probes"),
            "duration_s": d.get("duration_s"), "fps": d.get("fps", 24)}


def _movelib_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("movelib-board-undeclared", "error",
            "movelib name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("movelib-licence", "error",
            "licence %r is not contract-only "
            "(ronkenx9/motion-library-skill, MIT verified via web search "
            "2026-12-12; motion-library study + remix contract; house "
            "pattern contract-only, host/agent/library site outside, "
            "no code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = movelib_compile(d.get("title"), d.get("brief"),
                                d.get("remix"), **_movelib_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("movelib-invalid-input", "error", str(exc),
            "declare a motion library the compiler can hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"references": st["references"], "moves": st["moves"],
                 "segments": st["segments"],
                 "storyboard_frames": st["storyboard_frames"],
                 "tags": st["tags"],
                 "references_used": st["references_used"],
                 "max_similarity": st["max_similarity"],
                 "aspect": st["aspect"], "frames": proof["frames"],
                 "caption_coverage": st["caption_coverage"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("movelib-bad-brief", st["bad_brief"], "brief invalid: %s" % (st["bad_brief"],), "declare product, audience, hook and end_card", "brief"),
            ("movelib-bad-reference", st["bad_references"] or st["duplicate_references"], "bad/duplicate references %s" % (st["bad_references"] + st["duplicate_references"],), "unique titled hashed references, positive duration, rights declared", "references"),
            ("movelib-unofficial", st["unofficial"], "references not official study-only uploads %s" % (st["unofficial"],), "study official brand uploads only, never ship them", "references"),
            ("movelib-thin-study", st["thin_study"], "frame-by-frame study under 90%% %s" % (st["thin_study"],), "break the reference down frame by frame", "references"),
            ("movelib-bad-move", st["bad_moves"] or st["duplicate_moves"], "bad/duplicate moves %s" % (st["bad_moves"] + st["duplicate_moves"],), "unique named moves, known reference, job tag, measured duration/easing/peak_speed", "moves"),
            ("movelib-move-overlap", st["move_overlap"], "moves overlap inside a reference %s" % (st["move_overlap"],), "sort moves per reference without overlap", "moves"),
            ("movelib-bad-segment", st["bad_segments"] or st["duplicate_segments"], "bad/duplicate remix segments %s" % (st["bad_segments"] + st["duplicate_segments"],), "unique segments on known moves, transformation declared, similarity 0..1", "remix"),
            ("movelib-copying", st["copying"], "segments copy the reference %s" % (st["copying"],), "remix originally: similarity at most 0.65, no copied assets", "remix"),
            ("movelib-unaligned", st["unaligned"], "segments not frame-aligned at fps %s" % (st["unaligned"],), "align segment bounds to whole frames", "remix"),
            ("movelib-tiling", st["tiling"], "remix does not tile: %s" % (st["tiling"],), "tile the piece end to end without gaps", "remix"),
            ("movelib-bad-duration", st["bad_duration"], "declared duration_s differs from the remix", "match duration_s to the segments", "remix"),
            ("movelib-single-reference", st["single_reference"], "remix draws on fewer than two references", "remix moves from at least two studied references", "remix"),
            ("movelib-bad-storyboard", st["bad_storyboard"], "launch storyboard invalid: %s" % (st["bad_storyboard"],), "4-6 real-UI frames on their segments, hook first second, end card last second", "storyboard"),
            ("movelib-bad-export", st["bad_exports"], "bad exports %s" % (st["bad_exports"],), "hashed mp4, aspect 9:16/16:9/1:1 sized to the ratio", "ship"),
            ("movelib-missing-mp4", st["missing_mp4"], "no mp4 export", "export the rendered mp4", "ship"),
            ("movelib-unverified", st["bad_verification"], "verification not frames/hash matched", "verify frames and hash before shipping", "ship"),
            ("movelib-big-caption", st["big_chunks"], "caption chunks over 42 chars %s" % (st["big_chunks"],), "bound caption chunks", "ship"),
            ("movelib-caption-outside", st["timeline_outside"], "captions outside the piece %s" % (st["timeline_outside"],), "keep captions inside the piece", "ship"),
            ("movelib-probe-unknown", st["probe_unknown"], "probes outside the piece %s" % (st["probe_unknown"],), "probe inside the piece", "ship"),
            ("movelib-probe-mismatch", st["probe_mismatches"], "probe mismatches %s" % (st["probe_mismatches"],), "fix the remix or the probe", "ship"),
        )
        for code, bad, message, fix, stage in checks:
            if bad:
                add(code, "error", message, fix, stage)
        if st["caption_coverage"] < 0.5:
            add("movelib-caption-coverage", "error",
                "captions cover only %.0f%% of the piece"
                % (100 * st["caption_coverage"],),
                "caption at least half the piece", "ship")
        if st["unused_moves"]:
            add("movelib-unused-move", "warning",
                "studied moves never remixed %s" % (st["unused_moves"],),
                "remix or drop unused moves", "remix")
        if st["unlabelled"]:
            add("movelib-unlabelled", "warning",
                "segments without a label %s" % (st["unlabelled"],),
                "label every segment", "remix")
        if st["fast_captions"]:
            add("movelib-fast-caption", "warning",
                "caption(s) over 4 words/s: %s" % (st["fast_captions"],),
                "slow captions to reading speed", "ship")
        if complete:
            if rendered != proof:
                add("movelib-rendered-mismatch", "error",
                    "rendered movelib compile differs from "
                    "movelib_compile output",
                    "ship movelib_compile(...) verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed") if isinstance(d, dict) else "completed"
    if status not in MOVELIB_STATUSES:
        add("movelib-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("movelib-output-failed", "error", "movelib marked failed",
            "recompile the motion library; do not ship", "declared")
    return findings, complete, verified, facts


def _movelib_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "movelib", raw, accepted, errors_first=True)


def _movelib_evaluate(d):
    return _gate_evaluate(_movelib_raw_findings,
                          _movelib_apply_accepted, d)


def _movelib_normalise(d):
    return _gate_normalise(
        d, "movelib",
        ("board", "licence", "title", "brief",
         "remix"),
        _movelib_kwargs)


def movelib_plan(d):
    """تخطّط بوابة movelib. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "brief", "remix", "references", "moves",
    "storyboard", "exports", "verification",
    "captions", "probes", "duration_s", "fps",
    "rendered": <movelib_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("movelib",
                      _movelib_normalise,
                      _movelib_evaluate, d)


def movelib_check(plan):
    """تتحقق من قاموس :func:`movelib_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("movelib", "a",
                       _movelib_evaluate,
                       movelib_coverage, plan)


movelib_report = _gate_report_fn(
    "movelib", movelib_check,
    doc="نتيجة البوابة + عدّات لكل كود لقطعة واحدة.")


movelib_text = _gate_text_fn("movelib",
    movelib_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def movelib_coverage():
    """ضمانات movelib السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد مكتبة الحركة المعلن بنفسها (موجز، دراسة
    مرجعيات رسمية إطارًا بإطار، حركات مسماة
    ومقاسة وموسومة بالوظيفة، ريمكس محدود
    التشابه، لوحة إطلاق بواجهة حقيقية، تحقق
    MP4، تعليقات)؛ المضيف ووكيله وموقع المكتبة
    (MIT كما دوّنها القلم، عقد فقط) يبقون خارجًا."""
    return _gate_coverage(
        MOVELIB_GUARANTEES, [
        ('declared', 'covered', 'contract-only licence declared'),
        ('brief', 'covered', 'product, audience, hook, end card declared'),
        ('references', 'covered', 'official study-only uploads, frame-by-frame coverage'),
        ('moves', 'covered', 'named, measured, job-tagged moves per reference'),
        ('remix', 'covered', 'tiling segments, transformation, similarity bound'),
        ('storyboard', 'covered', '4-6 real-UI launch frames, hook to end card'),
        ('ship', 'covered', 'mp4 aspect verification, captions, probes, hashed state')])


def _handler(payload):
    """حكم film.movelib على حزمة معلنة.

    بحمولة فيها title وbrief وremix بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "movelib needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("brief") is None \
                or bundle.get("remix") is None:
            raise ValueError(
                "movelib needs rendered, or "
                "title+brief+remix")
        bundle["rendered"] = movelib_compile(
            bundle["title"], bundle["brief"],
            bundle["remix"],
            **_movelib_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = movelib_report(movelib_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد مكتبة الحركة: موجز معلن "
        "(منتج وجمهور وخطاف وبطاقة ختام) "
        "ومرجعيات مدروسة من رفعات رسمية فقط "
        "تُدرس ولا تُشحن بتفكيك إطار بإطار "
        "يغطي 90% على الأقل، وحركات مسماة "
        "ومقاسة وموسومة بالوظيفة "
        "(hook/reveal/transition/emphasis/cta/"
        "loop) داخل مرجعها مرتبة غير متداخلة، "
        "ومقاطع ريمكس تبلط القطعة محاذاة "
        "للإطارات بقائمة تحويل وتشابه بحد "
        "أقصى 0.65 وبلا أصول منسوخة ومن "
        "مرجعين على الأقل، ولوحة إطلاق 4-6 "
        "إطارات بواجهة حقيقية من خطاف الثانية "
        "الأولى لبطاقة ختام الثانية الأخيرة، "
        "وتصدير MP4 مبصوم بنسبة ومقاس "
        "يطابقها وتحقق إطارات وبصمة، "
        "وتعليقات تغطي نصف القطعة، ومجسات "
        "مقطع وحركة عند زمن تتحقق ضد "
        "المحسوب، وورقة PNG وأشرطة SVG "
        "وفصول وبيان وتصدير JSON وCSV قبل "
        "الشحن (movelib motion library study "
        "references official upload moves "
        "measured tagged remix similarity "
        "storyboard real UI launch captions "
        "probes ship auditable "
        "motion-library-skill)",
        "board{name}, licence, title, brief, "
        "remix, references?, moves?, "
        "storyboard?, exports?, verification?, "
        "captions?, probes?, duration_s?, fps?, "
        "rendered? | title+brief+remix, "
        "accepted?"),
}
