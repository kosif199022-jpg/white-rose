"""
بوابة عقد هيكل عظمي واحد، الوضعية نفسها على كل
وقت تشغيل إطارًا بإطار (film.conformrig).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``conformrig`` في القلم الحي: أنيميشن هيكلي
ثنائي الأبعاد مفتوح المصدر — عظام بأنماط توريث
وشبكات موزونة وقيود IK/تحويل/مسار/فيزياء وجلود
وأطالس وآلات حالة بمداخل رقم/منطقي/مشغّل/نص،
وأوقات تشغيل كثيرة (ويب وUnity وGodot وFlutter
وغيرها) تتبع مواصفة واحدة وتُختبر بمجموعة مطابقة
واحدة فتتطابق الوضعيات وقوائم الرسم والأحداث
وأوامر الصوت وخطوات آلة الحالة إطارًا بإطار في
كل محرك. هنا تُعاد حسابات هرمية الهيكل وأهداف
القيود وأنواع المداخل وبصمات الإطارات الذهبية
(وضعية/رسم/أحداث/صوت/حالة) وتكافؤ كل تشغيل مع
الحالات الذهبية محليًا، وتُصيَّر لوحة التكافؤ
محليًا. نموذج UXCentury/open-bone مدروس منها
(MIT كما دوّنها القلم في مسح الاكتشاف run 222؛
عقد فقط، محرر المضيف وأوقات تشغيله ونصوصه
واعتماداته خارجًا) — لا كود ولا نص مضمّن، ولا
يُدّعى أن المضيف شُغّل. (بحث conformrig في
ملفات .md بمجلد القلم لم يجد توثيقًا إضافيًا؛
التوثيق المعتمد هنا هو ما دوّنه القلم في وحدة
البوابة نفسها.)

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث conformrig في white_rose لم يجد
شيئًا): ``film.rigbridge`` تبادل هيكلي بين
الصيغ و``film.layerrig`` رسمة واحدة مقسّمة
تجهيزًا؛ conformrig تحكم أن تجهيزًا واحدًا
يُعزف متماثلًا في كل مكان قبل الشحن.

- :func:`conformrig_frame_hash` بصمة إطار ذهبي.
- :func:`conformrig_case_hash` بصمة حالة معادة.
- :func:`conformrig_model_hash` بصمة نموذج معادة.
- :func:`conformrig_parity_rows` صفوف تكافؤ معادة.
- :func:`conformrig_runtime_rows` صفوف أوقات تشغيل.
- :func:`conformrig_compile` تجميع الجلسة وحكمها.
- :func:`conformrig_png_bytes` لوحة التكافؤ.
- :func:`conformrig_svg_text` ملخص SVG.
- :func:`conformrig_manifest_text` بيان التكافؤ.
- :func:`conformrig_export_json_text` تصدير JSON.
- :func:`conformrig_export_csv_text` تصدير CSV.
البوابة ``conformrig_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, cases,
session, width, height, rendered, status,
accepted} بعشر ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك (طيّ
تدقيق 210). تحذير واحد خاص بالوردة: جلد واحد
فقط يجعل تبديل الجلود غير مُختبَر فيحذّر (القلم
لا تحذير عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف UXCentury/open-bone (MIT كما
دوّنها القلم، عقد فقط) ومحرره وأوقات تشغيله
ونصوصه واعتماداته تبقى خارجًا؛ البوابة تحسب
وتصيّر وتحكم هنا محليًا.
"""
import csv
import hashlib
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.conformrig"

