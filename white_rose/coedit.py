"""بوابة عقد التحرير المشترك إنسان+وكيل (film.coedit).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``coedit`` في القلم الحي: إنسان ووكيل على
الأقل يحرّران خطًا زمنيًا واحدًا عبر سجل أفعال
واحد (أفعال فريدة بمجالات، والمدمّر منها يعلن
التأكيد) تحمل كل الأسطح (timeline/text/rest/
mcp/cli) بصمته نفسها، مع سطح خط زمني وسطح وكيل
على الأقل، وسجل عمليات append-only متسلسل
بزيادة واحد لكل عملية، فاعلها وفعلها معروفان،
ولكل عملية بصمة وسائط وسبب، والمدمّرة مؤكدة
وقابلة للتراجع، وسلسلة بصماتها تُعاد حسابها
تمامًا، ومقاطع تبلّط القطعة لكل منها بصمة مصدر
وآخر عملية معروفة فيُنسب آخر محرّر لكل مقطع،
وتسجيل شاشة اختياري محلي مبصوم وبموافقة،
وتصدير MP4 مبصوم بمعدل القطعة تحقّقه إطارات
تساوي المدة × المعدل وبصمة تطابق التصدير،
وتعليقات تغطي القطعة بقطع محدودة، ومجسّات
{t_s, expect_clip, expect_actor} تُتحقق ضد حالة
المقطع، وحالة أي زمن حتمية ومُجزّأة. نموذج
martinsbrezauckis/shellx-cut مدروس منها (MIT
كما دوّنه القلم؛ عقد فقط، المضيف خارجًا) — لا
محرّر ولا مضيف ولا وكيل ولا كود ولا نص مضمّن،
ولا يُدّعى أن المضيف أو وكيله شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث coedit في white_rose لم يجد شيئًا):
``film.tackdiff`` مراجعة فروق تحرير الوكيل،
و``film.mockedit`` قصّات جلسة MCP،
و``film.editrun`` تشغيل مرحلي؛ لا شيء قبلها
جمّع سجل أفعال واحدًا عبر الأسطح وسجل عمليات
append-only بسلسلة بصمات يربط تحرير الإنسان
والوكيل بالمقاطع التي لمساها أخيرًا وتصديرًا
متحققًا في بوابة واحدة.

- :func:`coedit_compile` تجميع العقد.
- :func:`coedit_at` حالة القطعة عند زمن.
- :func:`coedit_op_hash` حلقة سلسلة بصمة عملية.
- :func:`coedit_export_json_text` تصدير JSON.
- :func:`coedit_export_csv_text` تصدير CSV.
- :func:`coedit_png_bytes` ورقة مقاطع PNG.
- :func:`coedit_svg_text` أشرطة مقاطع SVG.
- :func:`coedit_chapters_text` فصول المقاطع.
- :func:`coedit_manifest_text` بيان العمليات.
- البوابة ``coedit_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, actors, verbs, surfaces, ops, clips,
  duration_s, fps, recording, exports,
  verification, captions, probes, rendered,
  status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف martinsbrezauckis/shellx-cut
(MIT كما دوّنه القلم، عقد فقط) ومحرّره ووكيله
يبقون خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا
محليًا.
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

CAPABILITY = "film.coedit"

COEDIT_GUARANTEES = (
    ("declared", "a title and the contract-only "
     "licence are declared, any other claimed "
     "licence blocks, and the actors include at "
     "least one human and one agent"),
    ("registry", "a single verb registry holds "
     "unique verbs with domains and confirmation "
     "on destructive ones; timeline/text/rest/"
     "mcp/cli surfaces all carry its one hash, "
     "with a timeline and an agent surface "
     "present"),
    ("oplog", "the append-only log steps seq by "
     "one with known actor and verb, an args "
     "hash and a rationale on every op, "
     "destructive ops confirmed and undoable, "
     "and a hash chain that recomputes exactly"),
    ("clips", "clips tile the piece, each "
     "carrying a source hash and a last_op that "
     "names a known log entry, so the last "
     "editor of every clip is attributable"),
    ("recording", "any declared screen recording "
     "is local, hashed and consented; a cloud "
     "or unconsented one blocks"),
    ("render", "the render is verified: a hashed "
     "mp4 at the piece fps whose verification "
     "frames equal duration times fps and whose "
     "hash matches the export"),
    ("totals", "totals are measured: actors, "
     "verbs, surfaces, ops by actor kind, clips, "
     "frames, caption coverage with bounded "
     "chunks; probes {t_s, expect_clip, "
     "expect_actor} verify the clip state, "
     "coedit_at is deterministic and hashed, "
     "out-of-range refused, and report, sheet, "
     "SVG, manifest and export JSON/CSV are "
     "compiled deterministically and hashed"),
)
COEDIT_STATUSES = ("completed", "failed")
COEDIT_MAX_ITEMS = 65536
COEDIT_ACTOR_KINDS = ("human", "agent")
COEDIT_SURFACES = ("timeline", "text", "rest",
                   "mcp", "cli")
COEDIT_AGENT_SURFACES = ("text", "rest", "mcp",
                         "cli")


def _coedit_num(value, what):
    what = "coedit " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def coedit_op_hash(prev_hash, seq, actor, verb,
                   args_hash):
    """حلقة سلسلة بصمة عملية واحدة (أول 16 حرفًا
    ست عشريًا من بصمة الحقول مفصولة بـ``|``)."""
    payload = "|".join((str(prev_hash), str(seq),
                        str(actor), str(verb),
                        str(args_hash)))
    return hashlib.sha256(
        payload.encode()).hexdigest()[:16]


def _coedit_state(req, t_s):
    """حالة محسوبة عند ``t_s``: إطار ومقطع نشط
    وآخر فاعل وفعل لمساه وتعليق؛ مُجزّأة وحتمية."""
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
    state = {
        "t_s": round(t_s, 6),
        "frame": int(t_s * req["fps"]),
        "clip": clip["id"] if clip else None,
        "last_actor": clip["last_actor"]
        if clip else None,
        "last_verb": clip["last_verb"]
        if clip else None,
        "caption": caption}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def coedit_compile(title, actors, verbs,
                   surfaces=None, ops=None,
                   clips=None, duration_s=None,
                   fps=24, recording=None,
                   exports=None, verification=None,
                   captions=None, probes=None):
    """تجمّع عقد تحرير مشترك إنسان+وكيل: فاعلون،
    وسجل أفعال واحد تتشاركه كل الأسطح، وسجل
    عمليات append-only بسلسلة بصمات، ومقاطع
    مبلّطة منسوبة لآخر عملية، وتسجيل محلي
    اختياري، وتصدير متحقق، وتعليقات ومجسّات.
    ترجع مجاميع مقاسة وقوائم صفوف سيئة وبصمة
    محتوى. ترفع ValueError على أشكال مشوّهة؛
    الانتهاكات الدلالية تهبط في ``stats``."""
    if not str(title or "").strip():
        raise ValueError("coedit title required")
    fps = _coedit_num(fps, "fps")
    if fps <= 0:
        raise ValueError("coedit fps must be positive")
    for name, value in (("actors", actors),
                        ("verbs", verbs),
                        ("surfaces", surfaces),
                        ("ops", ops),
                        ("clips", clips),
                        ("exports", exports),
                        ("captions", captions),
                        ("probes", probes)):
        if value is not None and not isinstance(
                value, list):
            raise ValueError("coedit %s must be a list"
                             % name)
        if isinstance(value, list) and len(
                value) > COEDIT_MAX_ITEMS:
            raise ValueError("coedit %s too large"
                             % name)
    actor_rows = []
    bad_actors = []
    duplicate_actors = []
    unlabelled = []
    seen = set()
    for row in actors or []:
        if not isinstance(row, dict) \
                or not str(row.get("id")
                           or "").strip() \
                or row.get("kind") \
                not in COEDIT_ACTOR_KINDS:
            bad_actors.append(
                str(row.get("id"))
                if isinstance(row, dict)
                else repr(row))
            continue
        if row["id"] in seen:
            duplicate_actors.append(row["id"])
            continue
        seen.add(row["id"])
        if not str(row.get("label") or "").strip():
            unlabelled.append(row["id"])
        actor_rows.append({
            "id": row["id"], "kind": row["kind"],
            "label": str(row.get("label") or "")})
    actor_kind = {r["id"]: r["kind"]
                  for r in actor_rows}
    verb_rows = []
    bad_verbs = []
    duplicate_verbs = []
    unconfirmed = []
    seen = set()
    for row in verbs or []:
        if not isinstance(row, dict) \
                or not str(row.get("verb")
                           or "").strip() \
                or not str(row.get("domain")
                           or "").strip():
            bad_verbs.append(
                str(row.get("verb"))
                if isinstance(row, dict)
                else repr(row))
            continue
        if row["verb"] in seen:
            duplicate_verbs.append(row["verb"])
            continue
        seen.add(row["verb"])
        destructive = bool(row.get("destructive"))
        if destructive and not row.get("confirm"):
            unconfirmed.append(row["verb"])
        verb_rows.append({
            "verb": row["verb"],
            "domain": row["domain"],
            "destructive": destructive,
            "confirm": bool(row.get("confirm"))})
    verb_map = {r["verb"]: r for r in verb_rows}
    registry_hash = hashlib.sha256(json.dumps(
        verb_rows, sort_keys=True)
        .encode()).hexdigest()[:16]
    surface_rows = []
    bad_surfaces = []
    registry_mismatch = []
    for row in surfaces or []:
        if not isinstance(row, dict) \
                or row.get("kind") \
                not in COEDIT_SURFACES:
            bad_surfaces.append(
                str(row.get("kind"))
                if isinstance(row, dict)
                else repr(row))
            continue
        if row.get("registry_hash") != registry_hash:
            registry_mismatch.append(row["kind"])
        surface_rows.append({
            "kind": row["kind"],
            "registry_hash": str(
                row.get("registry_hash") or "")})
    surface_kinds = [r["kind"] for r in surface_rows]
    op_rows = []
    bad_ops = []
    chain_breaks = []
    no_rationale = []
    unsafe_ops = []
    prev_hash = "genesis"
    expect_seq = 1
    ops_by_kind = {"human": 0, "agent": 0}
    for row in ops or []:
        if not isinstance(row, dict) \
                or row.get("actor") not in actor_kind \
                or row.get("verb") not in verb_map \
                or not str(row.get("args_hash")
                           or "").strip():
            bad_ops.append(
                str(row.get("seq"))
                if isinstance(row, dict)
                else repr(row))
            continue
        seq = row.get("seq")
        if seq != expect_seq:
            bad_ops.append(str(seq))
        expect_seq = (seq + 1) \
            if isinstance(seq, int) \
            else expect_seq + 1
        if not str(row.get("rationale")
                   or "").strip():
            no_rationale.append(str(seq))
        if verb_map[row["verb"]]["destructive"] \
                and not (row.get("confirmed")
                         and row.get("undoable")):
            unsafe_ops.append(str(seq))
        want = coedit_op_hash(prev_hash, seq,
                              row["actor"],
                              row["verb"],
                              row["args_hash"])
        if row.get("prev_hash") != prev_hash \
                or row.get("hash") != want:
            chain_breaks.append(str(seq))
        prev_hash = str(row.get("hash") or want)
        ops_by_kind[actor_kind[row["actor"]]] += 1
        op_rows.append({
            "seq": seq, "actor": row["actor"],
            "actor_kind": actor_kind[row["actor"]],
            "verb": row["verb"],
            "args_hash": row["args_hash"],
            "rationale": str(
                row.get("rationale") or ""),
            "undoable": bool(row.get("undoable")),
            "confirmed": bool(row.get("confirmed")),
            "prev_hash": str(
                row.get("prev_hash") or ""),
            "hash": str(row.get("hash") or "")})
    op_by_seq = {r["seq"]: r for r in op_rows}
    clip_rows = []
    bad_clips = []
    duplicate_clips = []
    seen = set()
    for row in clips or []:
        try:
            start = _coedit_num(row.get("start_s"),
                                "clip start_s")
            end = _coedit_num(row.get("end_s"),
                              "clip end_s")
        except Exception:
            bad_clips.append(
                str(row.get("id"))
                if isinstance(row, dict)
                else repr(row))
            continue
        if not isinstance(row, dict) \
                or not str(row.get("id")
                           or "").strip() \
                or end <= start \
                or not str(row.get("source_hash")
                           or "").strip() \
                or row.get("last_op") not in op_by_seq:
            bad_clips.append(
                str(row.get("id"))
                if isinstance(row, dict)
                else repr(row))
            continue
        if row["id"] in seen:
            duplicate_clips.append(row["id"])
            continue
        seen.add(row["id"])
        last = op_by_seq[row["last_op"]]
        clip_rows.append({
            "id": row["id"], "start_s": start,
            "end_s": end,
            "source_hash": row["source_hash"],
            "last_op": row["last_op"],
            "last_actor": last["actor"],
            "last_verb": last["verb"]})
    clip_rows.sort(key=lambda r: r["start_s"])
    if duration_s is not None:
        duration = _coedit_num(duration_s,
                               "duration_s")
    else:
        duration = max(
            [r["end_s"] for r in clip_rows],
            default=0.0)
    if duration <= 0:
        raise ValueError(
            "coedit duration_s must be positive")
    tiling = []
    cursor = 0.0
    for row in clip_rows:
        if abs(row["start_s"] - cursor) > 1e-6:
            tiling.append(row["id"])
        cursor = row["end_s"]
    if clip_rows and abs(cursor - duration) > 1e-6:
        tiling.append("end")
    recording_out = None
    bad_recording = []
    if recording is not None:
        if not isinstance(recording, dict) \
                or not recording.get("local") \
                or not recording.get("consent") \
                or not str(recording.get("hash")
                           or "").strip():
            bad_recording.append("recording")
        else:
            recording_out = {
                "local": True, "consent": True,
                "hash": recording["hash"]}
    export_rows = []
    bad_exports = []
    for row in exports or []:
        if not isinstance(row, dict) \
                or row.get("kind") != "mp4" \
                or not str(row.get("hash")
                           or "").strip() \
                or row.get("fps") != fps:
            bad_exports.append(
                str(row.get("id"))
                if isinstance(row, dict)
                else repr(row))
            continue
        export_rows.append({
            "id": str(row.get("id") or "mp4"),
            "kind": "mp4", "hash": row["hash"],
            "fps": row["fps"]})
    frames = int(round(duration * fps))
    bad_verification = []
    if not isinstance(verification, dict) \
            or not verification.get("verified") \
            or verification.get("frames") != frames \
            or not export_rows \
            or verification.get("hash") \
            != export_rows[0]["hash"]:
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
            start = _coedit_num(row.get("start_s"),
                                "caption start_s")
            end = _coedit_num(row.get("end_s"),
                              "caption end_s")
        except Exception:
            timeline_outside.append(
                str(row.get("text")))
            continue
        text = str(row.get("text") or "")
        if end <= start or start < 0 \
                or end > duration \
                or not text.strip():
            timeline_outside.append(text[:24])
            continue
        if len(text) > 42:
            big_chunks.append(text[:24])
        if len(text.split()) / max(end - start,
                                   1e-9) > 4:
            fast_captions.append(text[:24])
        covered += end - start
        caption_rows.append({
            "start_s": start, "end_s": end,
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
            t_s = _coedit_num(row.get("t_s"),
                              "probe t_s")
        except Exception:
            probe_unknown.append(str(row.get("t_s")))
            continue
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(str(t_s))
            continue
        state = _coedit_state(
            {"clips": clip_rows,
             "captions": caption_rows,
             "fps": fps}, t_s)
        passed = (row.get("expect_clip") is None
                  or row["expect_clip"]
                  == state["clip"]) \
            and (row.get("expect_actor") is None
                 or row["expect_actor"]
                 == state["last_actor"])
        if not passed:
            probe_mismatches.append(
                [t_s, row.get("expect_clip"),
                 state["clip"],
                 row.get("expect_actor"),
                 state["last_actor"]])
        probe_rows.append({
            "t_s": t_s,
            "expect_clip": row.get("expect_clip"),
            "expect_actor": row.get("expect_actor"),
            "clip": state["clip"],
            "last_actor": state["last_actor"],
            "passed": passed})
    stats = {
        "actors": len(actor_rows),
        "humans": sum(1 for r in actor_rows
                      if r["kind"] == "human"),
        "agents": sum(1 for r in actor_rows
                      if r["kind"] == "agent"),
        "verbs": len(verb_rows),
        "surfaces": len(surface_rows),
        "ops": len(op_rows),
        "ops_by_kind": ops_by_kind,
        "clips": len(clip_rows),
        "exports": len(export_rows),
        "caption_coverage": coverage,
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "registry_hash": registry_hash,
        "head_hash": prev_hash,
        "no_human": not any(
            r["kind"] == "human" for r in actor_rows),
        "no_agent": not any(
            r["kind"] == "agent" for r in actor_rows),
        "bad_actors": bad_actors,
        "duplicate_actors": duplicate_actors,
        "bad_verbs": bad_verbs,
        "duplicate_verbs": duplicate_verbs,
        "unconfirmed_verbs": unconfirmed,
        "bad_surfaces": bad_surfaces,
        "registry_mismatch": registry_mismatch,
        "no_timeline_surface":
            "timeline" not in surface_kinds,
        "no_agent_surface": not any(
            k in COEDIT_AGENT_SURFACES
            for k in surface_kinds),
        "bad_ops": bad_ops,
        "chain_breaks": chain_breaks,
        "no_rationale": no_rationale,
        "unsafe_ops": unsafe_ops,
        "bad_clips": bad_clips,
        "duplicate_clips": duplicate_clips,
        "tiling": tiling,
        "bad_recording": bad_recording,
        "bad_exports": bad_exports,
        "missing_exports": not export_rows,
        "bad_verification": bad_verification,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "timeline_outside": timeline_outside,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatches,
        "unlabelled": unlabelled,
    }
    stats["ship_ready"] = not any((
        stats["no_human"], stats["no_agent"],
        bad_actors, duplicate_actors, bad_verbs,
        duplicate_verbs, unconfirmed, bad_surfaces,
        registry_mismatch,
        stats["no_timeline_surface"],
        stats["no_agent_surface"], bad_ops,
        chain_breaks, no_rationale, unsafe_ops,
        bad_clips, duplicate_clips, tiling,
        bad_recording, bad_exports,
        stats["missing_exports"], bad_verification,
        big_chunks, timeline_outside, probe_unknown,
        probe_mismatches, coverage < 0.5))
    req = {"title": str(title).strip(),
           "actors": actor_rows, "verbs": verb_rows,
           "surfaces": surface_rows, "ops": op_rows,
           "clips": clip_rows,
           "recording": recording_out,
           "exports": export_rows,
           "verification": dict(verification)
           if isinstance(verification, dict)
           else None,
           "captions": caption_rows,
           "probes": probe_rows,
           "duration_s": duration, "fps": fps,
           "frames": frames, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req


def coedit_at(title, actors, verbs, t_s, **kwargs):
    """حالة عند ``t_s``؛ خارج المدى يُرفض."""
    req = coedit_compile(title, actors, verbs,
                         **kwargs)
    t_s = _coedit_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "coedit t_s %r outside the piece"
            % (t_s,))
    return _coedit_state(req, t_s)


def coedit_png_bytes(title, actors, verbs, **kwargs):
    """ورقة مقاطع وعمليات وتعليقات بايتات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = coedit_compile(title, actors, verbs,
                         **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16), "coedit %s" % req["title"][:52],
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106),
               (120, 160, 230), (220, 120, 140)]
    for label, items, y in (
            ("clips", req["clips"], 50),
            ("captions", req["captions"], 100)):
        draw.text((30, y + 5), label,
                  fill=(200, 210, 230))
        draw.rectangle([150, y, 760, y + 26],
                       fill=(52, 56, 72))
        for i, r in enumerate(items):
            x0 = 150 + 610 * r["start_s"] / total
            x1 = 150 + 610 * r["end_s"] / total
            draw.rectangle(
                [x0, y + 3, max(x1, x0 + 2), y + 23],
                fill=colours[i % len(colours)])
            if x1 - x0 > 45:
                draw.text(
                    (x0 + 3, y + 6),
                    str(r.get("id") or r["text"])[:12],
                    fill=(20, 20, 28))
    st = req["stats"]
    draw.text((30, 170),
              "actors %d verbs %d surfaces %d ops %d "
              "(human %d agent %d)"
              % (st["actors"], st["verbs"],
                 st["surfaces"], st["ops"],
                 st["ops_by_kind"]["human"],
                 st["ops_by_kind"]["agent"]),
              fill=(180, 240, 200))
    draw.text((30, 200),
              "clips %d frames %d captions %.0f%% "
              "head %s"
              % (st["clips"], req["frames"],
                 100 * st["caption_coverage"],
                 st["head_hash"]),
              fill=(180, 240, 200))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def coedit_svg_text(title, actors, verbs, **kwargs):
    """أشرطة مقاطع وتعليقات SVG."""
    req = coedit_compile(title, actors, verbs,
                         **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    for i, (items, colour) in enumerate((
            (req["clips"], "#35a58c"),
            (req["captions"], "#e9c46a"))):
        y = 40 + i * 50
        out.append(
            '<rect x="150" y="%d" width="610" '
            'height="30" fill="#343848"/>' % y)
        for r in items:
            x = 150 + 610 * r["start_s"] / total
            w = max(610 * (r["end_s"] - r["start_s"])
                    / total, 2)
            out.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="24" fill="%s"/>'
                % (x, y + 3, w, colour))
            out.append(
                '<text x="%.1f" y="%d" fill="#f0f0f5" '
                'font-size="11">%s</text>'
                % (x + 3, y + 18,
                   r.get("id") or r["text"][:12]))
    st = req["stats"]
    out.append(
        '<text x="30" y="220" fill="#b4f0c8" '
        'font-size="13">coedit %s: %d ops, %d clips, '
        'captions %.0f%%</text>'
        % (req["title"], st["ops"], st["clips"],
           100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def coedit_chapters_text(title, actors, verbs,
                         **kwargs):
    req = coedit_compile(title, actors, verbs,
                         **kwargs)
    lines = ["# coedit chapters: %s" % req["title"]]
    for r in req["clips"]:
        lines.append("%.3f %s last %s by %s"
                     % (r["start_s"], r["id"],
                        r["last_verb"],
                        r["last_actor"]))
    return "\n".join(lines) + "\n"


def coedit_manifest_text(title, actors, verbs,
                         **kwargs):
    req = coedit_compile(title, actors, verbs,
                         **kwargs)
    st = req["stats"]
    lines = ["coedit manifest: %s" % req["title"],
             "actors: %d verbs: %d surfaces: %d "
             "ops: %d clips: %d"
             % (st["actors"], st["verbs"],
                st["surfaces"], st["ops"],
                st["clips"]),
             "registry: %s head: %s"
             % (st["registry_hash"],
                st["head_hash"]),
             "sha256: %s" % req["sha256"]]
    for r in req["ops"]:
        lines.append("op %s %s %s %s"
                     % (r["seq"], r["actor"],
                        r["verb"], r["hash"]))
    for r in req["exports"]:
        lines.append("export %s %s %s"
                     % (r["id"], r["kind"],
                        r["hash"]))
    return "\n".join(lines) + "\n"


def coedit_export_json_text(title, actors, verbs,
                            **kwargs):
    req = coedit_compile(title, actors, verbs,
                         **kwargs)
    return json.dumps(req, indent=2,
                      sort_keys=True) + "\n"


def coedit_export_csv_text(title, actors, verbs,
                           **kwargs):
    req = coedit_compile(title, actors, verbs,
                         **kwargs)
    lines = ["seq,actor,verb,hash"]
    for r in req["ops"]:
        lines.append("%s,%s,%s,%s"
                     % (r["seq"], r["actor"],
                        r["verb"], r["hash"]))
    return "\n".join(lines) + "\n"


def _coedit_kwargs(d):
    return {"surfaces": d.get("surfaces"),
            "ops": d.get("ops"),
            "clips": d.get("clips"),
            "duration_s": d.get("duration_s"),
            "fps": d.get("fps", 24),
            "recording": d.get("recording"),
            "exports": d.get("exports"),
            "verification": d.get("verification"),
            "captions": d.get("captions"),
            "probes": d.get("probes")}


def _coedit_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("coedit-board-undeclared", "error",
            "co-edit name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("coedit-licence", "error",
            "licence %r is not contract-only "
            "(martinsbrezauckis/shellx-cut, MIT; "
            "human+agent co-edit contract; house "
            "pattern contract-only, host outside, "
            "no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = coedit_compile(
            d.get("title"), d.get("actors"),
            d.get("verbs"), **_coedit_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("coedit-invalid-input", "error", str(exc),
            "declare a co-edit contract the "
            "compiler can hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"actors": st["actors"],
                 "verbs": st["verbs"],
                 "surfaces": st["surfaces"],
                 "ops": st["ops"],
                 "ops_by_kind": st["ops_by_kind"],
                 "clips": st["clips"],
                 "frames": proof["frames"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "registry_hash":
                     st["registry_hash"],
                 "head_hash": st["head_hash"],
                 "ship_ready": st["ship_ready"]}
        checks = [
            (st["no_human"], "coedit-no-human",
             "no human actor",
             "declare a human actor", "declared"),
            (st["no_agent"], "coedit-no-agent",
             "no agent actor",
             "declare an agent actor", "declared"),
            (st["bad_actors"]
             or st["duplicate_actors"],
             "coedit-bad-actor",
             "bad/duplicate actors %s"
             % (st["bad_actors"]
                + st["duplicate_actors"],),
             "unique actors with kind human/agent",
             "declared"),
            (st["bad_verbs"]
             or st["duplicate_verbs"],
             "coedit-bad-verb",
             "bad/duplicate verbs %s"
             % (st["bad_verbs"]
                + st["duplicate_verbs"],),
             "unique verbs with domains",
             "registry"),
            (st["unconfirmed_verbs"],
             "coedit-unconfirmed-verb",
             "destructive verbs without "
             "confirmation %s"
             % (st["unconfirmed_verbs"],),
             "destructive verbs declare confirm",
             "registry"),
            (st["bad_surfaces"], "coedit-bad-surface",
             "bad surfaces %s"
             % (st["bad_surfaces"],),
             "use timeline/text/rest/mcp/cli",
             "registry"),
            (st["registry_mismatch"],
             "coedit-registry-mismatch",
             "surfaces on another registry %s"
             % (st["registry_mismatch"],),
             "every surface shares the one "
             "registry hash", "registry"),
            (st["no_timeline_surface"],
             "coedit-no-timeline",
             "no timeline surface",
             "declare the timeline surface",
             "registry"),
            (st["no_agent_surface"],
             "coedit-no-agent-surface",
             "no agent surface",
             "declare text/rest/mcp/cli",
             "registry"),
            (st["bad_ops"], "coedit-bad-op",
             "bad ops (seq/actor/verb/args) %s"
             % (st["bad_ops"],),
             "seq +1, known actor/verb, args hash",
             "oplog"),
            (st["chain_breaks"],
             "coedit-chain-break",
             "op hash chain breaks at %s"
             % (st["chain_breaks"],),
             "append-only: recompute the chain",
             "oplog"),
            (st["no_rationale"],
             "coedit-no-rationale",
             "ops without rationale %s"
             % (st["no_rationale"],),
             "every op carries its rationale",
             "oplog"),
            (st["unsafe_ops"], "coedit-unsafe-op",
             "destructive ops unconfirmed or not "
             "undoable %s" % (st["unsafe_ops"],),
             "confirm and keep destructive ops "
             "undoable", "oplog"),
            (st["bad_clips"]
             or st["duplicate_clips"],
             "coedit-bad-clip",
             "bad/duplicate clips %s"
             % (st["bad_clips"]
                + st["duplicate_clips"],),
             "clips carry source hash and known "
             "last_op", "clips"),
            (st["tiling"], "coedit-tiling",
             "clips do not tile: %s"
             % (st["tiling"],),
             "tile the piece without gaps",
             "clips"),
            (st["bad_recording"],
             "coedit-bad-recording",
             "recording not local/consented/hashed",
             "keep recordings local with consent",
             "recording"),
            (st["bad_exports"]
             or st["missing_exports"],
             "coedit-bad-export",
             "missing/bad mp4 export %s"
             % (st["bad_exports"],),
             "hashed mp4 at piece fps", "render"),
            (st["bad_verification"],
             "coedit-unverified-render",
             "render not verified against "
             "frames/hash",
             "verify frames and hash before "
             "shipping", "render"),
            (st["big_chunks"], "coedit-big-caption",
             "caption chunks over 42 chars %s"
             % (st["big_chunks"],),
             "bound caption chunks", "totals"),
            (st["timeline_outside"],
             "coedit-caption-outside",
             "captions outside the piece %s"
             % (st["timeline_outside"],),
             "keep captions inside the piece",
             "totals"),
            (st["probe_unknown"],
             "coedit-probe-unknown",
             "probes outside the piece %s"
             % (st["probe_unknown"],),
             "probe inside the piece", "totals"),
            (st["probe_mismatches"],
             "coedit-probe-mismatch",
             "probe mismatches %s"
             % (st["probe_mismatches"],),
             "fix the timeline or the probe",
             "totals"),
        ]
        for hit, code, message, fix, stage in checks:
            if hit:
                add(code, "error", message, fix, stage)
        if st["caption_coverage"] < 0.5:
            add("coedit-caption-coverage", "error",
                "captions cover only %.0f%% of "
                "the piece"
                % (100 * st["caption_coverage"],),
                "caption at least half the piece",
                "totals")
        warnings = [
            (st["unlabelled"], "coedit-unlabelled",
             "unlabelled actor %s"
             % (st["unlabelled"],),
             "label every actor", "declared"),
            (st["fast_captions"],
             "coedit-fast-caption",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "totals"),
        ]
        for hit, code, message, fix, stage in warnings:
            if hit:
                add(code, "warning", message, fix,
                    stage)
        if complete:
            if rendered != proof:
                add("coedit-rendered-mismatch",
                    "error",
                    "rendered coedit compile "
                    "differs from coedit_compile "
                    "output",
                    "ship coedit_compile(...) "
                    "verbatim", "totals")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in COEDIT_STATUSES:
        add("coedit-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("coedit-output-failed", "error",
            "coedit marked failed",
            "recompile the co-edit; do not ship",
            "declared")
    return findings, complete, verified, facts


def _coedit_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'coedit', raw, accepted, errors_first=True)


def _coedit_evaluate(d):
    return _gate_evaluate(_coedit_raw_findings,
                          _coedit_apply_accepted, d)


def _coedit_normalise(d):
    return _gate_normalise(
        d, 'coedit',
        ('board', 'licence', 'title', 'actors',
         'verbs'),
        _coedit_kwargs)


def coedit_plan(d):
    """تخطّط بوابة coedit. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "actors", "verbs", "surfaces", "ops", "clips",
    "duration_s", "fps", "recording", "exports",
    "verification", "captions", "probes",
    "rendered": <coedit_compile output>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا."""
    return _gate_plan("coedit", _coedit_normalise,
                      _coedit_evaluate, d)


def coedit_check(plan):
    """تتحقق من قاموس :func:`coedit_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("coedit", "a",
                       _coedit_evaluate,
                       coedit_coverage, plan)


def coedit_report(plan):
    """نتيجة البوابة + عدّات لكل كود لقطعة واحدة."""
    return _gate_report(coedit_check, coedit_text,
                        plan)


coedit_text = _gate_text_fn("coedit",
    coedit_check, doc='ملخص سطر واحد + سطر لكل نتيجة.')


def coedit_coverage():
    """ضمانات coedit السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد التحرير المشترك إنسان+وكيل المعلن بنفسها
    (سجل أفعال واحد عبر الأسطح، سجل عمليات
    append-only بسلسلة بصمات، مقاطع منسوبة،
    تسجيل محلي، تصدير متحقق، تعليقات)؛ مضيف
    shellx-cut (MIT كما دوّنه القلم، عقد فقط)
    ووكيله يبقون خارجًا."""
    return _gate_coverage(
        COEDIT_GUARANTEES,
        [('declared', 'covered',
          'human + agent actors, contract-only '
          'licence'),
         ('registry', 'covered',
          'one verb registry, same hash on every '
          'surface'),
         ('oplog', 'covered',
          'append-only hash chain, rationale, '
          'undoable'),
         ('clips', 'covered',
          'tiling clips attributed to last op'),
         ('recording', 'covered',
          'local, consented, hashed'),
         ('render', 'covered',
          'verified frames and hash'),
         ('totals', 'covered',
          'captions, probes, hashed state')])


def _handler(payload):
    """حكم film.coedit على حزمة معلنة.

    بحمولة فيها title وactors وverbs بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("coedit needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("actors") is None \
                or bundle.get("verbs") is None:
            raise ValueError(
                "coedit needs rendered, or "
                "title+actors+verbs")
        bundle["rendered"] = coedit_compile(
            bundle["title"], bundle["actors"],
            bundle["verbs"],
            **_coedit_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = coedit_report(coedit_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد التحرير المشترك إنسان+وكيل: "
        "فاعلان إنسان ووكيل على الأقل، وسجل أفعال "
        "واحد بمجالات وتأكيد للمدمّر تحمل كل "
        "الأسطح (timeline/text/rest/mcp/cli) "
        "بصمته نفسها، وسجل عمليات append-only "
        "متسلسل بسلسلة بصمات وسبب لكل عملية "
        "والمدمّرة مؤكدة وقابلة للتراجع، ومقاطع "
        "تبلّط القطعة منسوبة لآخر عملية، وتسجيل "
        "شاشة محلي مبصوم وبموافقة، وتصدير MP4 "
        "متحقق الإطارات والبصمة، ومجسات مقطع "
        "وفاعل عند زمن تتحقق ضد المحسوب، وورقة "
        "PNG وأشرطة SVG وفصول وبيان وتصدير JSON "
        "وCSV قبل الشحن (coedit human agent "
        "co-edit verb registry surfaces append-only "
        "op log hash chain rationale undoable "
        "attributed clips local recording verified "
        "render captions probes ship auditable "
        "shellx-cut)",
        "board{name}, licence, title, actors, "
        "verbs, surfaces?, ops?, clips?, "
        "duration_s?, fps?, recording?, exports?, "
        "verification?, captions?, probes?, "
        "rendered? | title+actors+verbs, "
        "accepted?"),
}
