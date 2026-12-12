"""بوابة عقد عقدة التحرير والمعاينة والدليل
(film.leasecut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``leasecut`` في القلم الحي: خط زمني معلن
بمقاطع تبلط القطعة بلا فجوات على مسارات معروفة،
وعقدة تحرير واحدة نشطة في أي لحظة (إنسان أو
وكيل) لا تتداخل نوافذها، وتولّي صريح يسمّي من
أخذ العقدة ومتى ويبدأ عقدة الخلف عند تلك اللحظة،
والعقد المنتهية تعلن أن تاريخها غير متاح بينما
الحالية وحدها تدّعيه، ومقترحات مُصدَّرة فقط كل
منها تحت العقدة النشطة وقتها ويمس مقاطع موجودة،
والإصدارات المثبتة تزيد واحدًا واحدًا من الإصدار
الابتدائي فلا قاعدة قديمة ولا تثبيت بلا اعتماد
ولا مرفوض يُثبَّت، ومعاينة أمر قبل التثبيت لكل
مقترح معتمد أو مثبت تسمّي مقاطعه المتأثرة بالضبط
وبصمتها تُعاد حسابها، ودليل إطار مُصيَّر ناجح
داخل المدى المتأثر وببصمة صورة قبل أي تثبيت،
وتصدير MP4 مبصوم بمعدل القطعة وتحقق إطاراته
تساوي المدة × المعدل وبصمته تطابق، وتعليقات
محدودة القطع تغطي نصف القطعة على الأقل،
ومجسّات {t_s, expect_clip, expect_lease_holder}
تُتحقق ضد الحالة المحسوبة، وحالة أي زمن حتمية
ومُجزّأة. نموذج frankShan001/CutVoke مدروس منها
(MIT كما دوّنها القلم في سجل الاكتشاف؛ عقد فقط،
المضيف خارجًا) — لا محرر ولا مضيف ولا وكيل ولا
كود ولا نص مضمّن، ولا يُدّعى أن المضيف أو وكيله
شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث leasecut وCutVoke في white_rose لم يجد
شيئًا): ``film.coedit`` سجل عمليات ومسرد أفعال
مشترك، و``film.tackdiff`` مراجعة فروق تعديل
الوكيل، و``film.editrun`` دفتر تشغيلات التحرير؛
لا شيء قبلها جمّع عقدة تحرير واحدة نشطة مع تولٍّ
ومقترحات مُصدَّرة مربوطة بمعاينات أوامر مبصومة
ودليل إطارات مُصيَّرة قبل التثبيت في بوابة واحدة.

- :func:`leasecut_compile` تجميع العقد.
- :func:`leasecut_at` حالة القطعة عند زمن.
- :func:`leasecut_preview_hash` بصمة معاينة أمر.
- :func:`leasecut_export_json_text` تصدير JSON.
- :func:`leasecut_export_csv_text` تصدير CSV.
- :func:`leasecut_png_bytes` ورقة مقاطع PNG.
- :func:`leasecut_svg_text` أشرطة مقاطع SVG.
- :func:`leasecut_chapters_text` فصول المقاطع.
- :func:`leasecut_manifest_text` بيان المقترحات.
- البوابة ``leasecut_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, clips, leases, proposals, previews,
  evidence, exports, verification, captions,
  probes, duration_s, fps, initial_version,
  current_version, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف frankShan001/CutVoke (MIT كما
دوّنها القلم، عقد فقط) ومحرره ووكيله يبقون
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

CAPABILITY = "film.leasecut"

LEASECUT_GUARANTEES = (
    ("declared", "editing-lease title and "
     "contract-only licence are declared; a "
     "claimed non-contract licence blocks"),
    ("timeline", "clips tile the piece without "
     "gaps: unique ids on video/audio/subtitle/"
     "adjustment tracks, ordered non-overlapping "
     "spans"),
    ("leases", "one active editing lease at a "
     "time: unique ids, human/agent holder, "
     "non-overlapping windows; a takeover names "
     "who took over and when, the successor "
     "starts there, edits under a superseded "
     "lease are invalid, superseded leases say "
     "history_available false and only the "
     "current lease may claim history"),
    ("proposals", "versioned proposals only, "
     "each under the lease active at its time, "
     "of a known kind over clips that exist; "
     "committed versions step by one from the "
     "initial version, a stale base_version "
     "blocks, rejected proposals never commit "
     "and commits were approved first"),
    ("preview", "a command preview precedes "
     "commit: every approved or committed "
     "proposal has a preview naming exactly its "
     "affected clips, its hash recomputing via "
     "leasecut_preview_hash"),
    ("evidence", "rendered-frame evidence "
     "precedes commit: every committed proposal "
     "has passing frame evidence inside its "
     "affected range with an image hash; a "
     "failing verdict blocks the commit"),
    ("ship", "hashed mp4 export at fps, "
     "verification frames equal duration times "
     "fps with matching hash; bounded captions "
     "cover at least half the piece; probes "
     "{t_s, expect_clip, expect_lease_holder} "
     "verify state, leasecut_at deterministic "
     "and hashed, out-of-range refused; report, "
     "sheet, SVG, manifest and export JSON/CSV "
     "compiled deterministically and hashed"),
)
LEASECUT_STATUSES = ("completed", "failed")
LEASECUT_MAX_ITEMS = 65536
LEASECUT_TRACK_KINDS = ("video", "audio",
                        "subtitle", "adjustment")
LEASECUT_HOLDER_KINDS = ("human", "agent")
LEASECUT_PROPOSAL_KINDS = ("trim", "cut", "move",
                           "caption", "grade",
                           "audio")
LEASECUT_PROPOSAL_STATUSES = ("proposed",
                              "approved",
                              "rejected",
                              "committed")


def _leasecut_num(value, what):
    what = "leasecut " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def leasecut_preview_hash(proposal_id, kind,
                          affected_clip_ids,
                          base_version):
    """بصمة معاينة أمر حتمية (أول 16 حرفًا سداسيًا)."""
    payload = "|".join((
        str(proposal_id), str(kind),
        ",".join(sorted(
            str(c) for c in affected_clip_ids or [])),
        str(base_version)))
    return hashlib.sha256(
        payload.encode()).hexdigest()[:16]


def _leasecut_state(req, t_s):
    """حالة محسوبة عند ``t_s``: إطار ومقطع نشط
    ومساره والعقدة وحاملها ونوعه وتعليق؛ مُجزّأة
    وحتمية."""
    clip = None
    for row in req["clips"]:
        if row["start_s"] <= t_s < row["end_s"]:
            clip = row
            break
    lease = None
    for row in req["leases"]:
        if row["acquired_s"] <= t_s < row["expires_s"]:
            lease = row
            break
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            caption = row["text"]
            break
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "clip": clip["id"] if clip else None,
             "track": clip["track"] if clip else None,
             "lease": lease["id"] if lease else None,
             "lease_holder": lease["holder"]
             if lease else None,
             "holder_kind": lease["holder_kind"]
             if lease else None,
             "caption": caption}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def leasecut_compile(title, clips, leases,
                     proposals=None, previews=None,
                     evidence=None, exports=None,
                     verification=None, captions=None,
                     probes=None, duration_s=None,
                     fps=24, initial_version=1,
                     current_version=None):
    """تجمّع عقد عقدة تحرير: مقاطع مبلطة، وعقدة
    واحدة نشطة مع توليات، ومقترحات مُصدَّرة،
    ومعاينات أوامر مبصومة، ودليل إطارات مُصيَّرة،
    وتصدير MP4 وتحقق وتعليقات ومجسّات. ترجع
    مجاميع مقاسة وقوائم صفوف سيئة وبصمة محتوى.
    ترفع ValueError على أشكال مشوّهة؛ الانتهاكات
    الدلالية تهبط في ``stats``."""
    if not str(title or "").strip():
        raise ValueError("leasecut title required")
    fps = _leasecut_num(fps, "fps")
    if fps <= 0:
        raise ValueError(
            "leasecut fps must be positive")
    for name, value in (("clips", clips),
                        ("leases", leases),
                        ("proposals", proposals),
                        ("previews", previews),
                        ("evidence", evidence),
                        ("exports", exports),
                        ("captions", captions),
                        ("probes", probes)):
        if value is not None and not isinstance(
                value, list):
            raise ValueError(
                "leasecut %s must be a list" % name)
        if isinstance(value, list) and len(
                value) > LEASECUT_MAX_ITEMS:
            raise ValueError(
                "leasecut %s too large" % name)
    clip_rows = []
    bad_clips = []
    duplicate_clips = []
    unlabelled = []
    seen = set()
    for row in clips or []:
        try:
            start = _leasecut_num(
                row.get("start_s"), "clip start_s")
            end = _leasecut_num(
                row.get("end_s"), "clip end_s")
        except Exception:
            bad_clips.append(
                str(row.get("id"))
                if isinstance(row, dict) else repr(row))
            continue
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or row.get("track") \
                not in LEASECUT_TRACK_KINDS \
                or end <= start or start < 0:
            bad_clips.append(
                str(row.get("id"))
                if isinstance(row, dict) else repr(row))
            continue
        if row["id"] in seen:
            duplicate_clips.append(row["id"])
            continue
        seen.add(row["id"])
        if not str(row.get("label") or "").strip():
            unlabelled.append(row["id"])
        clip_rows.append({
            "id": row["id"], "track": row["track"],
            "start_s": start, "end_s": end,
            "label": str(row.get("label") or "")})
    clip_rows.sort(key=lambda r: r["start_s"])
    if duration_s is not None:
        duration = _leasecut_num(duration_s,
                                 "duration_s")
    else:
        duration = max((r["end_s"]
                        for r in clip_rows),
                       default=0.0)
    if duration <= 0:
        raise ValueError(
            "leasecut duration_s must be positive")
    tiling = []
    cursor_s = 0.0
    for row in clip_rows:
        if abs(row["start_s"] - cursor_s) > 1e-6:
            tiling.append(row["id"])
        cursor_s = row["end_s"]
    if clip_rows and abs(cursor_s - duration) > 1e-6:
        tiling.append("end")
    lease_rows = []
    bad_leases = []
    duplicate_leases = []
    seen = set()
    for row in leases or []:
        try:
            acquired = _leasecut_num(
                row.get("acquired_s"),
                "lease acquired_s")
            expires = _leasecut_num(
                row.get("expires_s"),
                "lease expires_s")
            taken_at = _leasecut_num(
                row.get("taken_over_at_s"),
                "lease taken_over_at_s") \
                if row.get("taken_over_at_s") \
                is not None else None
        except Exception:
            bad_leases.append(
                str(row.get("id"))
                if isinstance(row, dict) else repr(row))
            continue
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or not str(row.get("holder")
                           or "").strip() \
                or row.get("holder_kind") \
                not in LEASECUT_HOLDER_KINDS \
                or expires <= acquired or acquired < 0:
            bad_leases.append(
                str(row.get("id"))
                if isinstance(row, dict) else repr(row))
            continue
        if row["id"] in seen:
            duplicate_leases.append(row["id"])
            continue
        seen.add(row["id"])
        lease_rows.append({
            "id": row["id"], "holder": row["holder"],
            "holder_kind": row["holder_kind"],
            "acquired_s": acquired,
            "expires_s": expires,
            "taken_over_by": str(
                row.get("taken_over_by") or ""),
            "taken_over_at_s": taken_at,
            "history_available":
                row.get("history_available")})
    lease_rows.sort(key=lambda r: r["acquired_s"])
    lease_overlap = []
    bad_takeovers = []
    bad_history = []
    takeovers = 0
    for i, row in enumerate(lease_rows):
        if i and row["acquired_s"] \
                < lease_rows[i - 1]["expires_s"] - 1e-6:
            lease_overlap.append(row["id"])
        if row["taken_over_by"] \
                or row["taken_over_at_s"] is not None:
            takeovers += 1
            successor = lease_rows[i + 1] \
                if i + 1 < len(lease_rows) else None
            if not row["taken_over_by"] \
                    or row["taken_over_at_s"] is None \
                    or abs(row["taken_over_at_s"]
                           - row["expires_s"]) > 1e-6 \
                    or successor is None \
                    or successor["holder"] \
                    != row["taken_over_by"] \
                    or abs(successor["acquired_s"]
                           - row["taken_over_at_s"]) \
                    > 1e-6:
                bad_takeovers.append(row["id"])
        current = i == len(lease_rows) - 1
        if current \
                and row["history_available"] is not True:
            bad_history.append(row["id"])
        if not current \
                and row["history_available"] is not False:
            bad_history.append(row["id"])
    if not lease_rows:
        bad_leases.append("leases")
    clip_by_id = {r["id"]: r for r in clip_rows}
    lease_by_id = {r["id"]: r for r in lease_rows}
    proposal_rows = []
    bad_proposals = []
    duplicate_proposals = []
    bad_proposal_lease = []
    bad_commits = []
    seen = set()
    for row in proposals or []:
        try:
            at_s = _leasecut_num(row.get("at_s"),
                                 "proposal at_s")
        except Exception:
            bad_proposals.append(
                str(row.get("id"))
                if isinstance(row, dict) else repr(row))
            continue
        affected = list(
            row.get("affected_clip_ids") or []) \
            if isinstance(row, dict) else []
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or row.get("kind") \
                not in LEASECUT_PROPOSAL_KINDS \
                or row.get("status") \
                not in LEASECUT_PROPOSAL_STATUSES \
                or not isinstance(
                    row.get("base_version"), int) \
                or isinstance(
                    row.get("base_version"), bool) \
                or not affected \
                or any(c not in clip_by_id
                       for c in affected):
            bad_proposals.append(
                str(row.get("id"))
                if isinstance(row, dict) else repr(row))
            continue
        if row["id"] in seen:
            duplicate_proposals.append(row["id"])
            continue
        seen.add(row["id"])
        lease = lease_by_id.get(row.get("lease_id"))
        if lease is None or not lease["acquired_s"] \
                <= at_s < lease["expires_s"]:
            bad_proposal_lease.append(row["id"])
        if row["status"] == "committed" \
                and not row.get("approved"):
            bad_commits.append(row["id"])
        if row["status"] == "rejected" \
                and row.get("version") is not None:
            bad_commits.append(row["id"])
        proposal_rows.append({
            "id": row["id"],
            "lease_id": row.get("lease_id"),
            "kind": row["kind"],
            "status": row["status"], "at_s": at_s,
            "base_version": row["base_version"],
            "version": row.get("version"),
            "approved": bool(row.get("approved")),
            "affected_clip_ids": affected})
    running = initial_version \
        if isinstance(initial_version, int) \
        and not isinstance(initial_version, bool) \
        else 1
    bad_versions = []
    stale_proposals = []
    for row in proposal_rows:
        if row["status"] == "committed":
            if row["base_version"] != running \
                    or row["version"] != running + 1:
                bad_versions.append(row["id"])
            running = row["version"] \
                if isinstance(row["version"], int) \
                else running + 1
    for row in proposal_rows:
        if row["status"] == "approved" \
                and row["base_version"] != running:
            stale_proposals.append(row["id"])
        if row["status"] == "proposed" \
                and row["base_version"] > running:
            bad_versions.append(row["id"])
    if current_version is not None \
            and current_version != running:
        bad_versions.append("current_version")
    proposal_by_id = {r["id"]: r
                      for r in proposal_rows}
    preview_rows = []
    bad_previews = []
    previewed = set()
    for row in previews or []:
        prop = proposal_by_id.get(
            row.get("proposal_id")) \
            if isinstance(row, dict) else None
        affected = list(
            row.get("affected_clip_ids") or []) \
            if isinstance(row, dict) else []
        if prop is None \
                or sorted(affected) \
                != sorted(prop["affected_clip_ids"]) \
                or any(c not in clip_by_id
                       for c in affected) \
                or row.get("hash") \
                != leasecut_preview_hash(
                    prop["id"], prop["kind"], affected,
                    prop["base_version"]):
            bad_previews.append(
                str(row.get("proposal_id"))
                if isinstance(row, dict) else repr(row))
            continue
        previewed.add(prop["id"])
        preview_rows.append({
            "proposal_id": prop["id"],
            "affected_clip_ids": affected,
            "hash": row["hash"],
            "summary": str(row.get("summary") or "")})
    missing_preview = [
        r["id"] for r in proposal_rows
        if r["status"] in ("approved", "committed")
        and r["id"] not in previewed]
    evidence_rows = []
    bad_evidence = []
    evidenced = set()
    for row in evidence or []:
        prop = proposal_by_id.get(
            row.get("proposal_id")) \
            if isinstance(row, dict) else None
        try:
            frame_t = _leasecut_num(
                row.get("frame_t_s"),
                "evidence frame_t_s")
        except Exception:
            bad_evidence.append(
                str(row.get("proposal_id"))
                if isinstance(row, dict) else repr(row))
            continue
        inside = prop is not None and any(
            clip_by_id[c]["start_s"] <= frame_t
            < clip_by_id[c]["end_s"]
            for c in prop["affected_clip_ids"])
        if prop is None or not inside \
                or not str(row.get("image_hash")
                           or "").strip() \
                or row.get("verdict") \
                not in ("pass", "fail") \
                or (prop["status"] == "committed"
                    and row["verdict"] != "pass"):
            bad_evidence.append(
                str(row.get("proposal_id")))
            continue
        if row["verdict"] == "pass":
            evidenced.add(prop["id"])
        evidence_rows.append({
            "proposal_id": prop["id"],
            "frame_t_s": frame_t,
            "image_hash": row["image_hash"],
            "verdict": row["verdict"]})
    missing_evidence = [
        r["id"] for r in proposal_rows
        if r["status"] == "committed"
        and r["id"] not in evidenced]
    frames = int(round(duration * fps))
    export_rows = []
    bad_exports = []
    for row in exports or []:
        if not isinstance(row, dict) \
                or row.get("kind") != "mp4" \
                or not str(row.get("hash")
                           or "").strip() \
                or row.get("fps") != fps:
            bad_exports.append(
                str(row.get("kind"))
                if isinstance(row, dict) else repr(row))
            continue
        export_rows.append({"kind": "mp4",
                            "hash": row["hash"],
                            "fps": row["fps"]})
    mp4 = export_rows[0] if export_rows else None
    bad_verification = []
    if not isinstance(verification, dict) \
            or not verification.get("verified") \
            or verification.get("frames") != frames \
            or mp4 is None \
            or verification.get("hash") != mp4["hash"]:
        bad_verification.append("verification")
    caption_rows = []
    big_chunks = []
    fast_captions = []
    timeline_outside = []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            timeline_outside.append(repr(row))
            continue
        try:
            start = _leasecut_num(
                row.get("start_s"), "caption start_s")
            end = _leasecut_num(
                row.get("end_s"), "caption end_s")
        except Exception:
            timeline_outside.append(str(row.get("text")))
            continue
        text = str(row.get("text") or "")
        if end <= start or start < 0 \
                or end > duration or not text.strip():
            timeline_outside.append(text[:24])
            continue
        if len(text) > 42:
            big_chunks.append(text[:24])
        if len(text.split()) \
                / max(end - start, 1e-9) > 4:
            fast_captions.append(text[:24])
        covered += end - start
        caption_rows.append({"start_s": start,
                             "end_s": end,
                             "text": text})
    coverage = min(covered / duration, 1.0) \
        if duration else 0.0
    probe_rows = []
    probe_unknown = []
    probe_mismatches = []
    for row in probes or []:
        if not isinstance(row, dict):
            probe_unknown.append(repr(row))
            continue
        try:
            t_s = _leasecut_num(row.get("t_s"),
                                "probe t_s")
        except Exception:
            probe_unknown.append(str(row.get("t_s")))
            continue
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(str(t_s))
            continue
        state = _leasecut_state(
            {"clips": clip_rows, "leases": lease_rows,
             "captions": caption_rows, "fps": fps}, t_s)
        passed = (row.get("expect_clip") is None
                  or row["expect_clip"]
                  == state["clip"]) and \
            (row.get("expect_lease_holder") is None
             or row["expect_lease_holder"]
             == state["lease_holder"])
        if not passed:
            probe_mismatches.append([
                t_s, row.get("expect_clip"),
                state["clip"],
                row.get("expect_lease_holder"),
                state["lease_holder"]])
        probe_rows.append({
            "t_s": t_s,
            "expect_clip": row.get("expect_clip"),
            "expect_lease_holder":
                row.get("expect_lease_holder"),
            "clip": state["clip"],
            "lease_holder": state["lease_holder"],
            "passed": passed})
    by_status = {k: 0
                 for k in LEASECUT_PROPOSAL_STATUSES}
    for row in proposal_rows:
        by_status[row["status"]] += 1
    stats = {
        "clips": len(clip_rows),
        "tracks": sorted({r["track"]
                          for r in clip_rows}),
        "leases": len(lease_rows),
        "takeovers": takeovers,
        "current_lease": lease_rows[-1]["id"]
        if lease_rows else None,
        "current_holder": lease_rows[-1]["holder"]
        if lease_rows else None,
        "proposals": len(proposal_rows),
        "proposals_by_status": by_status,
        "previews": len(preview_rows),
        "evidence": len(evidence_rows),
        "initial_version": initial_version,
        "current_version": running,
        "exports": len(export_rows),
        "caption_coverage": coverage,
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "bad_clips": bad_clips,
        "duplicate_clips": duplicate_clips,
        "tiling": tiling,
        "bad_leases": bad_leases,
        "duplicate_leases": duplicate_leases,
        "lease_overlap": lease_overlap,
        "bad_takeovers": bad_takeovers,
        "bad_history": bad_history,
        "bad_proposals": bad_proposals,
        "duplicate_proposals": duplicate_proposals,
        "bad_proposal_lease": bad_proposal_lease,
        "bad_commits": bad_commits,
        "bad_versions": bad_versions,
        "stale_proposals": stale_proposals,
        "bad_previews": bad_previews,
        "missing_preview": missing_preview,
        "bad_evidence": bad_evidence,
        "missing_evidence": missing_evidence,
        "bad_exports": bad_exports,
        "missing_mp4": mp4 is None,
        "bad_verification": bad_verification,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "timeline_outside": timeline_outside,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatches,
        "unlabelled": unlabelled}
    stats["ship_ready"] = not any((
        bad_clips, duplicate_clips, tiling,
        bad_leases, duplicate_leases, lease_overlap,
        bad_takeovers, bad_history, bad_proposals,
        duplicate_proposals, bad_proposal_lease,
        bad_commits, bad_versions, stale_proposals,
        bad_previews, missing_preview, bad_evidence,
        missing_evidence, bad_exports,
        stats["missing_mp4"], bad_verification,
        big_chunks, timeline_outside, probe_unknown,
        probe_mismatches, coverage < 0.5))
    req = {"title": str(title).strip(),
           "clips": clip_rows, "leases": lease_rows,
           "proposals": proposal_rows,
           "previews": preview_rows,
           "evidence": evidence_rows,
           "exports": export_rows,
           "verification": verification
           if isinstance(verification, dict) else None,
           "captions": caption_rows,
           "probes": probe_rows,
           "duration_s": duration, "fps": fps,
           "frames": frames, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req


def leasecut_at(title, clips, leases, t_s, **kwargs):
    """حالة عند ``t_s``؛ خارج المدى يُرفض."""
    req = leasecut_compile(title, clips, leases,
                           **kwargs)
    t_s = _leasecut_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "leasecut t_s %r outside the piece"
            % (t_s,))
    return _leasecut_state(req, t_s)


def leasecut_png_bytes(title, clips, leases,
                       **kwargs):
    """ورقة مقاطع وعقود وتعليقات بايتات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = leasecut_compile(title, clips, leases,
                           **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16), "leasecut %s"
              % req["title"][:52],
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106),
               (120, 160, 230), (220, 120, 140)]
    rows = (("clips",
             [(r["start_s"], r["end_s"], r["id"])
              for r in req["clips"]], 50),
            ("leases",
             [(r["acquired_s"], r["expires_s"],
               r["holder"]) for r in req["leases"]],
             100),
            ("captions",
             [(r["start_s"], r["end_s"], r["text"])
              for r in req["captions"]], 150))
    for label, items, y in rows:
        draw.text((30, y + 5), label,
                  fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26],
                       fill=(52, 56, 72))
        for i, (start, end, name) in enumerate(items):
            x0 = 150 + 610 * start / total
            x1 = 150 + 610 * end / total
            draw.rectangle(
                [x0, y + 3, max(x1, x0 + 2), y + 23],
                fill=colours[i % len(colours)])
            if x1 - x0 > 45:
                draw.text((x0 + 3, y + 6),
                          str(name)[:12],
                          fill=(20, 20, 28))
    st = req["stats"]
    draw.text((30, 220),
              "clips %d leases %d takeovers %d "
              "proposals %d committed %d"
              % (st["clips"], st["leases"],
                 st["takeovers"], st["proposals"],
                 st["proposals_by_status"]
                 ["committed"]),
              fill=(180, 240, 200))
    draw.text((30, 250),
              "previews %d evidence %d version %s "
              "frames %d captions %.0f%%"
              % (st["previews"], st["evidence"],
                 st["current_version"], req["frames"],
                 100 * st["caption_coverage"]),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def leasecut_svg_text(title, clips, leases, **kwargs):
    """أشرطة مقاطع وعقود وتعليقات SVG."""
    req = leasecut_compile(title, clips, leases,
                           **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    rows = (([(r["start_s"], r["end_s"], r["id"])
              for r in req["clips"]], "#35a58c"),
            ([(r["acquired_s"], r["expires_s"],
               r["holder"]) for r in req["leases"]],
             "#78a0e6"),
            ([(r["start_s"], r["end_s"],
               r["text"][:12])
              for r in req["captions"]], "#e9c46a"))
    for i, (items, colour) in enumerate(rows):
        y = 40 + i * 50
        out.append(
            '<rect x="150" y="%d" width="610" '
            'height="30" fill="#343848"/>' % y)
        for start, end, name in items:
            x = 150 + 610 * start / total
            w = max(610 * (end - start) / total, 2)
            out.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="24" fill="%s"/>'
                % (x, y + 3, w, colour))
            out.append(
                '<text x="%.1f" y="%d" fill="#f0f0f5" '
                'font-size="11">%s</text>'
                % (x + 3, y + 18, name))
    st = req["stats"]
    out.append(
        '<text x="30" y="220" fill="#b4f0c8" '
        'font-size="13">leasecut %s: %d leases, '
        '%d takeovers, %d committed, captions '
        '%.0f%%</text>'
        % (req["title"], st["leases"],
           st["takeovers"],
           st["proposals_by_status"]["committed"],
           100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def leasecut_chapters_text(title, clips, leases,
                           **kwargs):
    req = leasecut_compile(title, clips, leases,
                           **kwargs)
    lines = ["# leasecut chapters: %s" % req["title"]]
    for row in req["clips"]:
        lines.append("%.3f %s %s %s"
                     % (row["start_s"], row["id"],
                        row["track"], row["label"]))
    return "\n".join(lines) + "\n"


def leasecut_manifest_text(title, clips, leases,
                           **kwargs):
    req = leasecut_compile(title, clips, leases,
                           **kwargs)
    st = req["stats"]
    lines = ["leasecut manifest: %s" % req["title"],
             "clips: %d leases: %d takeovers: %d "
             "proposals: %d committed: %d"
             % (st["clips"], st["leases"],
                st["takeovers"], st["proposals"],
                st["proposals_by_status"]
                ["committed"]),
             "previews: %d evidence: %d version: %s "
             "holder: %s"
             % (st["previews"], st["evidence"],
                st["current_version"],
                st["current_holder"]),
             "sha256: %s" % req["sha256"]]
    for row in req["proposals"]:
        lines.append(
            "proposal %s %s %s base %s version %s"
            % (row["id"], row["kind"], row["status"],
               row["base_version"], row["version"]))
    for row in req["exports"]:
        lines.append("export %s %s"
                     % (row["kind"], row["hash"]))
    return "\n".join(lines) + "\n"


def leasecut_export_json_text(title, clips, leases,
                              **kwargs):
    req = leasecut_compile(title, clips, leases,
                           **kwargs)
    return json.dumps(req, indent=2,
                      sort_keys=True) + "\n"


def leasecut_export_csv_text(title, clips, leases,
                             **kwargs):
    req = leasecut_compile(title, clips, leases,
                           **kwargs)
    lines = ["id,kind,status,base_version,version,"
             "lease_id"]
    for row in req["proposals"]:
        lines.append("%s,%s,%s,%s,%s,%s"
                     % (row["id"], row["kind"],
                        row["status"],
                        row["base_version"],
                        row["version"],
                        row["lease_id"]))
    return "\n".join(lines) + "\n"


def _leasecut_kwargs(d):
    return {"proposals": d.get("proposals"),
            "previews": d.get("previews"),
            "evidence": d.get("evidence"),
            "exports": d.get("exports"),
            "verification": d.get("verification"),
            "captions": d.get("captions"),
            "probes": d.get("probes"),
            "duration_s": d.get("duration_s"),
            "fps": d.get("fps", 24),
            "initial_version":
                d.get("initial_version", 1),
            "current_version":
                d.get("current_version")}


def _leasecut_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("leasecut-board-undeclared", "error",
            "editing lease name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("leasecut-licence", "error",
            "licence %r is not contract-only "
            "(frankShan001/CutVoke, MIT verified in "
            "discovery log; editing-lease contract; "
            "house pattern contract-only, host "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = leasecut_compile(
            d.get("title"), d.get("clips"),
            d.get("leases"), **_leasecut_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("leasecut-invalid-input", "error", str(exc),
            "declare an editing lease the compiler "
            "can hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"clips": st["clips"],
                 "leases": st["leases"],
                 "takeovers": st["takeovers"],
                 "current_holder":
                     st["current_holder"],
                 "proposals": st["proposals"],
                 "proposals_by_status":
                     st["proposals_by_status"],
                 "previews": st["previews"],
                 "evidence": st["evidence"],
                 "current_version":
                     st["current_version"],
                 "frames": proof["frames"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "ship_ready": st["ship_ready"]}
        checks = [
            ("leasecut-bad-clip",
             st["bad_clips"] or st["duplicate_clips"],
             "bad/duplicate clips %s"
             % (st["bad_clips"]
                + st["duplicate_clips"],),
             "unique clips on known tracks",
             "timeline"),
            ("leasecut-tiling", st["tiling"],
             "clips do not tile: %s" % (st["tiling"],),
             "tile the piece without gaps",
             "timeline"),
            ("leasecut-bad-lease",
             st["bad_leases"]
             or st["duplicate_leases"],
             "bad/duplicate leases %s"
             % (st["bad_leases"]
                + st["duplicate_leases"],),
             "unique leases, human/agent holder, "
             "valid window", "leases"),
            ("leasecut-lease-overlap",
             st["lease_overlap"],
             "overlapping active leases %s"
             % (st["lease_overlap"],),
             "exactly one active lease at a time",
             "leases"),
            ("leasecut-bad-takeover",
             st["bad_takeovers"],
             "bad takeovers %s"
             % (st["bad_takeovers"],),
             "name taken_over_by and time; "
             "successor starts there", "leases"),
            ("leasecut-bad-history", st["bad_history"],
             "history availability wrong for "
             "leases %s" % (st["bad_history"],),
             "superseded leases report history "
             "unavailable; only current claims it",
             "leases"),
            ("leasecut-bad-proposal",
             st["bad_proposals"]
             or st["duplicate_proposals"],
             "bad/duplicate proposals %s"
             % (st["bad_proposals"]
                + st["duplicate_proposals"],),
             "known kind/status, affected clips "
             "exist", "proposals"),
            ("leasecut-stale-lease",
             st["bad_proposal_lease"],
             "proposals under a lease not active "
             "at their time %s"
             % (st["bad_proposal_lease"],),
             "propose only under the active lease",
             "proposals"),
            ("leasecut-bad-commit", st["bad_commits"],
             "unapproved commits or rejected "
             "proposals with a version %s"
             % (st["bad_commits"],),
             "approve before commit; rejected "
             "never commits", "proposals"),
            ("leasecut-bad-version",
             st["bad_versions"],
             "version sequence breaks at %s"
             % (st["bad_versions"],),
             "committed versions increase by one",
             "proposals"),
            ("leasecut-stale-proposal",
             st["stale_proposals"],
             "approved proposals on a stale "
             "base_version %s"
             % (st["stale_proposals"],),
             "rebase approved proposals on the "
             "current version", "proposals"),
            ("leasecut-bad-preview",
             st["bad_previews"],
             "previews with wrong clips or hash %s"
             % (st["bad_previews"],),
             "preview exactly the affected clips; "
             "hash recomputes", "preview"),
            ("leasecut-missing-preview",
             st["missing_preview"],
             "approved/committed proposals without "
             "a command preview %s"
             % (st["missing_preview"],),
             "preview every command before commit",
             "preview"),
            ("leasecut-bad-evidence",
             st["bad_evidence"],
             "frame evidence outside the affected "
             "range, unhashed or failing %s"
             % (st["bad_evidence"],),
             "passing rendered-frame evidence "
             "inside the affected range", "evidence"),
            ("leasecut-missing-evidence",
             st["missing_evidence"],
             "committed proposals without passing "
             "frame evidence %s"
             % (st["missing_evidence"],),
             "render frame evidence before commit",
             "evidence"),
            ("leasecut-bad-export", st["bad_exports"],
             "bad exports %s" % (st["bad_exports"],),
             "hashed mp4 at fps", "ship"),
            ("leasecut-missing-mp4",
             st["missing_mp4"], "no mp4 export",
             "export the rendered mp4", "ship"),
            ("leasecut-unverified",
             st["bad_verification"],
             "verification not frames/hash matched",
             "verify frames and hash before "
             "shipping", "ship"),
            ("leasecut-big-caption", st["big_chunks"],
             "caption chunks over 42 chars %s"
             % (st["big_chunks"],),
             "bound caption chunks", "ship"),
            ("leasecut-caption-outside",
             st["timeline_outside"],
             "captions outside the piece %s"
             % (st["timeline_outside"],),
             "keep captions inside the piece",
             "ship"),
            ("leasecut-probe-unknown",
             st["probe_unknown"],
             "probes outside the piece %s"
             % (st["probe_unknown"],),
             "probe inside the piece", "ship"),
            ("leasecut-probe-mismatch",
             st["probe_mismatches"],
             "probe mismatches %s"
             % (st["probe_mismatches"],),
             "fix the timeline or the probe",
             "ship"),
        ]
        for code, bad, message, fix, stage in checks:
            if bad:
                add(code, "error", message, fix, stage)
        if st["caption_coverage"] < 0.5:
            add("leasecut-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "piece"
                % (100 * st["caption_coverage"],),
                "caption at least half the piece",
                "ship")
        if st["unlabelled"]:
            add("leasecut-unlabelled", "warning",
                "clips without a label %s"
                % (st["unlabelled"],),
                "label every clip", "timeline")
        if st["fast_captions"]:
            add("leasecut-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "ship")
        if complete:
            if rendered != proof:
                add("leasecut-rendered-mismatch",
                    "error",
                    "rendered leasecut compile "
                    "differs from leasecut_compile "
                    "output",
                    "ship leasecut_compile(...) "
                    "verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in LEASECUT_STATUSES:
        add("leasecut-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("leasecut-output-failed", "error",
            "leasecut marked failed",
            "recompile the editing lease; do not "
            "ship", "declared")
    return findings, complete, verified, facts


def _leasecut_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "leasecut", raw, accepted, errors_first=True)


def _leasecut_evaluate(d):
    return _gate_evaluate(_leasecut_raw_findings,
                          _leasecut_apply_accepted, d)


def _leasecut_normalise(d):
    return _gate_normalise(
        d, "leasecut",
        ("board", "licence", "title", "clips",
         "leases"),
        _leasecut_kwargs)


def leasecut_plan(d):
    """تخطّط بوابة leasecut. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "clips", "leases", "proposals", "previews",
    "evidence", "exports", "verification",
    "captions", "probes", "duration_s", "fps",
    "initial_version", "current_version",
    "rendered": <leasecut_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("leasecut",
                      _leasecut_normalise,
                      _leasecut_evaluate, d)


def leasecut_check(plan):
    """تتحقق من قاموس :func:`leasecut_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("leasecut", "a",
                       _leasecut_evaluate,
                       leasecut_coverage, plan)


def leasecut_report(plan):
    """نتيجة البوابة + عدّات لكل كود لقطعة واحدة."""
    return _gate_report(leasecut_check, leasecut_text,
                        plan)


leasecut_text = _gate_text_fn("leasecut", leasecut_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def leasecut_coverage():
    """ضمانات leasecut السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد عقدة التحرير المعلن بنفسها (مقاطع مبلطة،
    عقدة واحدة نشطة مع توليات، مقترحات مُصدَّرة،
    معاينات أوامر مبصومة، دليل إطارات مُصيَّرة،
    تحقق MP4، تعليقات)؛ محرر CutVoke ومضيفه
    (MIT كما دوّنها القلم، عقد فقط) ووكيله يبقون
    خارجًا."""
    return _gate_coverage(
        LEASECUT_GUARANTEES,
        [("declared", "covered",
          "contract-only licence declared"),
         ("timeline", "covered",
          "clips tile the piece on known tracks"),
         ("leases", "covered",
          "one active lease, takeovers, history "
          "flags"),
         ("proposals", "covered",
          "versioned proposals under the active "
          "lease"),
         ("preview", "covered",
          "hashed command preview before commit"),
         ("evidence", "covered",
          "passing rendered-frame evidence"),
         ("ship", "covered",
          "mp4 verification, captions, probes, "
          "hashed state")])


def _handler(payload):
    """حكم film.leasecut على حزمة معلنة.

    بحمولة فيها title وclips وleases بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "leasecut needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("clips") is None \
                or bundle.get("leases") is None:
            raise ValueError(
                "leasecut needs rendered, or "
                "title+clips+leases")
        bundle["rendered"] = leasecut_compile(
            bundle["title"], bundle["clips"],
            bundle["leases"],
            **_leasecut_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = leasecut_report(leasecut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد عقدة التحرير والمعاينة والدليل: "
        "مقاطع تبلط القطعة على مسارات معروفة، "
        "وعقدة تحرير واحدة نشطة في أي لحظة بين "
        "إنسان ووكيل مع تولٍّ صريح يسمّي من أخذها "
        "ومتى وتاريخ غير متاح للعقود المنتهية، "
        "ومقترحات مُصدَّرة تحت العقدة النشطة "
        "تزيد إصداراتها المثبتة واحدًا واحدًا بلا "
        "قاعدة قديمة ولا تثبيت بلا اعتماد، "
        "ومعاينة أمر مبصومة قبل التثبيت تسمّي "
        "المقاطع المتأثرة بالضبط، ودليل إطار "
        "مُصيَّر ناجح داخل المدى المتأثر قبل "
        "التثبيت، وتصدير MP4 مبصوم وتحقق إطارات "
        "وبصمة، ومجسات مقطع وحامل عقدة عند زمن "
        "تتحقق ضد المحسوب، وورقة PNG وأشرطة SVG "
        "وفصول وبيان وتصدير JSON وCSV قبل الشحن "
        "(leasecut editing lease takeover "
        "versioned proposals command preview "
        "rendered frame evidence approval commit "
        "captions probes ship auditable CutVoke)",
        "board{name}, licence, title, clips, "
        "leases, proposals?, previews?, evidence?, "
        "exports?, verification?, captions?, "
        "probes?, duration_s?, fps?, "
        "initial_version?, current_version?, "
        "rendered? | title+clips+leases, "
        "accepted?"),
}
