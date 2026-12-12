"""بوابة عقد الوثائقي بالمصادر الأولية (film.truedoc).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``truedoc`` في القلم الحي: وثائقي قصير يفتح
بسؤال ينتهي بعلامة استفهام، ومصادر أولية أولًا
(واحد على الأقل primary/archive) لكل منها نوع
وموضع وبصمة وحقوق إعادة استخدام وائتمان، وتفصيلة
واحدة قابلة للفحص مرتبطة بمصدر معروف وموصوفة
داخل القطعة في صندوق إطار مُطبّع وتبقى طويلًا بما
يكفي للتحقق، وضربات تبلط القطعة بلا فجوات تفتح
بالسؤال ويلي الجوابُ فيها التفصيلةَ ومصادرها
معروفة وكل مصدر مستخدم مُئتمن، وادعاءات كل منها
مرتبط بضربة معروفة ومصدر معروف واحد على الأقل،
وعقد مراجعة يطابق القطعة (إطارات متوقعة = المدة
× المعدل، مقاس معلن، عدد إشارات تعليق يطابق
التعليقات، SRT مبصوم) وتسليم MP4 مبصوم بمعدل
القطعة ومقاسها زائد حزمة قابلة للتحرير مبصومة
تحمل النص والمصادر والتعليقات، وتعليقات تغطي
القطعة بقطع محدودة، ومجسّات {t_s, expect_beat,
expect_source} تُتحقق ضد حالة الضربة، وحالة أي
زمن حتمية ومُجزّأة. نموذج EH-bitcoin/
true-story-video مدروس منها (MIT؛ عقد فقط،
المضيف خارجًا) — لا مضيف ولا وكيل ولا مراجع
FFmpeg ولا كود ولا نص مضمّن، ولا يُدّعى أن
المضيف أو مراجِعه شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث truedoc وtrue-story في white_rose لم يجد
شيئًا): ``film.threegate`` بطاقات ثلاث بوابات،
و``film.adplan`` موجز إعلان ولقطاته؛ لا شيء
قبلها جمّع المصادر الأولية بحقوق إعادة
الاستخدام والتفصيلة القابلة للفحص والادعاءات
الموثقة ومراجعة التصدير ضد العقد وتسليم MP4
والحزمة القابلة للتحرير في بوابة واحدة.

- :func:`truedoc_compile` تجميع العقد.
- :func:`truedoc_at` حالة القطعة عند زمن.
- :func:`truedoc_export_json_text` تصدير JSON.
- :func:`truedoc_export_csv_text` تصدير CSV.
- :func:`truedoc_png_bytes` ورقة ضربات PNG.
- :func:`truedoc_svg_text` أشرطة ضربات SVG.
- :func:`truedoc_chapters_text` فصول الضربات.
- :func:`truedoc_manifest_text` بيان المصادر.
- البوابة ``truedoc_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, question, sources, duration_s, fps,
  detail, beats, claims, credits, review,
  exports, captions, probes, rendered, status,
  accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف EH-bitcoin/true-story-video
(MIT، عقد فقط) ووكيله ومراجع FFmpeg يبقون
خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json

from .gate_report import gate_plan as _gate_plan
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

CAPABILITY = "film.truedoc"

TRUEDOC_GUARANTEES = (
    ("declared", "documentary title and "
     "contract-only licence are declared; a "
     "claimed non-contract licence blocks; the "
     "opening question is declared and ends "
     "with a question mark"),
    ("sources", "sources are primary-first: at "
     "least one primary/archive source, each "
     "with kind, locator, hash, reuse rights "
     "and credit; missing rights or a duplicate "
     "source blocks"),
    ("detail", "one inspectable detail binds a "
     "known source, is described, sits inside "
     "the piece in a normalized frame box, and "
     "stays long enough to check"),
    ("beats", "beats tile the piece without "
     "gaps, the question beat opens, an answer "
     "beat follows the detail, beat sources are "
     "known, and every used source is credited"),
    ("claims", "every claim is bound to a known "
     "beat and at least one known source; an "
     "unsourced claim blocks"),
    ("review", "the review contract matches the "
     "piece: expected frames equal duration "
     "times fps, size is declared, caption cue "
     "count matches the captions and the SRT "
     "is hashed; delivery is a hashed MP4 at "
     "piece fps and size plus a hashed editable "
     "pack holding script, sources and captions"),
    ("totals", "totals are measured: sources, "
     "primary count, beats, sourced-claim "
     "share, frames, caption coverage with "
     "bounded chunks, detail window; probes "
     "{t_s, expect_beat, expect_source} verify "
     "the beat state, truedoc_at is deterministic "
     "and hashed, out-of-range refused, and "
     "report, sheet, SVG, manifest and export "
     "JSON/CSV are compiled deterministically "
     "and hashed"),
)
TRUEDOC_STATUSES = ("completed", "failed")
TRUEDOC_MAX_ITEMS = 65536
TRUEDOC_SOURCE_KINDS = ("primary", "archive",
                        "data", "recording",
                        "other")
TRUEDOC_PRIMARY_KINDS = ("primary", "archive")
TRUEDOC_BEAT_ROLES = ("question", "detail",
                      "evidence", "answer",
                      "credit", "other")
TRUEDOC_EXPORT_KINDS = ("mp4", "zip", "json",
                        "other")
TRUEDOC_PACK_CONTENTS = ("script", "sources",
                         "captions")


def _truedoc_num(value, what):
    what = "truedoc " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def _truedoc_state(req, t_s):
    """حالة محسوبة عند ``t_s``: إطار وضربة نشطة
    ومصادرها وهل التفصيلة على الشاشة وتعليق؛
    مُجزّأة وحتمية."""
    beat = None
    for row in req["beats"]:
        if row["start_s"] <= t_s < row["end_s"]:
            beat = row
            break
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            caption = row["text"]
            break
    detail = req["detail"] or {}
    state = {
        "t_s": round(t_s, 6),
        "frame": int(t_s * req["fps"]),
        "beat": beat["id"] if beat else None,
        "role": beat["role"] if beat else None,
        "sources": list(beat["source_ids"])
        if beat else [],
        "detail_active": bool(
            detail and detail["start_s"] <= t_s
            < detail["end_s"]),
        "caption": caption}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def _id_list(value, what):
    rows = value or []
    if not isinstance(rows, list):
        raise ValueError(
            "truedoc %s must be a list" % what)
    return [str(item) for item in rows]


def truedoc_compile(title, question, sources,
                    duration_s=None, fps=24,
                    detail=None, beats=None,
                    claims=None, credits=None,
                    review=None, exports=None,
                    captions=None, probes=None):
    """تجمّع عقد وثائقي بالمصادر الأولية: سؤال
    افتتاحي ومصادر أولية بحقوق إعادة استخدام
    وتفصيلة قابلة للفحص وضربات مبلطة وادعاءات
    موثقة وائتمانات ومراجعة التصدير ضد العقد
    (إطارات ومقاس وإشارات تعليق وبصمة SRT)
    وتسليم MP4 وحزمة قابلة للتحرير وتعليقات
    ومجسّات. ترجع مجاميع مقاسة وقوائم صفوف سيئة
    وبصمة محتوى. ترفع ValueError على أشكال
    مشوّهة؛ الانتهاكات الدلالية تهبط في
    ``stats``."""
    if not str(title or "").strip():
        raise ValueError("truedoc title required")
    fps = _truedoc_num(fps, "fps")
    for name, value in (("sources", sources),
                        ("beats", beats),
                        ("claims", claims),
                        ("credits", credits),
                        ("exports", exports),
                        ("captions", captions),
                        ("probes", probes)):
        if value is not None and not isinstance(
                value, list):
            raise ValueError("truedoc %s must be a list"
                             % name)
        if isinstance(value, list) and len(
                value) > TRUEDOC_MAX_ITEMS:
            raise ValueError("truedoc %s too many"
                             % name)
    question_out = str(question or "").strip()
    bad_question = []
    if not question_out.endswith("?"):
        bad_question.append("question")
    source_rows = []
    bad_sources = []
    duplicate_sources = []
    rights_missing = []
    unlabelled = []
    seen = set()
    for row in sources or []:
        if not isinstance(row, dict):
            raise ValueError(
                "truedoc source must be a dict")
        sid = str(row.get("id") or "")
        kind = str(row.get("kind") or "")
        locator = str(row.get("locator") or "")
        shash = str(row.get("hash") or "")
        rights = str(row.get("rights") or "")
        credit = str(row.get("credit") or "")
        label = str(row.get("label") or "")
        if sid in seen:
            duplicate_sources.append(sid)
        seen.add(sid)
        if not sid or kind not in \
                TRUEDOC_SOURCE_KINDS \
                or not locator or not shash \
                or not credit:
            bad_sources.append(sid or "?")
        if not rights:
            rights_missing.append(sid or "?")
        if not label:
            unlabelled.append(sid or "?")
        source_rows.append({
            "id": sid, "label": label, "kind": kind,
            "locator": locator, "hash": shash,
            "rights": rights, "credit": credit})
    primary_count = sum(
        1 for r in source_rows
        if r["kind"] in TRUEDOC_PRIMARY_KINDS)
    source_ids = {r["id"] for r in source_rows}
    beat_rows = []
    bad_beats = []
    duplicate_beats = []
    seen_beats = set()
    for row in beats or []:
        if not isinstance(row, dict):
            raise ValueError(
                "truedoc beat must be a dict")
        start = round(_truedoc_num(
            row.get("start_s"), "beat start_s"), 6)
        end = round(_truedoc_num(
            row.get("end_s"), "beat end_s"), 6)
        bid = str(row.get("id") or "")
        role = str(row.get("role") or "")
        narration = str(row.get("narration") or "")
        beat_sources = _id_list(
            row.get("source_ids"), "beat source_ids")
        if bid in seen_beats:
            duplicate_beats.append(bid)
        seen_beats.add(bid)
        if not bid or end <= start or start < 0 \
                or role not in TRUEDOC_BEAT_ROLES \
                or not narration \
                or any(s not in source_ids
                       for s in beat_sources):
            bad_beats.append(bid or "?")
        beat_rows.append({
            "id": bid, "role": role,
            "start_s": start, "end_s": end,
            "source_ids": beat_sources,
            "narration": narration})
    beat_rows.sort(key=lambda r: (r["start_s"],
                                  r["id"]))
    if duration_s is None:
        duration = max((r["end_s"]
                        for r in beat_rows),
                       default=0.0)
    else:
        duration = _truedoc_num(duration_s,
                                "duration_s")
    duration = round(duration, 6)
    bad_format = []
    if fps not in (24, 25, 30, 60):
        bad_format.append("fps")
    if duration <= 0:
        bad_format.append("duration")
    tiling = []
    cursor = 0.0
    for row in beat_rows:
        if abs(row["start_s"] - cursor) > 1e-6:
            tiling.append(row["id"])
        cursor = max(cursor, row["end_s"])
    if beat_rows and abs(cursor - duration) > 1e-6:
        tiling.append("end")
    question_first = bool(
        beat_rows
        and beat_rows[0]["role"] == "question")
    detail_out = None
    bad_detail = []
    detail_window = 0.0
    if detail is not None:
        if not isinstance(detail, dict):
            raise ValueError(
                "truedoc detail must be a dict")
        d_start = round(_truedoc_num(
            detail.get("start_s"),
            "detail start_s"), 6)
        d_end = round(_truedoc_num(
            detail.get("end_s"), "detail end_s"), 6)
        box = detail.get("box") or []
        if not isinstance(box, list) \
                or len(box) != 4:
            raise ValueError(
                "truedoc detail box must be "
                "[x, y, w, h]")
        box = [round(_truedoc_num(v, "detail box"),
                     6) for v in box]
        detail_out = {
            "source_id": str(
                detail.get("source_id") or ""),
            "description": str(
                detail.get("description") or ""),
            "start_s": d_start, "end_s": d_end,
            "box": box}
        detail_window = round(d_end - d_start, 6)
        if detail_out["source_id"] \
                not in source_ids \
                or not detail_out["description"] \
                or d_start < 0 or d_end > duration \
                or d_end <= d_start \
                or box[0] < 0 or box[1] < 0 \
                or box[2] <= 0 or box[3] <= 0 \
                or box[0] + box[2] > 1 + 1e-6 \
                or box[1] + box[3] > 1 + 1e-6:
            bad_detail.append(
                detail_out["source_id"] or "?")
    else:
        bad_detail.append("missing")
    short_detail = bool(
        detail_out and 0 < detail_window < 2)
    answer_after_detail = bool(
        detail_out and any(
            r["role"] == "answer"
            and r["start_s"]
            >= detail_out["end_s"] - 1e-6
            for r in beat_rows))
    claim_rows = []
    bad_claims = []
    unsourced_claims = []
    duplicate_claims = []
    seen_claims = set()
    beat_ids = {r["id"] for r in beat_rows}
    for row in claims or []:
        if not isinstance(row, dict):
            raise ValueError(
                "truedoc claim must be a dict")
        cid = str(row.get("id") or "")
        text = str(row.get("text") or "")
        beat_id = str(row.get("beat_id") or "")
        claim_sources = _id_list(
            row.get("source_ids"), "claim source_ids")
        if cid in seen_claims:
            duplicate_claims.append(cid)
        seen_claims.add(cid)
        if not claim_sources:
            unsourced_claims.append(cid or "?")
        if not cid or not text \
                or beat_id not in beat_ids \
                or any(s not in source_ids
                       for s in claim_sources):
            bad_claims.append(cid or "?")
        claim_rows.append({
            "id": cid, "text": text,
            "beat_id": beat_id,
            "source_ids": claim_sources})
    sourced = sum(1 for r in claim_rows
                  if r["source_ids"] and all(
                      s in source_ids
                      for s in r["source_ids"]))
    sourced_share = round(
        sourced / len(claim_rows), 6) \
        if claim_rows else 0.0
    used_sources = set()
    for row in beat_rows:
        used_sources.update(row["source_ids"])
    for row in claim_rows:
        used_sources.update(row["source_ids"])
    if detail_out:
        used_sources.add(detail_out["source_id"])
    used_sources &= source_ids
    credit_rows = [str(c) for c in credits or []]
    credited = set(credit_rows)
    for row in beat_rows:
        if row["role"] == "credit":
            credited.update(row["source_ids"])
    uncredited = sorted(used_sources - credited)
    unused_sources = sorted(source_ids
                            - used_sources)
    caption_rows = []
    big_chunks = []
    fast_captions = []
    timeline_outside = []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            raise ValueError(
                "truedoc caption must be a dict")
        start = round(_truedoc_num(
            row.get("start_s"), "caption start_s"), 6)
        end = round(_truedoc_num(
            row.get("end_s"), "caption end_s"), 6)
        text = str(row.get("text") or "")
        words = len(text.split())
        if words > 6 or len(text) > 42:
            big_chunks.append(text[:24])
        if end > start and words / (end - start) > 4:
            fast_captions.append(text[:24])
        if start < 0 or end > duration \
                or end <= start:
            timeline_outside.append(text[:24])
        covered += max(0.0, min(end, duration)
                       - max(start, 0.0))
        caption_rows.append({
            "start_s": start, "end_s": end,
            "text": text})
    coverage = round(covered / duration, 6) \
        if duration > 0 else 0.0
    frames = int(round(duration * fps))
    review_out = None
    bad_review = []
    if review is not None:
        if not isinstance(review, dict):
            raise ValueError(
                "truedoc review must be a dict")
        review_out = {
            "frames": _truedoc_num(
                review.get("frames"),
                "review frames"),
            "width": _truedoc_num(
                review.get("width", 0),
                "review width"),
            "height": _truedoc_num(
                review.get("height", 0),
                "review height"),
            "caption_cues": _truedoc_num(
                review.get("caption_cues"),
                "review caption_cues"),
            "srt_hash": str(
                review.get("srt_hash") or "")}
        if review_out["frames"] != frames:
            bad_review.append("frames")
        if review_out["width"] <= 0 \
                or review_out["height"] <= 0:
            bad_review.append("size")
        if review_out["caption_cues"] \
                != len(caption_rows):
            bad_review.append("caption_cues")
        if not review_out["srt_hash"]:
            bad_review.append("srt_hash")
    else:
        bad_review.append("missing")
    export_rows = []
    bad_exports = []
    present_kinds = set()
    for row in exports or []:
        if not isinstance(row, dict):
            raise ValueError(
                "truedoc export must be a dict")
        e_fps = _truedoc_num(row.get("fps", fps),
                             "export fps")
        e_w = _truedoc_num(
            row.get("width",
                    review_out["width"]
                    if review_out else 0),
            "export width")
        e_h = _truedoc_num(
            row.get("height",
                    review_out["height"]
                    if review_out else 0),
            "export height")
        eid = str(row.get("id") or "")
        kind = str(row.get("kind") or "")
        ehash = str(row.get("hash") or "")
        contents = row.get("contents") or []
        if not isinstance(contents, list):
            raise ValueError(
                "truedoc export contents must "
                "be a list")
        contents = sorted(str(c) for c in contents)
        if not eid \
                or kind not in TRUEDOC_EXPORT_KINDS \
                or not ehash:
            bad_exports.append(eid or "?")
        if kind == "mp4" and (
                e_fps != fps or not review_out
                or e_w != review_out["width"]
                or e_h != review_out["height"]):
            bad_exports.append(eid or "?")
        if kind in ("zip", "json") and any(
                c not in contents
                for c in TRUEDOC_PACK_CONTENTS):
            bad_exports.append(eid or "?")
        present_kinds.add(kind)
        export_rows.append({
            "id": eid, "kind": kind, "hash": ehash,
            "fps": e_fps, "width": e_w,
            "height": e_h, "contents": contents})
    missing_exports = []
    if "mp4" not in present_kinds:
        missing_exports.append("mp4")
    if not present_kinds & {"zip", "json"}:
        missing_exports.append("pack")
    probe_rows = []
    probe_unknown = []
    probe_mismatches = []
    for row in probes or []:
        if not isinstance(row, dict):
            raise ValueError(
                "truedoc probe must be a dict")
        t_s = round(_truedoc_num(
            row.get("t_s"), "probe t_s"), 6)
        expect_beat = row.get("expect_beat")
        expect_source = row.get("expect_source")
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(t_s)
            probe_rows.append({
                "t_s": t_s,
                "expect_beat": expect_beat,
                "expect_source": expect_source,
                "beat": None, "passed": False})
            continue
        state = _truedoc_state(
            {"beats": beat_rows,
             "captions": caption_rows,
             "detail": detail_out, "fps": fps}, t_s)
        passed = expect_beat is None \
            or expect_beat == state["beat"]
        if expect_source is not None:
            passed = passed and expect_source \
                in state["sources"]
        if not passed:
            probe_mismatches.append(
                [t_s, expect_beat, state["beat"],
                 expect_source, state["sources"]])
        probe_rows.append({
            "t_s": t_s, "expect_beat": expect_beat,
            "expect_source": expect_source,
            "beat": state["beat"],
            "sources": state["sources"],
            "passed": passed})
    stats = {
        "sources": len(source_rows),
        "primary_sources": primary_count,
        "beats": len(beat_rows),
        "claims": len(claim_rows),
        "sourced_claims": sourced,
        "sourced_share": sourced_share,
        "exports": len(export_rows),
        "caption_coverage": coverage,
        "caption_chunks": len(caption_rows),
        "detail_window_s": detail_window,
        "duration_s": duration,
        "no_sources": not source_rows,
        "no_beats": not beat_rows,
        "no_claims": not claim_rows,
        "bad_question": bad_question,
        "bad_sources": bad_sources,
        "duplicate_sources": duplicate_sources,
        "rights_missing": rights_missing,
        "no_primary": primary_count == 0,
        "bad_detail": bad_detail,
        "short_detail": short_detail,
        "bad_beats": bad_beats,
        "duplicate_beats": duplicate_beats,
        "tiling": tiling,
        "question_first": question_first,
        "answer_after_detail":
            answer_after_detail,
        "bad_claims": bad_claims,
        "unsourced_claims": unsourced_claims,
        "duplicate_claims": duplicate_claims,
        "uncredited": uncredited,
        "unused_sources": unused_sources,
        "bad_review": bad_review,
        "bad_exports": bad_exports,
        "missing_exports": missing_exports,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "timeline_outside": timeline_outside,
        "bad_format": bad_format,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatches,
        "unlabelled": unlabelled,
    }
    stats["ship_ready"] = not any((
        stats["no_sources"], stats["no_beats"],
        stats["no_claims"], bad_question,
        bad_sources, duplicate_sources,
        rights_missing, stats["no_primary"],
        bad_detail, bad_beats, duplicate_beats,
        tiling, not question_first,
        not answer_after_detail, bad_claims,
        unsourced_claims, duplicate_claims,
        uncredited, bad_review, bad_exports,
        missing_exports, big_chunks,
        timeline_outside, bad_format,
        probe_unknown, probe_mismatches,
        coverage < 0.5))
    req = {"title": str(title).strip(),
           "question": question_out,
           "sources": source_rows,
           "detail": detail_out,
           "beats": beat_rows,
           "claims": claim_rows,
           "credits": credit_rows,
           "review": review_out,
           "exports": export_rows,
           "captions": caption_rows,
           "probes": probe_rows,
           "duration_s": duration, "fps": fps,
           "frames": frames, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req


def truedoc_at(title, question, sources, t_s,
               **kwargs):
    """حالة عند ``t_s``؛ خارج المدى يُرفض."""
    req = truedoc_compile(title, question,
                          sources, **kwargs)
    t_s = _truedoc_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "truedoc t_s %r outside the piece"
            % (t_s,))
    return _truedoc_state(req, t_s)


def truedoc_png_bytes(title, question, sources,
                      **kwargs):
    """ورقة ضربات وتفصيلة وتعليقات بايتات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = truedoc_compile(title, question,
                          sources, **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16),
              "truedoc %s: %s"
              % (req["title"], req["question"][:52]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106),
               (120, 160, 230), (220, 120, 140),
               (160, 220, 160), (200, 170, 240)]
    draw.text((30, 55), "beats",
              fill=(200, 210, 230))
    draw.rectangle([150, 50, 760, 76],
                   fill=(52, 56, 72))
    for i, r in enumerate(req["beats"]):
        x0 = 150 + 610 * r["start_s"] / total
        x1 = 150 + 610 * r["end_s"] / total
        draw.rectangle(
            [x0, 53, max(x1, x0 + 2), 73],
            fill=colours[i % len(colours)])
        if x1 - x0 > 45:
            draw.text((x0 + 3, 56), r["id"][:10],
                      fill=(20, 20, 28))
    draw.text((30, 95), "detail",
              fill=(200, 210, 230))
    draw.rectangle([150, 90, 760, 116],
                   fill=(52, 56, 72))
    if req["detail"]:
        x0 = 150 + 610 * req["detail"]["start_s"] \
            / total
        x1 = 150 + 610 * req["detail"]["end_s"] \
            / total
        draw.rectangle([x0, 93, max(x1, x0 + 2), 113],
                       fill=(220, 120, 140))
        draw.text((x0 + 3, 96),
                  req["detail"]["source_id"][:12],
                  fill=(20, 20, 28))
    draw.text((30, 135), "captions",
              fill=(200, 210, 230))
    draw.rectangle([150, 130, 760, 156],
                   fill=(52, 56, 72))
    for r in req["captions"]:
        x0 = 150 + 610 * r["start_s"] / total
        x1 = 150 + 610 * r["end_s"] / total
        draw.rectangle([x0, 133, max(x1, x0 + 2), 153],
                       fill=(233, 196, 106))
    st = req["stats"]
    draw.text((30, 190),
              "sources %d primary %d beats %d "
              "claims %d sourced %.0f%%"
              % (st["sources"], st["primary_sources"],
                 st["beats"], st["claims"],
                 100 * st["sourced_share"]),
              fill=(180, 240, 200))
    draw.text((30, 220),
              "frames %d captions %.0f%% "
              "detail %.1fs"
              % (req["frames"],
                 100 * st["caption_coverage"],
                 st["detail_window_s"]),
              fill=(180, 240, 200))
    draw.text((30, 250),
              "exports %s"
              % ",".join("%s:%s" % (r["id"],
                                    r["kind"])
                         for r in req["exports"]),
              fill=(200, 210, 230))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def truedoc_svg_text(title, question, sources,
                     **kwargs):
    """أشرطة ضربات وتعليقات وتفصيلة SVG."""
    req = truedoc_compile(title, question,
                          sources, **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    for i, (items, colour) in enumerate((
            (req["beats"], "#35a58c"),
            (req["captions"], "#e9c46a"))):
        y = 40 + i * 50
        out.append(
            '<rect x="150" y="%d" width="610" '
            'height="30" fill="#343848"/>' % y)
        for r in items:
            x = 150 + 610 * r["start_s"] / total
            w = max(610 * (r["end_s"] - r["start_s"])
                    / total, 2)
            label = r.get("id") or r["text"][:12]
            out.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="24" fill="%s"/>'
                % (x, y + 3, w, colour))
            out.append(
                '<text x="%.1f" y="%d" fill="#f0f0f5" '
                'font-size="11">%s</text>'
                % (x + 3, y + 18, label))
    if req["detail"]:
        x = 150 + 610 * req["detail"]["start_s"] \
            / total
        w = max(610 * (req["detail"]["end_s"]
                       - req["detail"]["start_s"])
                / total, 2)
        out.append(
            '<rect x="%.1f" y="143" width="%.1f" '
            'height="24" fill="#dc788c"/>' % (x, w))
    st = req["stats"]
    out.append(
        '<text x="30" y="220" fill="#b4f0c8" '
        'font-size="13">truedoc %s: %d sources, '
        '%d beats, %d claims, captions '
        '%.0f%%</text>'
        % (req["title"], st["sources"],
           st["beats"], st["claims"],
           100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def truedoc_chapters_text(title, question, sources,
                          **kwargs):
    req = truedoc_compile(title, question,
                          sources, **kwargs)
    lines = ["# truedoc chapters: %s"
             % req["title"]]
    for r in req["beats"]:
        lines.append("%.3f %s %s"
                     % (r["start_s"], r["id"],
                        r["role"]))
    return "\n".join(lines) + "\n"


def truedoc_manifest_text(title, question, sources,
                          **kwargs):
    req = truedoc_compile(title, question,
                          sources, **kwargs)
    st = req["stats"]
    lines = ["truedoc manifest: %s" % req["title"],
             "question: %s" % req["question"],
             "sources: %d primary: %d beats: %d "
             "claims: %d"
             % (st["sources"], st["primary_sources"],
                st["beats"], st["claims"]),
             "sha256: %s" % req["sha256"]]
    for r in req["sources"]:
        lines.append("source %s %s %s %s"
                     % (r["id"], r["kind"],
                        r["hash"], r["rights"]))
    for r in req["exports"]:
        lines.append("export %s %s %s"
                     % (r["id"], r["kind"],
                        r["hash"]))
    return "\n".join(lines) + "\n"


def truedoc_export_json_text(title, question,
                             sources, **kwargs):
    req = truedoc_compile(title, question,
                          sources, **kwargs)
    return json.dumps(req, indent=2,
                      sort_keys=True) + "\n"


def truedoc_export_csv_text(title, question,
                            sources, **kwargs):
    req = truedoc_compile(title, question,
                          sources, **kwargs)
    lines = ["id,kind,hash,contents"]
    for r in req["exports"]:
        lines.append("%s,%s,%s,%s"
                     % (r["id"], r["kind"],
                        r["hash"],
                        "|".join(r["contents"])))
    return "\n".join(lines) + "\n"


def _truedoc_kwargs(d):
    return {"duration_s": d.get("duration_s"),
            "fps": d.get("fps", 24),
            "detail": d.get("detail"),
            "beats": d.get("beats"),
            "claims": d.get("claims"),
            "credits": d.get("credits"),
            "review": d.get("review"),
            "exports": d.get("exports"),
            "captions": d.get("captions"),
            "probes": d.get("probes")}


def _truedoc_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("truedoc-board-undeclared", "error",
            "documentary name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("truedoc-licence", "error",
            "licence %r is not contract-only "
            "(EH-bitcoin/true-story-video, MIT; "
            "primary-source documentary contract; "
            "house pattern contract-only, host "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = truedoc_compile(
            d.get("title"), d.get("question"),
            d.get("sources"), **_truedoc_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("truedoc-invalid-input", "error", str(exc),
            "declare a documentary contract the "
            "compiler can hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"sources": st["sources"],
                 "primary_sources":
                     st["primary_sources"],
                 "beats": st["beats"],
                 "claims": st["claims"],
                 "sourced_share":
                     st["sourced_share"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_sources"] or st["no_beats"]
             or st["no_claims"],
             "truedoc-empty",
             "sources, beats and claims must "
             "be declared",
             "declare sources, beats and "
             "claims", "sources"),
            (st["bad_format"], "truedoc-format",
             "declared format %s is not sane"
             % (st["bad_format"],),
             "fps 24|25|30|60, positive duration",
             "declared"),
            (st["bad_question"], "truedoc-question",
             "opening question missing or not "
             "a question",
             "open with a question ending ?",
             "declared"),
            (st["bad_sources"]
             or st["duplicate_sources"]
             or st["rights_missing"]
             or st["no_primary"],
             "truedoc-sources",
             "bad source %s (kind, locator, "
             "hash or credit), duplicate %s, "
             "reuse rights missing %s, or no "
             "primary/archive source %s"
             % (st["bad_sources"],
                st["duplicate_sources"],
                st["rights_missing"],
                st["no_primary"]),
             "primary-first sources with "
             "locator, hash, rights and credit",
             "sources"),
            (st["bad_detail"], "truedoc-detail",
             "inspectable detail problem %s "
             "(unknown source, no description, "
             "outside the piece, or box outside "
             "the frame)" % (st["bad_detail"],),
             "bind the detail to a known source "
             "inside the piece and frame",
             "detail"),
            (st["bad_beats"]
             or st["duplicate_beats"]
             or st["tiling"]
             or not st["question_first"]
             or not st["answer_after_detail"]
             or st["uncredited"],
             "truedoc-beats",
             "bad beat %s, duplicate %s, "
             "tiling gap %s, question not "
             "first %s, no answer after the "
             "detail %s, or uncredited source %s"
             % (st["bad_beats"],
                st["duplicate_beats"],
                st["tiling"],
                not st["question_first"],
                not st["answer_after_detail"],
                st["uncredited"]),
             "tile the piece question-first, "
             "answer after the detail, credit "
             "every used source", "beats"),
            (st["bad_claims"]
             or st["unsourced_claims"]
             or st["duplicate_claims"],
             "truedoc-claims",
             "bad claim %s (unknown beat or "
             "source), unsourced claim %s, or "
             "duplicate claim %s"
             % (st["bad_claims"],
                st["unsourced_claims"],
                st["duplicate_claims"]),
             "source every claim to a known "
             "source on a known beat", "claims"),
            (st["bad_review"] or st["bad_exports"]
             or st["missing_exports"],
             "truedoc-review",
             "review contract mismatch %s "
             "(frames, size, caption cues or "
             "SRT hash), bad export %s, or "
             "delivery missing %s"
             % (st["bad_review"],
                st["bad_exports"],
                st["missing_exports"]),
             "match frames/size/cues to the "
             "piece; ship hashed MP4 plus an "
             "editable pack", "review"),
            (st["big_chunks"],
             "truedoc-caption-chunk",
             "caption chunk over 6 words/42 "
             "chars: %s" % (st["big_chunks"],),
             "chunk captions for reading",
             "totals"),
            (st["probe_unknown"],
             "truedoc-unknown-probe",
             "probe time outside the piece: %s"
             % (st["probe_unknown"],),
             "probe inside the piece", "totals"),
            (st["probe_mismatches"],
             "truedoc-probe-mismatch",
             "probe beat/source differs: %s"
             % (st["probe_mismatches"],),
             "fix beats or the probe; state "
             "is deterministic", "totals"),
            (st["timeline_outside"],
             "truedoc-timeline-outside",
             "caption outside the %.3fs piece: %s"
             % (proof["duration_s"],
                st["timeline_outside"][:8]),
             "keep captions inside the piece",
             "totals"),
            (st["caption_coverage"] < 0.5,
             "truedoc-caption-coverage",
             "captions cover only %.0f%% of "
             "the piece"
             % (100 * st["caption_coverage"],),
             "caption at least half the piece",
             "totals"),
        ]
        for hit, code, message, fix, stage in checks:
            if hit:
                add(code, "error", message, fix, stage)
        warnings = [
            (st["short_detail"],
             "truedoc-short-detail",
             "inspectable detail window under "
             "2s: %.3fs" % st["detail_window_s"],
             "hold the detail at least 2s so "
             "the viewer can check it", "detail"),
            (st["unlabelled"], "truedoc-unlabelled",
             "unlabelled source %s"
             % (st["unlabelled"],),
             "label every source", "sources"),
            (st["unused_sources"],
             "truedoc-unused-source",
             "source(s) never used: %s"
             % (st["unused_sources"],),
             "use every declared source or "
             "drop it", "sources"),
            (st["fast_captions"],
             "truedoc-fast-caption",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "totals"),
        ]
        for hit, code, message, fix, stage in warnings:
            if hit:
                add(code, "warning", message, fix, stage)
        if complete:
            if rendered != proof:
                add("truedoc-rendered-mismatch",
                    "error",
                    "rendered truedoc compile "
                    "differs from truedoc_compile "
                    "output",
                    "ship truedoc_compile(...) "
                    "verbatim", "totals")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in TRUEDOC_STATUSES:
        add("truedoc-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("truedoc-output-failed", "error",
            "truedoc marked failed",
            "recompile the documentary; do not ship",
            "declared")
    return findings, complete, verified, facts


def _truedoc_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'truedoc', raw, accepted, errors_first=True)


def _truedoc_evaluate(d):
    return _gate_evaluate(_truedoc_raw_findings,
                          _truedoc_apply_accepted, d)


def _truedoc_normalise(d):
    return _gate_normalise(
        d, 'truedoc',
        ('board', 'licence', 'title',
         'question', 'sources'),
        _truedoc_kwargs)


def truedoc_plan(d):
    """تخطّط بوابة truedoc. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "question", "sources", "duration_s", "fps",
    "detail", "beats", "claims", "credits",
    "review", "exports", "captions", "probes",
    "rendered": <truedoc_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("truedoc", _truedoc_normalise,
                      _truedoc_evaluate, d)


def truedoc_check(plan):
    """تتحقق من قاموس :func:`truedoc_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("truedoc", "a",
                       _truedoc_evaluate,
                       truedoc_coverage, plan)


def truedoc_report(plan):
    """نتيجة البوابة + عدّات لكل كود لفيلم واحد."""
    return _gate_report(truedoc_check, truedoc_text,
                        plan)


truedoc_text = _gate_text_fn("truedoc",
    truedoc_check, doc='ملخص سطر واحد + سطر لكل نتيجة.')


def truedoc_coverage():
    """ضمانات truedoc السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد الوثائقي بالمصادر الأولية المعلن بنفسها
    (سؤال افتتاحي، مصادر بحقوق إعادة استخدام،
    تفصيلة قابلة للفحص، ضربات مبلطة، ادعاءات
    موثقة، عقد مراجعة، MP4 وحزمة قابلة للتحرير،
    تعليقات)؛ مضيف true-story-video (MIT، عقد
    فقط) ووكيله ومراجع FFmpeg يبقون خارجًا."""
    return _gate_coverage(
        TRUEDOC_GUARANTEES,
        [('declared', 'covered',
          'opening question, contract-only licence'),
         ('sources', 'covered',
          'primary-first, reuse rights, credit'),
         ('detail', 'covered',
          'inspectable detail in frame box'),
         ('beats', 'covered',
          'tiling beats, credited sources'),
         ('claims', 'covered',
          'every claim sourced'),
         ('review', 'covered',
          'frames/size/cues/SRT, MP4 plus pack'),
         ('totals', 'covered',
          'captions, probes, hashed state')])


def _handler(payload):
    """حكم film.truedoc على حزمة معلنة.

    بحمولة فيها title وquestion وsources بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("truedoc needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("question") is None \
                or bundle.get("sources") is None:
            raise ValueError(
                "truedoc needs rendered, or "
                "title+question+sources")
        bundle["rendered"] = truedoc_compile(
            bundle["title"], bundle["question"],
            bundle["sources"],
            **_truedoc_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = truedoc_report(truedoc_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد الوثائقي بالمصادر الأولية: سؤال "
        "افتتاحي ينتهي بعلامة استفهام، ومصادر "
        "أولية أولًا بحقوق إعادة استخدام وائتمان، "
        "وتفصيلة واحدة قابلة للفحص في صندوق إطار "
        "مُطبّع، وضربات تبلط القطعة تفتح بالسؤال "
        "ويلي الجواب التفصيلة، وادعاءات موثقة "
        "بمصادر معروفة، وعقد مراجعة يطابق "
        "الإطارات والمقاس وإشارات التعليق وبصمة "
        "SRT، وتسليم MP4 وحزمة قابلة للتحرير، "
        "ومجسات ضربة ومصدر عند زمن تتحقق ضد "
        "المحسوب، وورقة PNG وأشرطة SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(truedoc primary source documentary "
        "opening question inspectable detail "
        "sourced claims reuse rights review "
        "contract editable pack captions probes "
        "ship auditable true-story-video)",
        "board{name}, licence, title, question, "
        "sources, duration_s?, fps?, detail?, "
        "beats?, claims?, credits?, review?, "
        "exports?, captions?, probes?, "
        "rendered? | title+question+sources, "
        "accepted?"),
}