CONFORMRIG_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("skeleton", "bones form one rooted acyclic hierarchy "
     "with known inherit modes and positive lengths"),
    ("constraints", "IK/transform/path/physics/slider "
     "constraints target existing bones, IK present, and "
     "skins are declared"),
    ("inputs", "state-machine inputs are typed number/"
     "bool/trigger/string and every frame state is a "
     "declared state"),
    ("golden", "golden cases carry fps and frames whose "
     "pose/draw/events/audio/state channels hash to the "
     "recomputed frame and case hashes"),
    ("runtimes", "at least three runtimes on distinct "
     "platforms, each local, unpaid and permissively "
     "licensed"),
    ("parity", "every runtime runs every golden case and "
     "its frame hashes match the golden sequence exactly, "
     "frame for frame, with zero mismatches"),
    ("local", "the format is open with json/binary/atlas "
     "exports, no vendor lock, local and unpaid, and the "
     "model hash recomputes"),
    ("rendered", "the parity board is really rendered "
     "locally and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
CONFORMRIG_STATUSES = ("completed", "failed")
CONFORMRIG_MAX_ITEMS = 65536
CONFORMRIG_LICENCES = ("MIT", "Apache-2.0", "BSD-3-Clause",
                       "free")
CONFORMRIG_INHERIT = ("normal", "only-translation",
                      "no-rotation", "no-scale")
CONFORMRIG_CONSTRAINTS = ("ik", "transform", "path",
                          "physics", "slider")
CONFORMRIG_INPUTS = ("number", "bool", "trigger", "string")
CONFORMRIG_CHANNELS = ("pose", "draw", "events", "audio",
                       "state")
CONFORMRIG_EXPORTS = ("json", "binary", "atlas")


_conformrig_num = _gate_num_finite_named
_conformrig_hash = _gate_hash

def conformrig_frame_hash(frame):
    """Recomputed golden frame hash over the five
    channels every runtime must reproduce."""
    fr = frame if isinstance(frame, dict) else {}
    return _conformrig_hash({c: fr.get(c) for c in CONFORMRIG_CHANNELS})


def conformrig_case_hash(case):
    """Recomputed case hash over id, animation, fps and
    every golden frame hash in order."""
    ca = case if isinstance(case, dict) else {}
    return _conformrig_hash({
        "id": str(ca.get("id") or ""),
        "animation": str(ca.get("animation") or ""),
        "fps": ca.get("fps"),
        "frames": [conformrig_frame_hash(f)
                   for f in ca.get("frames") or []]})


def conformrig_model_hash(title, cases):
    """Recomputed model hash over the title and every
    golden case hash in declared order."""
    return _conformrig_hash({
        "title": str(title or ""),
        "cases": [conformrig_case_hash(c)
                  for c in cases or []]})


def _conformrig_case_rows(cases):
    rows = []
    for ca in cases or []:
        if not isinstance(ca, dict):
            continue
        frames = [f for f in ca.get("frames") or []
                  if isinstance(f, dict)]
        rows.append({
            "id": str(ca.get("id") or ""),
            "animation": str(ca.get("animation") or ""),
            "fps": ca.get("fps"),
            "frames": len(frames),
            "hash": conformrig_case_hash(ca),
            "frame_hashes": [conformrig_frame_hash(f)
                             for f in frames]})
    return rows


def conformrig_parity_rows(cases, session):
    """Recomputed parity rows: one per runtime run, with
    frame count, mismatch count and first mismatch."""
    se = session if isinstance(session, dict) else {}
    golden = {r["id"]: r["frame_hashes"]
              for r in _conformrig_case_rows(cases)}
    rows = []
    for run in se.get("runs") or []:
        if not isinstance(run, dict):
            continue
        want = golden.get(str(run.get("case") or ""), [])
        got = [str(h or "") for h in run.get("frames") or []]
        mismatches = sum(
            1 for i in range(max(len(want), len(got)))
            if i >= len(want) or i >= len(got)
            or want[i] != got[i])
        first = next(
            (i for i in range(max(len(want), len(got)))
             if i >= len(want) or i >= len(got)
             or want[i] != got[i]), -1)
        rows.append({
            "runtime": str(run.get("runtime") or ""),
            "case": str(run.get("case") or ""),
            "frames": len(got),
            "mismatches": mismatches,
            "first_mismatch": first,
            "match": mismatches == 0 and bool(want)})
    return rows


def conformrig_runtime_rows(session):
    """Recomputed runtime rows: name, platform, licence,
    local and paid flags."""
    se = session if isinstance(session, dict) else {}
    rows = []
    for rt in se.get("runtimes") or []:
        if not isinstance(rt, dict):
            continue
        rows.append({
            "name": str(rt.get("name") or ""),
            "platform": str(rt.get("platform") or ""),
            "licence": str(rt.get("licence") or ""),
            "local": rt.get("local") is True,
            "paid": bool(rt.get("paid"))})
    return rows


def conformrig_compile(title, cases, session=None,
                       width=540, height=960):
    """Compile one conformrig session: skeleton,
    constraints, inputs, golden cases, runtimes, parity
    runs, open format. Returns hashed compile."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a non-empty list")
    if len(cases) > CONFORMRIG_MAX_ITEMS:
        raise ValueError("too many cases")
    width = int(_conformrig_num(width, "width"))
    height = int(_conformrig_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")
    se = session if isinstance(session, dict) else {}

    skeleton_p = []
    skel = se.get("skeleton") \
        if isinstance(se.get("skeleton"), dict) else {}
    bones = [b for b in skel.get("bones") or []
             if isinstance(b, dict)]
    names = [str(b.get("name") or "") for b in bones]
    if len(bones) < 3 or not all(names) \
            or len(names) != len(set(names)):
        skeleton_p.append("bad-bones")
    roots = [b for b in bones if b.get("parent") is None]
    if len(roots) != 1:
        skeleton_p.append("roots-not-one")
    parent = {str(b.get("name") or ""): b.get("parent")
              for b in bones}
    for bone in bones:
        name = str(bone.get("name") or "")
        par = bone.get("parent")
        if par is not None and str(par) not in names:
            skeleton_p.append("ghost-parent:" + name)
        if str(bone.get("inherit") or "") \
                not in CONFORMRIG_INHERIT:
            skeleton_p.append("bad-inherit:" + name)
        try:
            length = _conformrig_num(bone.get("length"), "length")
            sane = length >= 0.0 if par is None \
                else length > 0.0
        except (ValueError, TypeError):
            sane = False
        if not sane:
            skeleton_p.append("bad-length:" + name)
        seen, cur = set(), name
        while cur is not None and str(cur) in parent:
            if str(cur) in seen:
                skeleton_p.append("cycle:" + name)
                break
            seen.add(str(cur))
            cur = parent[str(cur)]

    constraints_p = []
    constraints = [c for c in skel.get("constraints") or []
                   if isinstance(c, dict)]
    kinds = [str(c.get("kind") or "") for c in constraints]
    if "ik" not in kinds:
        constraints_p.append("no-ik-constraint")
    for con in constraints:
        cname = str(con.get("name") or "")
        if str(con.get("kind") or "") \
                not in CONFORMRIG_CONSTRAINTS:
            constraints_p.append("bad-constraint:" + cname)
        targets = [str(t or "")
                   for t in con.get("bones") or []]
        if not targets or any(t not in names
                              for t in targets):
            constraints_p.append(
                "constraint-ghost-bone:" + cname)
    skins = [str(s or "") for s in skel.get("skins") or []]
    if not skins or not all(skins) \
            or len(skins) != len(set(skins)):
        constraints_p.append("bad-skins")

    inputs_p = []
    inputs = se.get("inputs") \
        if isinstance(se.get("inputs"), dict) else {}
    if not inputs:
        inputs_p.append("no-inputs")
    for iname, itype in inputs.items():
        if str(itype or "") not in CONFORMRIG_INPUTS:
            inputs_p.append("bad-input:" + str(iname))
    for needed in ("number", "trigger"):
        if needed not in inputs.values():
            inputs_p.append("missing-input:" + needed)
    states = [str(s or "") for s in se.get("states") or []]
    if len(states) < 2 or not all(states) \
            or len(states) != len(set(states)):
        inputs_p.append("bad-states")

    golden_p = []
    rows = _conformrig_case_rows(cases)
    ids = [r["id"] for r in rows]
    if not all(ids) or len(ids) != len(set(ids)):
        golden_p.append("case-ids-not-unique")
    total_frames = 0
    for ca in cases:
        if not isinstance(ca, dict):
            golden_p.append("bad-case")
            continue
        cid = str(ca.get("id") or "")
        if not str(ca.get("animation") or "").strip():
            golden_p.append("no-animation:" + cid)
        try:
            fps = _conformrig_num(ca.get("fps"), "fps")
            fps_ok = 12.0 <= fps <= 60.0
        except (ValueError, TypeError):
            fps_ok = False
        if not fps_ok:
            golden_p.append("bad-fps:" + cid)
        frames = ca.get("frames") or []
        if not isinstance(frames, list) or len(frames) < 2:
            golden_p.append("too-few-frames:" + cid)
            continue
        total_frames += len(frames)
        for frame in frames:
            if not isinstance(frame, dict):
                golden_p.append("bad-frame:" + cid)
                continue
            pose = frame.get("pose")
            try:
                pose_ok = isinstance(pose, list) \
                    and bool(pose) and all(
                        isinstance(_conformrig_num(v, "pose"), float)
                        for v in pose)
            except (ValueError, TypeError):
                pose_ok = False
            draw = [str(d or "")
                    for d in frame.get("draw") or []]
            events = frame.get("events")
            audio = frame.get("audio")
            if not pose_ok or not draw or not all(draw) \
                    or len(draw) != len(set(draw)) \
                    or not isinstance(events, list) \
                    or not isinstance(audio, list) \
                    or not all(isinstance(e, str)
                               for e in events + audio):
                golden_p.append("bad-channels:" + cid)
            if str(frame.get("state") or "") not in states:
                inputs_p.append("undeclared-state:" + cid)

    runtimes_p = []
    rt_rows = conformrig_runtime_rows(se)
    rt_names = [r["name"] for r in rt_rows]
    platforms = [r["platform"] for r in rt_rows]
    if len(rt_rows) < 3 or not all(rt_names) \
            or len(rt_names) != len(set(rt_names)) \
            or not all(platforms) \
            or len(platforms) != len(set(platforms)):
        runtimes_p.append("bad-runtimes")
    for row in rt_rows:
        if not row["local"] or row["paid"] \
                or row["licence"] not in CONFORMRIG_LICENCES:
            runtimes_p.append("bad-runtime:" + row["name"])

    parity_p = []
    parity = conformrig_parity_rows(cases, se)
    seen_pairs = [(r["runtime"], r["case"]) for r in parity]
    want_pairs = {(n, cid) for n in rt_names for cid in ids}
    if set(seen_pairs) != want_pairs \
            or len(seen_pairs) != len(set(seen_pairs)):
        parity_p.append("runs-not-complete-grid")
    for row in parity:
        if not row["match"]:
            parity_p.append(
                "parity-mismatch:%s/%s@%d"
                % (row["runtime"], row["case"],
                   row["first_mismatch"]))

    local_p = []
    fmt = se.get("format") \
        if isinstance(se.get("format"), dict) else {}
    if fmt.get("open") is not True:
        local_p.append("format-not-open")
    exports = [str(e or "") for e in fmt.get("exports") or []]
    for needed in CONFORMRIG_EXPORTS:
        if needed not in exports:
            local_p.append("missing-export:" + needed)
    if not str(fmt.get("file") or "").endswith(".rig.json"):
        local_p.append("bad-model-file")
    if str(fmt.get("sha256") or "") != \
            conformrig_model_hash(title, cases):
        local_p.append("model-hash-mismatch")
    studio = se.get("studio") \
        if isinstance(se.get("studio"), dict) else {}
    if studio.get("local_first") is not True:
        local_p.append("not-local-first")
    if studio.get("paid"):
        local_p.append("paid")
    if studio.get("vendor_lock"):
        local_p.append("vendor-lock")
    if str(studio.get("licence") or "") \
            not in CONFORMRIG_LICENCES:
        local_p.append("bad-licence")

    problems = {
        "skeleton": sorted(set(skeleton_p)),
        "constraints": sorted(set(constraints_p)),
        "inputs": sorted(set(inputs_p)),
        "golden": sorted(set(golden_p)),
        "runtimes": sorted(set(runtimes_p)),
        "parity": sorted(set(parity_p)),
        "local": sorted(set(local_p))}
    stats = {"bones": len(bones),
             "constraints": len(constraints),
             "cases": len(rows),
             "frames": total_frames,
             "runtimes": len(rt_rows),
             "runs": len(parity),
             "mismatches": sum(r["mismatches"]
                               for r in parity),
             "problems": problems,
             "parity_ready": not any(problems.values())}
    body = {"kind": "conformrig-compile",
            "title": str(title), "width": width,
            "height": height, "cases": cases,
            "session": se, "case_rows": rows,
            "parity_rows": parity,
            "runtime_rows": rt_rows, "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        conformrig_png_bytes(title, cases, session,
                             width, height,
                             _compiled=body)).hexdigest()
    body["sha256"] = _conformrig_hash(body)
    return body


def conformrig_png_bytes(title, cases, session=None,
                         width=540, height=960,
                         _compiled=None):
    """Render the parity board: one row per runtime run
    with its frame count and mismatch verdict."""
    from PIL import Image, ImageDraw
    body = _compiled or conformrig_compile(
        title, cases, session, width, height)
    img = Image.new("RGB", (720, 900), (14, 16, 22))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "conformrig %s" % body["title"],
              fill=(255, 255, 255))
    st = body["stats"]
    for i, row in enumerate(body["parity_rows"][:12]):
        y = 48 + i * 54
        fill = (46, 110, 74) if row["match"] \
            else (140, 52, 52)
        draw.rectangle([20, y, 700, y + 46], fill=fill,
                       outline=(240, 240, 240))
        draw.text((28, y + 4),
                   "%s / %s frames %d"
                   % (row["runtime"], row["case"],
                      row["frames"]),
                   fill=(255, 255, 255))
        draw.text((28, y + 24),
                   "mismatches %d first %d match %s"
                   % (row["mismatches"],
                      row["first_mismatch"], row["match"]),
                   fill=(215, 235, 255))
    draw.text((20, 720),
              "bones %d cases %d frames %d"
              % (st["bones"], st["cases"], st["frames"]),
              fill=(255, 220, 120))
    draw.text((20, 750),
              "runtimes %d runs %d mismatches %d"
              % (st["runtimes"], st["runs"],
                 st["mismatches"]),
              fill=(160, 255, 200))
    draw.text((20, 780),
              "parity_ready %s" % st["parity_ready"],
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _conformrig_args(d):
    return (d.get("title"), d.get("cases"),
            d.get("session"),
            d.get("width", 540), d.get("height", 960))


def conformrig_svg_text(title, cases, session=None, **kw):
    proof = conformrig_compile(title, cases, session, **kw)
    bars = []
    for i, row in enumerate(proof["parity_rows"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="%s"/><text x="20" y="%d" '
            'font-size="13">%s %s mismatches %d</text>'
            % (30 + i * 30, int(row["frames"] * 40),
               "#2e6e4a" if row["match"] else "#8c3434",
               44 + i * 30, row["runtime"], row["case"],
               row["mismatches"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">runs %d ready %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), proof["stats"]["runs"],
               proof["stats"]["parity_ready"]))


def conformrig_manifest_text(title, cases, session=None,
                             **kw):
    proof = conformrig_compile(title, cases, session, **kw)
    st = proof["stats"]
    lines = ["conformrig %s" % title,
             "bones %d cases %d frames %d"
             % (st["bones"], st["cases"], st["frames"]),
             "runtimes %d runs %d mismatches %d"
             % (st["runtimes"], st["runs"],
                st["mismatches"]),
             "ready %s render %s sha256 %s"
             % (st["parity_ready"], proof["render_sha256"],
                proof["sha256"])]
    return "\n".join(lines) + "\n"


def conformrig_export_json_text(title, cases, session=None,
                                **kw):
    return json.dumps(conformrig_compile(
        title, cases, session, **kw),
        indent=2, sort_keys=True) + "\n"


def conformrig_export_csv_text(title, cases, session=None,
                               **kw):
    proof = conformrig_compile(title, cases, session, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["runtime", "case", "frames",
                     "mismatches", "first_mismatch",
                     "match"])
    for row in proof["parity_rows"]:
        writer.writerow([row["runtime"], row["case"],
                         row["frames"], row["mismatches"],
                         row["first_mismatch"],
                         row["match"]])
    return buf.getvalue()


def _conformrig_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("conformrig-invalid-input", "error",
            "conformrig bundle must be a dict",
            "declare a conformrig bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("conformrig-board-undeclared", "error",
            "conformrig name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("conformrig-licence", "error",
            "licence %r is not contract-only "
            "(UXCentury/open-bone, MIT verified; skeletal "
            "rig + state machines played identically by "
            "every runtime against one conformance suite; "
            "house pattern contract-only, host editor and "
            "runtimes outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = conformrig_compile(*_conformrig_args(d))
    except (ValueError, TypeError) as exc:
        add("conformrig-invalid-input", "error", str(exc),
            "declare cases the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"bones": st["bones"],
                 "cases": st["cases"],
                 "frames": st["frames"],
                 "runtimes": st["runtimes"],
                 "runs": st["runs"],
                 "mismatches": st["mismatches"],
                 "parity_ready": st["parity_ready"]}
        labels = {
            "skeleton": ("conformrig-skeleton",
                         "one rooted acyclic bone "
                         "hierarchy, known inherit modes"),
            "constraints": ("conformrig-constraints",
                            "constraints target existing "
                            "bones, IK present, skins set"),
            "inputs": ("conformrig-inputs",
                       "typed inputs and declared "
                       "states for every frame"),
            "golden": ("conformrig-golden",
                       "golden frames with all five "
                       "channels, hashes recomputed"),
            "runtimes": ("conformrig-runtimes",
                         "three-plus local unpaid "
                         "permissive runtimes"),
            "parity": ("conformrig-parity",
                       "every runtime matches every "
                       "golden case frame for frame"),
            "local": ("conformrig-local",
                      "open format, json/binary/atlas, "
                      "no vendor lock, hash recomputed")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        session = d.get("session") \
            if isinstance(d.get("session"), dict) else {}
        skeleton = session.get("skeleton") \
            if isinstance(session.get("skeleton"), dict) \
            else {}
        if len([s for s in skeleton.get("skins") or []
                if str(s or "")]) == 1:
            add("conformrig-single-skin", "warning",
                "rig declares a single skin; skin "
                "switching is untested",
                "declare a second skin or accept the "
                "single-skin rig", "constraints")
        if complete:
            if rendered != proof:
                add("conformrig-rendered-mismatch", "error",
                    "rendered conformrig compile differs "
                    "from conformrig_compile output",
                    "ship conformrig_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CONFORMRIG_STATUSES:
        add("conformrig-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("conformrig-output-failed", "error",
            "conformrig marked failed",
            "recompile the suite; do not ship")
    return findings, complete, verified, facts


def _conformrig_evaluate(d):
    raw, complete, verified, facts = _conformrig_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "conformrig-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "conformrig-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts



def _conformrig_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("conformrig bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "cases",
            "session")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def conformrig_plan(d):
    """تخطّط بوابة conformrig: board/licence/title/cases/session +
    width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("conformrig", _conformrig_normalise,
                      _conformrig_evaluate, d)


conformrig_check = _gate_check_fn(
    "conformrig", "a", _conformrig_evaluate,
    "conformrig_coverage",
    doc="تتحقق من قاموس :func:`conformrig_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


conformrig_report = _gate_report_fn(
    "conformrig", conformrig_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def conformrig_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة conformrig
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = conformrig_check(plan)
    lines = ["conformrig: %d error(s), %d warning(s), "
             "conformrig_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["conformrig_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def conformrig_coverage():
    """ضمانات conformrig العشر، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (هرمية عظام متجذرة بلا دورات، قيود
    على عظام موجودة وIK حاضر وجلود معلنة، مداخل
    مكتوبة وحالات معلنة، إطارات ذهبية بقنواتها
    الخمس وبصمات معادة، أوقات تشغيل محلية غير
    مدفوعة، تكافؤ إطار بإطار بصفر اختلافات،
    صيغة مفتوحة بلا قفل بائع وبصمة معادة)؛ محرر
    المضيف وأوقات تشغيله ونصوصه واعتماداته (MIT
    كما دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(CONFORMRIG_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in CONFORMRIG_GUARANTEES])


def _handler(payload):
    """حكم film.conformrig على حزمة معلنة.

    بحمولة فيها title وcases بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("conformrig needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("cases") is None:
            raise ValueError(
                "conformrig needs rendered, or "
                "title+cases")
        bundle["rendered"] = conformrig_compile(
            bundle["title"], bundle["cases"],
            bundle.get("session"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = conformrig_report(conformrig_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد هيكل عظمي واحد الوضعية نفسها على كل وقت تشغيل إطارًا بإطار: عظام بهرمية متجذرة واحدة بلا دورات وأنماط توريث معروفة وأطوال موجبة، وقيود IK وتحويل ومسار وفيزياء ومنزلق تستهدف عظامًا موجودة وIK حاضر وجلود معلنة، ومداخل آلة حالة مكتوبة رقم ومنطقي ومشغّل ونص وكل حالة إطار معلنة، وحالات ذهبية بإطارات قنواتها وضعية ورسم وأحداث وصوت وحالة تُبصم بالبصمات المعاد حسابها، وثلاثة أوقات تشغيل على الأقل بمنصات متميزة كلها محلية غير مدفوعة برخص متساهلة، وكل وقت تشغيل يشغّل كل حالة ذهبية وبصمات إطاراته تطابق التسلسل الذهبي تمامًا إطارًا بإطار بصفر اختلافات، وصيغة مفتوحة بصادرات json وbinary وatlas بلا قفل بائع محلية غير مدفوعة وبصمة نموذج معاد حسابها، ولوحة تكافؤ مصيّرة محليًا فعلًا مبصومة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (conformrig skeletal rig state machine inputs golden frames runtimes parity frame for frame ship auditable)',
        'board{name}, licence, title, cases, session?, width?, height?, rendered? | title+cases, accepted?'),
}
