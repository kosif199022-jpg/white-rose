"""بوابة عقد جسر FCPXML والدفتر المبصوم
(film.fcpbridge).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``fcpbridge`` في القلم الحي: مقاطع بزمن
كسري دقيق ``num/den s`` تُقرأ بالكسور وتبلط
القطعة بلا فجوات ومحاذاة للإطارات عند معدلها،
ومستند مصدر داخل جذر صندوق رمل ببصمة وإصدار
FCPXML معروف ومحلّل آمن و``private_api`` كاذبة
صراحة (لا إضافة ولا ترقيع ولا واجهات خاصة)،
ودفتر كتابات كلها قابلة للتراجع بتسلسل يزيد
واحدًا واحدًا وبصمة متوقعة تساوي ناتجة الكتابة
السابقة (الأولى تساوي بصمة المصدر، فملف تغيّر
تحت النموذج يُرفض) ومسارات داخل الصندوق،
وتوليد بعرض سعر ثم تأكيد تحت سقف لكل نداء
(المقتبس تحت السقف، والتأكيد قبل الاستعمال،
والفعلي تحت المقتبس)، وشريط معاينة بإطارات
داخل القطعة وحكم ناجح ومراجع مسمّى قبل
التسليم (التسليم يرفض قصًّا غير مراجع)،
وتصدير MP4 وFCPXML مبصومان وتحقق إطاراته
تساوي المدة × المعدل وبصمته تطابق، وتعليقات
محدودة القطع تغطي نصف القطعة على الأقل،
ومجسّات {t_s, expect_clip, expect_role}
تُتحقق ضد الحالة المحسوبة، وحالة أي زمن حتمية
ومُجزّأة. نموذج DareDev256/fcp-mcp-server
مدروس منها (MIT موثقة ببحث ويب 2026-12-12 كما
دوّنها القلم؛ عقد فقط، المضيف خارجًا) — لا
محرر Final Cut Pro ولا مضيف MCP ولا وكيل ولا
كود ولا نص مضمّن، ولا يُدّعى أن المضيف أو
وكيله شُغّلا أو أن ملف FCPXML حقيقي قُرئ أو
كُتب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث fcpbridge وfcp-mcp-server في
white_rose لم يجد شيئًا): ``film.txedit`` تحرير
نص مفرّغ وتصدير FCPXML/xmeml، و``film.coedit``
سجل أفعال وعمليات مشترك، و``film.mockedit``
جلسة MCP تجريبية، و``film.leasecut`` عقدة
تحرير بمقترحات؛ لا شيء قبلها جمّع زمنًا كسريًا
دقيقًا لمقاطع FCPXML مع سلسلة حارس بصمة متوقعة
فوق كتابات مدفترنة قابلة للتراجع ورفض تسليم
غير المراجع وسقف عرض-تأكيد التوليد وإعلانات
الصندوق/لا-واجهة-خاصة في بوابة واحدة.

- :func:`fcpbridge_compile` تجميع العقد.
- :func:`fcpbridge_at` حالة القطعة عند زمن.
- :func:`fcpbridge_export_json_text` تصدير JSON.
- :func:`fcpbridge_export_csv_text` تصدير CSV.
- :func:`fcpbridge_png_bytes` ورقة مقاطع PNG.
- :func:`fcpbridge_svg_text` أشرطة مقاطع SVG.
- :func:`fcpbridge_chapters_text` فصول المقاطع.
- :func:`fcpbridge_manifest_text` بيان الكتابات.
- البوابة ``fcpbridge_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, clips, writes, source, quotes, review,
  exports, verification, captions, probes,
  duration_s, fps, sandbox_root, per_call_cap,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف DareDev256/fcp-mcp-server (MIT
كما دوّنها القلم، عقد فقط) ومحرره ووكيله
وقراءة/كتابة FCPXML الحقيقية يبقون خارجًا؛
البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json
import re
from fractions import Fraction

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

CAPABILITY = "film.fcpbridge"

FCPBRIDGE_GUARANTEES = (
    ("declared", "title and contract-only "
     "licence are declared; a claimed "
     "non-contract licence blocks"),
    ("timeline", "clips tile the piece without "
     "gaps: unique ids, declared role, exact "
     "rational start/duration as 'num/den s' "
     "strings parsed with fractions and "
     "frame-aligned at fps"),
    ("source", "source document declared inside "
     "the sandbox root with a sha256, a known "
     "FCPXML version, a defused/safe parser and "
     "private_api false; no plugin, no patch, "
     "no private APIs"),
    ("journal", "every write journaled and "
     "undoable: seq increases by one, op kind "
     "known, expected_sha256 equals the "
     "previous write's resulting sha256 (the "
     "first equals the source sha256, so a file "
     "changed under the model refuses), "
     "resulting sha256 present, write path "
     "inside the sandbox"),
    ("generation", "generation is "
     "quote-then-confirm under a per-call cap: "
     "quoted cost at or under the cap, "
     "confirmed before use, actual cost at or "
     "under the quote"),
    ("review", "preview filmstrip frames "
     "sampled inside the piece with a passing "
     "verdict before deliver; deliver refuses "
     "an unreviewed cut"),
    ("ship", "hashed mp4 and fcpxml exports at "
     "fps and verification frames equal "
     "duration times fps with matching hash; "
     "bounded captions cover at least half the "
     "piece; probes {t_s, expect_clip, "
     "expect_role} verify state, fcpbridge_at "
     "deterministic and hashed, out-of-range "
     "refused; report, sheet, SVG, manifest and "
     "export JSON/CSV compiled "
     "deterministically and hashed"),
)
FCPBRIDGE_STATUSES = ("completed", "failed")
FCPBRIDGE_MAX_ITEMS = 65536
FCPBRIDGE_ROLES = ("video", "dialogue", "music",
                   "effects", "titles")
FCPBRIDGE_OP_KINDS = ("trim", "split", "silence",
                      "marker", "role",
                      "transcript", "keyframe",
                      "insert", "delete",
                      "export")
FCPBRIDGE_FCPXML_VERSIONS = ("1.9", "1.10",
                             "1.11", "1.12",
                             "1.13")
FCPBRIDGE_PARSERS = ("defusedxml", "defused",
                     "safe")

_RATIONAL_RE = re.compile(
    r"\s*(\d+)\s*/\s*(\d+)\s*s\s*")
_SHA_RE = re.compile(r"[0-9a-f]{64}")


def _fcpbridge_num(value, what):
    what = "fcpbridge " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def _rational(value):
    """زمن كسري دقيق ``num/den s`` إلى Fraction."""
    match = _RATIONAL_RE.fullmatch(str(value or ""))
    if not match or int(match.group(2)) == 0:
        return None
    return Fraction(int(match.group(1)),
                    int(match.group(2)))


def _is_sha(value):
    return bool(_SHA_RE.fullmatch(str(value or "")))


def _in_sandbox(path, root):
    path = str(path or "")
    root = str(root or "").rstrip("/")
    return bool(root) and ".." not in path.split("/") \
        and (path == root
             or path.startswith(root + "/"))


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _fcpbridge_state(req, t_s):
    """حالة محسوبة عند ``t_s``: إطار ومقطع نشط
    ودوره وعدد الكتابات وبصمة رأس الدفتر وتعليق؛
    مُجزّأة وحتمية."""
    clip = None
    for row in req["clips"]:
        if row["start_s"] <= t_s < row["end_s"]:
            clip = row
            break
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            caption = row["text"]
            break
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "clip": clip["id"] if clip else None,
             "role": clip["role"] if clip else None,
             "writes": len(req["writes"]),
             "head_sha256":
                 req["writes"][-1]["resulting_sha256"]
                 if req["writes"] else None,
             "caption": caption}
    state["sha256"] = _digest(state)
    return state


def _check_lists(named):
    for name, value in named:
        if value is not None and not isinstance(
                value, list):
            raise ValueError(
                "fcpbridge %s must be a list" % name)
        if isinstance(value, list) and len(
                value) > FCPBRIDGE_MAX_ITEMS:
            raise ValueError(
                "fcpbridge %s too large" % name)


def _parse_clips(clips, fps):
    rows, bad, duplicate, unlabelled = [], [], [], []
    bad_rational, unaligned, seen = [], [], set()
    for row in clips or []:
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or row.get("role") not in FCPBRIDGE_ROLES:
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        start = _rational(row.get("start"))
        span = _rational(row.get("duration"))
        if start is None or span is None or span <= 0:
            bad_rational.append(row["id"])
            continue
        if (start * int(fps)).denominator != 1 \
                or (span * int(fps)).denominator != 1:
            unaligned.append(row["id"])
            continue
        if row["id"] in seen:
            duplicate.append(row["id"])
            continue
        seen.add(row["id"])
        if not str(row.get("label") or "").strip():
            unlabelled.append(row["id"])
        rows.append({
            "id": row["id"], "role": row["role"],
            "start": "%d/%d s" % (start.numerator,
                                  start.denominator),
            "duration": "%d/%d s" % (span.numerator,
                                     span.denominator),
            "start_s": float(start),
            "end_s": float(start + span),
            "label": str(row.get("label") or "")})
    rows.sort(key=lambda r: r["start_s"])
    return (rows, bad, duplicate, unlabelled,
            bad_rational, unaligned)


def _tiling(rows, duration):
    gaps, cursor = [], 0.0
    for row in rows:
        if abs(row["start_s"] - cursor) > 1e-6:
            gaps.append(row["id"])
        cursor = row["end_s"]
    if rows and abs(cursor - duration) > 1e-6:
        gaps.append("end")
    return gaps


def _parse_source(source, root):
    bad = []
    if not isinstance(source, dict):
        return None, ["source"]
    if not _in_sandbox(source.get("path"), root):
        bad.append("path-outside-sandbox")
    if not _is_sha(source.get("sha256")):
        bad.append("sha256")
    if str(source.get("fcpxml_version") or "") \
            not in FCPBRIDGE_FCPXML_VERSIONS:
        bad.append("fcpxml_version")
    if str(source.get("parser") or "").lower() \
            not in FCPBRIDGE_PARSERS:
        bad.append("parser")
    if source.get("private_api") is not False:
        bad.append("private_api")
    row = {"path": str(source.get("path") or ""),
           "sandbox_root": str(root or ""),
           "sha256": str(source.get("sha256") or ""),
           "fcpxml_version":
               str(source.get("fcpxml_version") or ""),
           "parser": str(source.get("parser") or ""),
           "private_api": source.get("private_api")}
    return row, bad


def _parse_writes(writes, root, source_row):
    rows, bad, chain = [], [], []
    not_undoable, unsandboxed, bad_seq = [], [], []
    for row in writes or []:
        if not isinstance(row, dict) \
                or not isinstance(row.get("seq"), int) \
                or isinstance(row.get("seq"), bool) \
                or row.get("op") not in FCPBRIDGE_OP_KINDS \
                or not _is_sha(row.get("expected_sha256")) \
                or not _is_sha(row.get("resulting_sha256")):
            bad.append(str(row.get("seq"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if row.get("undoable") is not True:
            not_undoable.append(row["seq"])
        if not _in_sandbox(row.get("path"), root):
            unsandboxed.append(row["seq"])
        rows.append({
            "seq": row["seq"], "op": row["op"],
            "path": str(row.get("path") or ""),
            "expected_sha256": row["expected_sha256"],
            "resulting_sha256": row["resulting_sha256"],
            "undoable": row.get("undoable") is True})
    rows.sort(key=lambda r: r["seq"])
    if not rows:
        bad.append("writes")
    expected = source_row["sha256"] if source_row else None
    for index, row in enumerate(rows):
        if row["seq"] != index + 1:
            bad_seq.append(row["seq"])
        if expected is not None \
                and row["expected_sha256"] != expected:
            chain.append(row["seq"])
        if row["resulting_sha256"] \
                == row["expected_sha256"]:
            chain.append(row["seq"])
        expected = row["resulting_sha256"]
    return (rows, bad, chain, not_undoable,
            unsandboxed, bad_seq)


def _parse_quotes(quotes, cap):
    rows, bad, over_cap = [], [], []
    unconfirmed, over_actual, seen = [], [], set()
    for row in quotes or []:
        try:
            quoted = _fcpbridge_num(
                row.get("quoted_cost"),
                "quote quoted_cost")
            actual = _fcpbridge_num(
                row.get("actual_cost"),
                "quote actual_cost") \
                if row.get("actual_cost") is not None \
                else None
        except Exception:
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        if not isinstance(row, dict) \
                or not str(row.get("id") or "").strip() \
                or quoted < 0 \
                or (actual is not None and actual < 0) \
                or row["id"] in seen:
            bad.append(str(row.get("id"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        seen.add(row["id"])
        if cap is None or quoted > cap:
            over_cap.append(row["id"])
        if row.get("used") \
                and row.get("confirmed") is not True:
            unconfirmed.append(row["id"])
        if actual is not None and actual > quoted:
            over_actual.append(row["id"])
        rows.append({
            "id": row["id"], "quoted_cost": quoted,
            "actual_cost": actual,
            "confirmed": row.get("confirmed") is True,
            "used": bool(row.get("used"))})
    return rows, bad, over_cap, unconfirmed, over_actual


def _parse_review(review, duration):
    if not isinstance(review, dict):
        return None, ["review"]
    bad = []
    sampled = review.get("filmstrip_frames")
    sampled_ok = isinstance(sampled, list) \
        and sampled and all(
            isinstance(t, (int, float))
            and not isinstance(t, bool)
            and 0 <= t < duration for t in sampled)
    if not sampled_ok:
        bad.append("filmstrip_frames")
    if review.get("verdict") != "pass":
        bad.append("verdict")
    if not str(review.get("reviewer") or "").strip():
        bad.append("reviewer")
    row = {"filmstrip_frames":
               list(sampled)
               if isinstance(sampled, list) else [],
           "verdict": str(review.get("verdict") or ""),
           "reviewer": str(review.get("reviewer") or "")}
    return row, bad


def _parse_exports(exports, fps):
    rows, bad = [], []
    for row in exports or []:
        if not isinstance(row, dict) \
                or row.get("kind") not in ("mp4", "fcpxml") \
                or not str(row.get("hash") or "").strip() \
                or (row.get("kind") == "mp4"
                    and row.get("fps") != fps):
            bad.append(str(row.get("kind"))
                       if isinstance(row, dict)
                       else repr(row))
            continue
        rows.append({"kind": row["kind"],
                     "hash": row["hash"],
                     "fps": row.get("fps")})
    return rows, bad


def _parse_captions(captions, duration):
    rows, big, fast, outside = [], [], [], []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            outside.append(repr(row))
            continue
        try:
            start = _fcpbridge_num(row.get("start_s"),
                                   "caption start_s")
            end = _fcpbridge_num(row.get("end_s"),
                                 "caption end_s")
        except Exception:
            outside.append(str(row.get("text")))
            continue
        text = str(row.get("text") or "")
        if end <= start or start < 0 \
                or end > duration or not text.strip():
            outside.append(text[:24])
            continue
        if len(text) > 42:
            big.append(text[:24])
        if len(text.split()) / max(end - start, 1e-9) > 4:
            fast.append(text[:24])
        covered += end - start
        rows.append({"start_s": start, "end_s": end,
                     "text": text})
    coverage = min(covered / duration, 1.0) \
        if duration else 0.0
    return rows, big, fast, outside, coverage


def _parse_probes(probes, clip_rows, write_rows,
                  caption_rows, fps, duration):
    rows, unknown, mismatches = [], [], []
    for row in probes or []:
        if not isinstance(row, dict):
            unknown.append(repr(row))
            continue
        try:
            t_s = _fcpbridge_num(row.get("t_s"),
                                 "probe t_s")
        except Exception:
            unknown.append(str(row.get("t_s")))
            continue
        if t_s < 0 or t_s >= duration:
            unknown.append(str(t_s))
            continue
        state = _fcpbridge_state(
            {"clips": clip_rows, "writes": write_rows,
             "captions": caption_rows, "fps": fps}, t_s)
        passed = (row.get("expect_clip") is None
                  or row["expect_clip"] == state["clip"]) \
            and (row.get("expect_role") is None
                 or row["expect_role"] == state["role"])
        if not passed:
            mismatches.append(
                [t_s, row.get("expect_clip"),
                 state["clip"], row.get("expect_role"),
                 state["role"]])
        rows.append({"t_s": t_s,
                     "expect_clip": row.get("expect_clip"),
                     "expect_role": row.get("expect_role"),
                     "clip": state["clip"],
                     "role": state["role"],
                     "passed": passed})
    return rows, unknown, mismatches


def fcpbridge_compile(title, clips, writes,
                      source=None, quotes=None,
                      review=None, exports=None,
                      verification=None,
                      captions=None, probes=None,
                      duration_s=None, fps=24,
                      sandbox_root=None,
                      per_call_cap=None):
    """تجمّع عقد جسر FCPXML: مقاطع كسرية مبلطة،
    ومستند مصدر داخل صندوق، ودفتر كتابات قابلة
    للتراجع بسلسلة بصمات، وتوليد بعرض-تأكيد تحت
    سقف، ومراجعة شريط معاينة قبل التسليم،
    وتصدير MP4/FCPXML وتحقق وتعليقات ومجسّات.
    ترجع مجاميع مقاسة وقوائم صفوف سيئة وبصمة
    محتوى. ترفع ValueError على أشكال مشوّهة؛
    الانتهاكات الدلالية تهبط في ``stats``."""
    if not str(title or "").strip():
        raise ValueError("fcpbridge title required")
    fps = _fcpbridge_num(fps, "fps")
    if fps <= 0:
        raise ValueError(
            "fcpbridge fps must be positive")
    _check_lists((("clips", clips),
                  ("writes", writes),
                  ("quotes", quotes),
                  ("exports", exports),
                  ("captions", captions),
                  ("probes", probes)))
    (clip_rows, bad_clips, duplicate_clips,
     unlabelled, bad_rational,
     unaligned) = _parse_clips(clips, fps)
    duration = max([r["end_s"] for r in clip_rows],
                   default=0.0)
    if duration <= 0:
        raise ValueError(
            "fcpbridge duration_s must be positive")
    bad_duration = []
    if duration_s is not None and abs(
            _fcpbridge_num(duration_s, "duration_s")
            - duration) > 1e-6:
        bad_duration.append("duration_s")
    tiling = _tiling(clip_rows, duration)
    root = sandbox_root or (
        source.get("sandbox_root")
        if isinstance(source, dict) else None)
    source_row, bad_source = _parse_source(source, root)
    (write_rows, bad_writes, bad_chain,
     not_undoable, unsandboxed_writes,
     bad_seq) = _parse_writes(writes, root, source_row)
    cap = _fcpbridge_num(per_call_cap, "per_call_cap") \
        if per_call_cap is not None else None
    (quote_rows, bad_quotes, over_cap, unconfirmed,
     over_actual) = _parse_quotes(quotes, cap)
    review_row, bad_review = _parse_review(
        review, duration)
    frames = int(round(duration * fps))
    export_rows, bad_exports = _parse_exports(
        exports, fps)
    mp4 = next((r for r in export_rows
                if r["kind"] == "mp4"), None)
    fcpxml = next((r for r in export_rows
                   if r["kind"] == "fcpxml"), None)
    unreviewed_deliver = bool(export_rows and bad_review)
    bad_verification = []
    if not isinstance(verification, dict) \
            or not verification.get("verified") \
            or verification.get("frames") != frames \
            or mp4 is None \
            or verification.get("hash") != mp4["hash"]:
        bad_verification.append("verification")
    (caption_rows, big_chunks, fast_captions,
     timeline_outside,
     coverage) = _parse_captions(captions, duration)
    (probe_rows, probe_unknown,
     probe_mismatches) = _parse_probes(
        probes, clip_rows, write_rows, caption_rows,
        fps, duration)
    by_op = {}
    for row in write_rows:
        by_op[row["op"]] = by_op.get(row["op"], 0) + 1
    stats = {
        "clips": len(clip_rows),
        "roles": sorted({r["role"] for r in clip_rows}),
        "writes": len(write_rows),
        "writes_by_op": by_op,
        "head_sha256":
            write_rows[-1]["resulting_sha256"]
            if write_rows else None,
        "quotes": len(quote_rows),
        "quoted_total": round(sum(
            r["quoted_cost"] for r in quote_rows), 6),
        "actual_total": round(sum(
            r["actual_cost"] or 0 for r in quote_rows), 6),
        "per_call_cap": cap,
        "filmstrip_frames":
            len(review_row["filmstrip_frames"])
            if review_row else 0,
        "exports": len(export_rows),
        "caption_coverage": coverage,
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "bad_clips": bad_clips,
        "duplicate_clips": duplicate_clips,
        "bad_rational": bad_rational,
        "unaligned": unaligned,
        "tiling": tiling,
        "bad_duration": bad_duration,
        "bad_source": bad_source,
        "bad_writes": bad_writes,
        "bad_seq": bad_seq,
        "bad_chain": bad_chain,
        "not_undoable": not_undoable,
        "unsandboxed_writes": unsandboxed_writes,
        "bad_quotes": bad_quotes,
        "over_cap": over_cap,
        "unconfirmed": unconfirmed,
        "over_actual": over_actual,
        "bad_review": bad_review,
        "unreviewed_deliver": unreviewed_deliver,
        "bad_exports": bad_exports,
        "missing_mp4": mp4 is None,
        "missing_fcpxml": fcpxml is None,
        "bad_verification": bad_verification,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "timeline_outside": timeline_outside,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatches,
        "unlabelled": unlabelled}
    stats["ship_ready"] = not any((
        bad_clips, duplicate_clips, bad_rational,
        unaligned, tiling, bad_duration, bad_source,
        bad_writes, bad_seq, bad_chain, not_undoable,
        unsandboxed_writes, bad_quotes, over_cap,
        unconfirmed, over_actual, bad_review,
        unreviewed_deliver, bad_exports,
        stats["missing_mp4"], stats["missing_fcpxml"],
        bad_verification, big_chunks, timeline_outside,
        probe_unknown, probe_mismatches,
        coverage < 0.5))
    req = {"title": str(title).strip(),
           "clips": clip_rows,
           "source": source_row,
           "writes": write_rows,
           "quotes": quote_rows,
           "review": review_row,
           "exports": export_rows,
           "verification": verification
           if isinstance(verification, dict) else None,
           "captions": caption_rows,
           "probes": probe_rows,
           "duration_s": duration, "fps": fps,
           "frames": frames, "stats": stats}
    req["sha256"] = _digest(req)
    return req


def fcpbridge_at(title, clips, writes, t_s, **kwargs):
    """حالة عند ``t_s``؛ خارج المدى يُرفض."""
    req = fcpbridge_compile(title, clips, writes,
                            **kwargs)
    t_s = _fcpbridge_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "fcpbridge t_s %r outside the piece"
            % (t_s,))
    return _fcpbridge_state(req, t_s)


def fcpbridge_png_bytes(title, clips, writes,
                        **kwargs):
    """ورقة مقاطع وكتابات وتعليقات بايتات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = fcpbridge_compile(title, clips, writes,
                            **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16), "fcpbridge %s"
              % req["title"][:52],
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106),
               (120, 160, 230), (220, 120, 140)]
    rows = (("clips",
             [(r["start_s"], r["end_s"], r["id"])
              for r in req["clips"]], 50),
            ("writes",
             [(total * i / max(len(req["writes"]), 1),
               total * (i + 1)
               / max(len(req["writes"]), 1),
               "%d %s" % (r["seq"], r["op"]))
              for i, r in enumerate(req["writes"])],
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
              "clips %d writes %d quotes %d "
              "filmstrip %d exports %d"
              % (st["clips"], st["writes"],
                 st["quotes"], st["filmstrip_frames"],
                 st["exports"]),
              fill=(180, 240, 200))
    draw.text((30, 250),
              "quoted %.2f actual %.2f cap %s "
              "frames %d captions %.0f%%"
              % (st["quoted_total"], st["actual_total"],
                 st["per_call_cap"], req["frames"],
                 100 * st["caption_coverage"]),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def fcpbridge_svg_text(title, clips, writes, **kwargs):
    """أشرطة مقاطع وتعليقات SVG."""
    req = fcpbridge_compile(title, clips, writes,
                            **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    rows = (([(r["start_s"], r["end_s"], r["id"])
              for r in req["clips"]], "#35a58c"),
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
        'font-size="13">fcpbridge %s: %d writes, '
        '%d quotes, filmstrip %d, captions '
        '%.0f%%</text>'
        % (req["title"], st["writes"], st["quotes"],
           st["filmstrip_frames"],
           100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def fcpbridge_chapters_text(title, clips, writes,
                            **kwargs):
    """فصول المقاطع الكسرية."""
    req = fcpbridge_compile(title, clips, writes,
                            **kwargs)
    lines = ["# fcpbridge chapters: %s" % req["title"]]
    for row in req["clips"]:
        lines.append("%.3f %s %s %s %s"
                     % (row["start_s"], row["id"],
                        row["role"], row["start"],
                        row["label"]))
    return "\n".join(lines) + "\n"


def fcpbridge_manifest_text(title, clips, writes,
                            **kwargs):
    """بيان الكتابات والتصديرات."""
    req = fcpbridge_compile(title, clips, writes,
                            **kwargs)
    st = req["stats"]
    lines = ["fcpbridge manifest: %s" % req["title"],
             "clips: %d writes: %d quotes: %d "
             "filmstrip: %d exports: %d"
             % (st["clips"], st["writes"],
                st["quotes"], st["filmstrip_frames"],
                st["exports"]),
             "quoted: %.2f actual: %.2f cap: %s "
             "head: %s"
             % (st["quoted_total"], st["actual_total"],
                st["per_call_cap"],
                (st["head_sha256"] or "")[:16]),
             "sha256: %s" % req["sha256"]]
    for row in req["writes"]:
        lines.append(
            "write %d %s expected %s resulting %s "
            "undoable %s"
            % (row["seq"], row["op"],
               row["expected_sha256"][:8],
               row["resulting_sha256"][:8],
               row["undoable"]))
    for row in req["exports"]:
        lines.append("export %s %s"
                     % (row["kind"], row["hash"]))
    return "\n".join(lines) + "\n"


def fcpbridge_export_json_text(title, clips, writes,
                               **kwargs):
    """تصدير التجميع JSON."""
    return json.dumps(
        fcpbridge_compile(title, clips, writes,
                          **kwargs),
        indent=2, sort_keys=True) + "\n"


def fcpbridge_export_csv_text(title, clips, writes,
                              **kwargs):
    """تصدير دفتر الكتابات CSV."""
    req = fcpbridge_compile(title, clips, writes,
                            **kwargs)
    lines = ["seq,op,expected_sha256,"
             "resulting_sha256,undoable"]
    for row in req["writes"]:
        lines.append("%d,%s,%s,%s,%s"
                     % (row["seq"], row["op"],
                        row["expected_sha256"],
                        row["resulting_sha256"],
                        row["undoable"]))
    return "\n".join(lines) + "\n"


def _fcpbridge_kwargs(d):
    return {"source": d.get("source"),
            "quotes": d.get("quotes"),
            "review": d.get("review"),
            "exports": d.get("exports"),
            "verification": d.get("verification"),
            "captions": d.get("captions"),
            "probes": d.get("probes"),
            "duration_s": d.get("duration_s"),
            "fps": d.get("fps", 24),
            "sandbox_root": d.get("sandbox_root"),
            "per_call_cap": d.get("per_call_cap")}


def _fcpbridge_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("fcpbridge-board-undeclared", "error",
            "fcpbridge name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("fcpbridge-licence", "error",
            "licence %r is not contract-only "
            "(DareDev256/fcp-mcp-server, MIT "
            "verified via web search 2026-12-12; "
            "FCPXML bridge contract; house pattern "
            "contract-only, editor/host/agent "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = fcpbridge_compile(
            d.get("title"), d.get("clips"),
            d.get("writes"), **_fcpbridge_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("fcpbridge-invalid-input", "error", str(exc),
            "declare an FCPXML bridge the compiler "
            "can hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"clips": st["clips"],
                 "roles": st["roles"],
                 "writes": st["writes"],
                 "writes_by_op": st["writes_by_op"],
                 "head_sha256": st["head_sha256"],
                 "quotes": st["quotes"],
                 "quoted_total": st["quoted_total"],
                 "actual_total": st["actual_total"],
                 "filmstrip_frames":
                     st["filmstrip_frames"],
                 "frames": proof["frames"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "ship_ready": st["ship_ready"]}
        checks = [
            ("fcpbridge-bad-clip",
             st["bad_clips"] or st["duplicate_clips"],
             "bad/duplicate clips %s"
             % (st["bad_clips"]
                + st["duplicate_clips"],),
             "unique clips with a declared role",
             "timeline"),
            ("fcpbridge-bad-rational",
             st["bad_rational"],
             "clips without exact 'num/den s' "
             "rational start/duration %s"
             % (st["bad_rational"],),
             "declare rational time as 'num/den s'",
             "timeline"),
            ("fcpbridge-unaligned", st["unaligned"],
             "clips not frame-aligned at fps %s"
             % (st["unaligned"],),
             "align rational times to whole frames",
             "timeline"),
            ("fcpbridge-tiling", st["tiling"],
             "clips do not tile: %s" % (st["tiling"],),
             "tile the piece without gaps",
             "timeline"),
            ("fcpbridge-bad-duration",
             st["bad_duration"],
             "declared duration_s differs from the "
             "rational timeline",
             "match duration_s to the clips",
             "timeline"),
            ("fcpbridge-bad-source", st["bad_source"],
             "source document invalid: %s"
             % (st["bad_source"],),
             "sandboxed path, sha256, known FCPXML "
             "version, defused/safe parser, "
             "private_api false", "source"),
            ("fcpbridge-bad-write", st["bad_writes"],
             "bad journal writes %s"
             % (st["bad_writes"],),
             "known op, seq, expected/resulting "
             "sha256 on every write", "journal"),
            ("fcpbridge-bad-seq", st["bad_seq"],
             "journal seq breaks at %s"
             % (st["bad_seq"],),
             "seq increases by one from 1",
             "journal"),
            ("fcpbridge-bad-chain", st["bad_chain"],
             "expected_sha256 chain breaks at "
             "writes %s (file changed under the "
             "model)" % (st["bad_chain"],),
             "expected_sha256 equals the previous "
             "resulting sha256, first equals the "
             "source", "journal"),
            ("fcpbridge-not-undoable",
             st["not_undoable"],
             "writes not undoable %s"
             % (st["not_undoable"],),
             "journal every write undoable",
             "journal"),
            ("fcpbridge-unsandboxed-write",
             st["unsandboxed_writes"],
             "writes outside the sandbox %s"
             % (st["unsandboxed_writes"],),
             "write only inside the sandbox root",
             "journal"),
            ("fcpbridge-bad-quote", st["bad_quotes"],
             "bad generation quotes %s"
             % (st["bad_quotes"],),
             "unique quotes with non-negative costs",
             "generation"),
            ("fcpbridge-over-cap", st["over_cap"],
             "quotes over the per-call cap %s"
             % (st["over_cap"],),
             "quote at or under the per-call cap",
             "generation"),
            ("fcpbridge-unconfirmed",
             st["unconfirmed"],
             "generation used before confirmation %s"
             % (st["unconfirmed"],),
             "confirm the quote before use",
             "generation"),
            ("fcpbridge-over-actual",
             st["over_actual"],
             "actual cost over the quote %s"
             % (st["over_actual"],),
             "actual at or under the quoted cost",
             "generation"),
            ("fcpbridge-bad-review", st["bad_review"],
             "preview filmstrip review invalid: %s"
             % (st["bad_review"],),
             "sample filmstrip frames, passing "
             "verdict, named reviewer", "review"),
            ("fcpbridge-unreviewed-deliver",
             st["unreviewed_deliver"],
             "deliver attempted on an unreviewed "
             "cut",
             "review the filmstrip before deliver",
             "review"),
            ("fcpbridge-bad-export", st["bad_exports"],
             "bad exports %s" % (st["bad_exports"],),
             "hashed mp4/fcpxml at fps", "ship"),
            ("fcpbridge-missing-mp4",
             st["missing_mp4"], "no mp4 export",
             "export the rendered mp4", "ship"),
            ("fcpbridge-missing-fcpxml",
             st["missing_fcpxml"],
             "no fcpxml export",
             "export the FCPXML timeline", "ship"),
            ("fcpbridge-unverified",
             st["bad_verification"],
             "verification not frames/hash matched",
             "verify frames and hash before "
             "shipping", "ship"),
            ("fcpbridge-big-caption",
             st["big_chunks"],
             "caption chunks over 42 chars %s"
             % (st["big_chunks"],),
             "bound caption chunks", "ship"),
            ("fcpbridge-caption-outside",
             st["timeline_outside"],
             "captions outside the piece %s"
             % (st["timeline_outside"],),
             "keep captions inside the piece",
             "ship"),
            ("fcpbridge-probe-unknown",
             st["probe_unknown"],
             "probes outside the piece %s"
             % (st["probe_unknown"],),
             "probe inside the piece", "ship"),
            ("fcpbridge-probe-mismatch",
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
            add("fcpbridge-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "piece"
                % (100 * st["caption_coverage"],),
                "caption at least half the piece",
                "ship")
        if st["unlabelled"]:
            add("fcpbridge-unlabelled", "warning",
                "clips without a label %s"
                % (st["unlabelled"],),
                "label every clip", "timeline")
        if st["fast_captions"]:
            add("fcpbridge-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "ship")
        if complete:
            if rendered != proof:
                add("fcpbridge-rendered-mismatch",
                    "error",
                    "rendered fcpbridge compile "
                    "differs from fcpbridge_compile "
                    "output",
                    "ship fcpbridge_compile(...) "
                    "verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in FCPBRIDGE_STATUSES:
        add("fcpbridge-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("fcpbridge-output-failed", "error",
            "fcpbridge marked failed",
            "recompile the FCPXML bridge; do not "
            "ship", "declared")
    return findings, complete, verified, facts


def _fcpbridge_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "fcpbridge", raw, accepted, errors_first=True)


def _fcpbridge_evaluate(d):
    return _gate_evaluate(_fcpbridge_raw_findings,
                          _fcpbridge_apply_accepted, d)


def _fcpbridge_normalise(d):
    return _gate_normalise(
        d, "fcpbridge",
        ("board", "licence", "title", "clips",
         "writes"),
        _fcpbridge_kwargs)


def fcpbridge_plan(d):
    """تخطّط بوابة fcpbridge. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "clips", "writes", "source", "quotes",
    "review", "exports", "verification",
    "captions", "probes", "duration_s", "fps",
    "sandbox_root", "per_call_cap",
    "rendered": <fcpbridge_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("fcpbridge",
                      _fcpbridge_normalise,
                      _fcpbridge_evaluate, d)


def fcpbridge_check(plan):
    """تتحقق من قاموس :func:`fcpbridge_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("fcpbridge", "a",
                       _fcpbridge_evaluate,
                       fcpbridge_coverage, plan)


fcpbridge_report = _gate_report_fn(
    "fcpbridge", fcpbridge_check,
    doc="نتيجة البوابة + عدّات لكل كود لقطعة واحدة.")


fcpbridge_text = _gate_text_fn("fcpbridge",
    fcpbridge_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def fcpbridge_coverage():
    """ضمانات fcpbridge السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد جسر FCPXML المعلن بنفسها (مقاطع كسرية،
    مصدر داخل صندوق بمحلّل آمن، دفتر كتابات
    قابلة للتراجع بسلسلة بصمات، توليد
    بعرض-تأكيد تحت سقف، مراجعة شريط قبل
    التسليم، تحقق MP4/FCPXML، تعليقات)؛ محرر
    Final Cut Pro ومضيفه (MIT كما دوّنها القلم،
    عقد فقط) ووكيله يبقون خارجًا."""
    return _gate_coverage(
        FCPBRIDGE_GUARANTEES,
        [("declared", "covered",
          "contract-only licence declared"),
         ("timeline", "covered",
          "rational-time clips tile, "
          "frame-aligned"),
         ("source", "covered",
          "sandboxed source, defused parser, no "
          "private API"),
         ("journal", "covered",
          "sha-chained undoable writes, "
          "expected_sha256 guard"),
         ("generation", "covered",
          "quote-then-confirm under per-call cap"),
         ("review", "covered",
          "filmstrip review before deliver"),
         ("ship", "covered",
          "mp4/fcpxml verification, captions, "
          "probes, hashed state")])


def _handler(payload):
    """حكم film.fcpbridge على حزمة معلنة.

    بحمولة فيها title وclips وwrites بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "fcpbridge needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("clips") is None \
                or bundle.get("writes") is None:
            raise ValueError(
                "fcpbridge needs rendered, or "
                "title+clips+writes")
        bundle["rendered"] = fcpbridge_compile(
            bundle["title"], bundle["clips"],
            bundle["writes"],
            **_fcpbridge_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = fcpbridge_report(fcpbridge_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد جسر FCPXML والدفتر المبصوم: "
        "مقاطع بزمن كسري دقيق num/den s تبلط "
        "القطعة ومحاذاة للإطارات، ومستند مصدر "
        "داخل صندوق رمل بإصدار FCPXML معروف "
        "ومحلّل آمن وprivate_api كاذبة بلا إضافة "
        "ولا ترقيع، ودفتر كتابات قابلة للتراجع "
        "بتسلسل وسلسلة بصمة متوقعة تحرس ملفًا "
        "تغيّر تحت النموذج، وتوليد بعرض سعر ثم "
        "تأكيد تحت سقف لكل نداء، وشريط معاينة "
        "مراجع قبل التسليم فالتسليم يرفض غير "
        "المراجع، وتصدير MP4 وFCPXML مبصومان "
        "وتحقق إطارات وبصمة، ومجسات مقطع ودور "
        "عند زمن تتحقق ضد المحسوب، وورقة PNG "
        "وأشرطة SVG وفصول وبيان وتصدير JSON "
        "وCSV قبل الشحن "
        "(fcpbridge FCPXML rational time journal "
        "expected_sha256 undoable sandbox "
        "quote confirm cap filmstrip review "
        "deliver captions probes ship auditable "
        "fcp-mcp-server)",
        "board{name}, licence, title, clips, "
        "writes, source?, quotes?, review?, "
        "exports?, verification?, captions?, "
        "probes?, duration_s?, fps?, "
        "sandbox_root?, per_call_cap?, "
        "rendered? | title+clips+writes, "
        "accepted?"),
}
