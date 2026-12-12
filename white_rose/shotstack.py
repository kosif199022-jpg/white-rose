"""
بوابة عقد مكدّس نسخ لقطات باعتماد صريح قبل أن
ينتمي إطار إلى القص (film.shotstack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``shotstack`` في القلم الحي: استوديو
ستوري بورد وتحضير فيلم محلي أولًا مبني حول
اللقطة — خطّط تسلسلًا لقطة لقطة، قارن نسخ
اللقطة، أبقِ مراجع الشخصية والملابس والعالم
متسقة، ثبّت الملاحظات على الإطار، أبقِ نسخًا لا
تتغيّر باعتماد صريح، اعتمد إطاري أول/آخر اللذين
ينتميان إلى القص، وحوّل الإطارات المعتمدة إلى
مآخذ، كله على محطة عملك. هنا تُعاد حسابات بصمات
ثبات النسخ والاعتماد الصريح الواحد لكل لقطة
وإطاري الطرفين واتساق المراجع وترتيب التسلسل
والمدة الكلية وقائمة القص محليًا، وتُصيَّر لوحة
اللقطات محليًا. نموذج raydeStar/framewright
مدروس منها (MIT حسب قائمة البحث كما دوّنها
القلم في مسح الاكتشاف run 220؛ عقد فقط، توليد
صور/فيديو المضيف ومعاينته ثلاثية الأبعاد
واعتماداته خارجًا) — لا كود ولا نص مضمّن، ولا
يُدّعى أن المضيف شُغّل. (بحث shotstack في ملفات
.md بمجلد القلم لم يجد توثيقًا إضافيًا؛ التوثيق
المعتمد هنا هو ما دوّنه القلم في وحدة البوابة
نفسها.)

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث shotstack في white_rose لم يجد شيئًا):
``film.shipflow`` تحكم على شحن تسليم
و``film.stagegate`` على اعتمادات مراحل؛
shotstack تحكم على أي نسخة لقطة في القص.

- :func:`shotstack_version_hash` بصمة نسخة ثابتة.
- :func:`shotstack_approved` النسخة المعتمدة لكل لقطة.
- :func:`shotstack_cut_rows` صفوف قص معاد حسابها.
- :func:`shotstack_cutlist_text` قائمة قص معاد حسابها.
- :func:`shotstack_compile` تجميع الجلسة وحكمها.
- :func:`shotstack_png_bytes` لوحة اللقطات.
- :func:`shotstack_svg_text` ملخص SVG.
- :func:`shotstack_manifest_text` بيان اللقطات.
- :func:`shotstack_export_json_text` تصدير JSON.
- :func:`shotstack_export_csv_text` تصدير CSV.
البوابة
``shotstack_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, shots,
session, width, height, rendered, status,
accepted} بعشر ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك (طيّ
تدقيق 210). تحذير واحد خاص بالوردة: نسخة واحدة
لكل لقطة يجعل الاعتماد ضد بدائل غير مُختبَر
فيحذّر (القلم لا تحذير عنده؛ موثّق، ولا يغيّر
حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف raydeStar/framewright (MIT كما
دوّنها القلم، عقد فقط) وتوليده ومعاينته
واعتماداته تبقى خارجًا؛ البوابة تحسب وتصيّر
وتحكم هنا محليًا.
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

CAPABILITY = "film.shotstack"

SHOTSTACK_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("versions", "each shot's versions are an immutable "
     "stack: sequential numbers, unique frames, and a "
     "content hash the Pen recomputes verbatim"),
    ("approval", "exactly one version per shot is "
     "explicitly approved (by whom, when), it is the "
     "latest version, and it is the version in the cut"),
    ("endpoints", "the approved version's first and last "
     "frames are distinct, belong to that version, and "
     "are the declared cut endpoints"),
    ("refs", "character, wardrobe and world references "
     "exist in the reference library and stay consistent "
     "per character unless a costume change is declared"),
    ("sequence", "the cut lists every shot exactly once "
     "in declared order and its total duration equals "
     "the recomputed sum"),
    ("feedback", "every shot declares its intent and any "
     "feedback is pinned inside the frame (x, y in 0..1)"),
    ("local", "the studio is local-first, unpaid and "
     "permissively licensed; projects and credentials "
     "stay on the machine"),
    ("rendered", "the shot board is really rendered "
     "locally and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
SHOTSTACK_STATUSES = ("completed", "failed")
SHOTSTACK_MAX_ITEMS = 65536
SHOTSTACK_LICENCES = ("MIT", "Apache-2.0", "BSD-3-Clause",
                      "free")
SHOTSTACK_STATES = ("draft", "approved", "rejected")
_EPS = 1e-6

_shotstack_num = _gate_num_finite_named
_shotstack_hash = _gate_hash


def shotstack_version_hash(shot_id, version):
    """Recomputed immutable-version hash over the version's
    identity: shot, number, frame and endpoint frames."""
    v = version if isinstance(version, dict) else {}
    return _shotstack_hash({
        "shot": str(shot_id or ""),
        "v": v.get("v"),
        "frame": str(v.get("frame") or ""),
        "first": str(v.get("first") or ""),
        "last": str(v.get("last") or "")})


def _shotstack_shot_rows(shots):
    rows = []
    for shot in shots or []:
        if not isinstance(shot, dict):
            continue
        rows.append({
            "id": str(shot.get("id") or ""),
            "order": shot.get("order"),
            "intent": str(shot.get("intent") or ""),
            "duration": _shotstack_num(shot.get("duration"),
                             "shot duration"),
            "refs": shot.get("refs")
            if isinstance(shot.get("refs"), dict) else {},
            "costume_change": bool(
                shot.get("costume_change")),
            "approved_v": shot.get("approved_v"),
            "approval": shot.get("approval")
            if isinstance(shot.get("approval"), dict)
            else {},
            "versions": [v for v in
                         shot.get("versions") or []
                         if isinstance(v, dict)],
            "feedback": [f for f in
                         shot.get("feedback") or []
                         if isinstance(f, dict)]})
    return rows


def shotstack_approved(shots):
    """Recomputed approved version per shot: {shot_id: v}
    for shots with exactly one approved version."""
    out = {}
    for row in _shotstack_shot_rows(shots):
        approved = [v.get("v") for v in row["versions"]
                    if str(v.get("state") or "")
                    == "approved"]
        if len(approved) == 1:
            out[row["id"]] = approved[0]
    return out


def shotstack_cut_rows(shots, cut):
    """Recomputed cut rows in cut order: shot, approved
    version, endpoints, duration, running start."""
    by_id = {r["id"]: r for r in _shotstack_shot_rows(shots)}
    approved = shotstack_approved(shots)
    rows, start = [], 0.0
    for shot_id in cut or []:
        row = by_id.get(str(shot_id))
        if row is None:
            continue
        ver = next((v for v in row["versions"]
                    if v.get("v") == approved.get(row["id"])),
                   {})
        rows.append({
            "shot": row["id"],
            "v": approved.get(row["id"]),
            "first": str(ver.get("first") or ""),
            "last": str(ver.get("last") or ""),
            "start": round(start, 6),
            "duration": row["duration"]})
        start += row["duration"]
    return rows


def shotstack_cutlist_text(shots, cut):
    """Recomputed cut list: one line per shot in cut order
    with approved version, endpoints and timing."""
    lines = []
    for row in shotstack_cut_rows(shots, cut):
        lines.append(
            "%s v%s %s->%s start %.2f dur %.2f"
            % (row["shot"], row["v"], row["first"],
               row["last"], row["start"], row["duration"]))
    return "\n".join(lines) + ("\n" if lines else "")


def shotstack_compile(title, shots, session=None,
                      width=540, height=960):
    """Compile one shot-stack session: immutable versions,
    explicit approval, endpoints, references, sequence,
    feedback, local studio. Returns hashed compile."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(shots, list) or not shots:
        raise ValueError("shots must be a non-empty list")
    if len(shots) > SHOTSTACK_MAX_ITEMS:
        raise ValueError("too many shots")
    width = int(_shotstack_num(width, "width"))
    height = int(_shotstack_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")
    se = session if isinstance(session, dict) else {}
    rows = _shotstack_shot_rows(shots)

    versions_p, approval_p, endpoints_p = [], [], []
    refs_p, feedback_p = [], []
    library = se.get("references") \
        if isinstance(se.get("references"), dict) else {}
    wardrobes = {}
    for row in rows:
        if not row["id"]:
            versions_p.append("shot-no-id")
        if row["duration"] <= 0:
            versions_p.append("bad-duration:" + row["id"])
        vers = row["versions"]
        if not vers:
            versions_p.append("no-versions:" + row["id"])
        if [v.get("v") for v in vers] != \
                list(range(1, len(vers) + 1)):
            versions_p.append("versions-not-sequential:"
                              + row["id"])
        frames = [str(v.get("frame") or "") for v in vers]
        if len(frames) != len(set(frames)) \
                or not all(frames):
            versions_p.append("frames-not-unique:"
                              + row["id"])
        for v in vers:
            if str(v.get("state") or "") \
                    not in SHOTSTACK_STATES:
                versions_p.append("bad-state:%s:v%s"
                                  % (row["id"], v.get("v")))
            if str(v.get("hash") or "") != \
                    shotstack_version_hash(row["id"], v):
                versions_p.append("version-mutated:%s:v%s"
                                  % (row["id"], v.get("v")))
        approved = [v for v in vers
                    if str(v.get("state") or "")
                    == "approved"]
        if len(approved) != 1:
            approval_p.append("not-one-approved:" + row["id"])
        else:
            ver = approved[0]
            if row["approved_v"] != ver.get("v"):
                approval_p.append("approved-v-mismatch:"
                                  + row["id"])
            if ver.get("v") != len(vers):
                approval_p.append("approval-stale:"
                                  + row["id"])
            if not str(row["approval"].get("by")
                       or "").strip() \
                    or not str(row["approval"].get("at")
                               or "").strip():
                approval_p.append("approval-not-explicit:"
                                  + row["id"])
            first = str(ver.get("first") or "")
            last = str(ver.get("last") or "")
            if not first or not last or first == last:
                endpoints_p.append("bad-endpoints:"
                                   + row["id"])
            declared = row["approval"]
            if str(declared.get("first") or "") != first \
                    or str(declared.get("last") or "") \
                    != last:
                endpoints_p.append("endpoints-mismatch:"
                                   + row["id"])
        refs = row["refs"]
        for kind in ("character", "wardrobe", "world"):
            ref = str(refs.get(kind) or "")
            known = [str(x) for x in
                     library.get(kind + "s") or []]
            if not ref or ref not in known:
                refs_p.append("unknown-%s:%s"
                              % (kind, row["id"]))
        char = str(refs.get("character") or "")
        ward = str(refs.get("wardrobe") or "")
        if char and ward and not row["costume_change"]:
            if wardrobes.setdefault(char, ward) != ward:
                refs_p.append("wardrobe-drift:" + row["id"])
        if not row["intent"].strip():
            feedback_p.append("no-intent:" + row["id"])
        for pin in row["feedback"]:
            try:
                x = _shotstack_num(pin.get("x"), "feedback x")
                y = _shotstack_num(pin.get("y"), "feedback y")
            except (ValueError, TypeError):
                x = y = -1.0
            if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0) \
                    or not str(pin.get("note")
                               or "").strip():
                feedback_p.append("bad-feedback-pin:"
                                  + row["id"])

    sequence_p = []
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        sequence_p.append("shot-ids-not-unique")
    orders = [r["order"] for r in rows]
    if orders != list(range(1, len(rows) + 1)):
        sequence_p.append("orders-not-sequential")
    cut = [str(c) for c in se.get("cut") or []]
    if cut != ids:
        sequence_p.append("cut-not-declared-order")
    cut_rows = shotstack_cut_rows(shots, cut)
    total = round(sum(r["duration"] for r in rows), 6)
    try:
        claimed = _shotstack_num(se.get("total_duration"),
                       "total_duration")
    except (ValueError, TypeError):
        claimed = -1.0
    if abs(claimed - total) > _EPS:
        sequence_p.append("total-duration-mismatch")
    cutlist = shotstack_cutlist_text(shots, cut)
    if str(se.get("cutlist") or "") != cutlist:
        sequence_p.append("cutlist-mismatch")

    local_p = []
    studio = se.get("studio") \
        if isinstance(se.get("studio"), dict) else {}
    if studio.get("local_first") is not True:
        local_p.append("not-local-first")
    if studio.get("credentials_local") is not True:
        local_p.append("credentials-not-local")
    if studio.get("paid"):
        local_p.append("paid")
    if str(studio.get("licence") or "") \
            not in SHOTSTACK_LICENCES:
        local_p.append("bad-licence")

    problems = {
        "versions": sorted(set(versions_p)),
        "approval": sorted(set(approval_p)),
        "endpoints": sorted(set(endpoints_p)),
        "refs": sorted(set(refs_p)),
        "sequence": sorted(set(sequence_p)),
        "feedback": sorted(set(feedback_p)),
        "local": sorted(set(local_p))}
    stats = {"shots": len(rows),
             "versions": sum(len(r["versions"])
                             for r in rows),
             "approved": shotstack_approved(shots),
             "total_duration": total,
             "problems": problems,
             "cut_ready": not any(problems.values())}
    body = {"kind": "shotstack-compile",
            "title": str(title), "width": width,
            "height": height, "shots": rows,
            "session": se, "cut_rows": cut_rows,
            "cutlist": cutlist, "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        shotstack_png_bytes(title, shots, session,
                            width, height,
                            _compiled=body)).hexdigest()
    body["sha256"] = _shotstack_hash(body)
    return body


def shotstack_png_bytes(title, shots, session=None,
                        width=540, height=960,
                        _compiled=None):
    """Render the shot board: each shot's version stack
    with the approved version and endpoints marked."""
    from PIL import Image, ImageDraw
    body = _compiled or shotstack_compile(
        title, shots, session, width, height)
    img = Image.new("RGB", (720, 900), (14, 16, 22))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "shotstack %s" % body["title"],
              fill=(255, 255, 255))
    st = body["stats"]
    for i, row in enumerate(body["shots"][:10]):
        y = 48 + i * 62
        fill = (52, 110, 140) if i % 2 == 0 \
            else (90, 70, 130)
        draw.rectangle([20, y, 700, y + 54], fill=fill,
                       outline=(240, 240, 240))
        stack = " ".join(
            "v%s%s" % (v.get("v"),
                       "*" if str(v.get("state") or "")
                       == "approved" else "")
            for v in row["versions"])
        draw.text((28, y + 4),
                   "%s %s approved v%s"
                   % (row["id"], stack, row["approved_v"]),
                   fill=(255, 255, 255))
        draw.text((28, y + 24), row["intent"][:64],
                   fill=(215, 235, 255))
        draw.text((28, y + 40),
                   "%s/%s/%s dur %.1fs"
                   % (row["refs"].get("character"),
                      row["refs"].get("wardrobe"),
                      row["refs"].get("world"),
                      row["duration"]),
                   fill=(255, 230, 170))
    draw.text((20, 700),
              "shots %d versions %d total %.2fs"
              % (st["shots"], st["versions"],
                 st["total_duration"]),
              fill=(255, 220, 120))
    draw.text((20, 730), "approved %s" % st["approved"],
              fill=(160, 255, 200))
    draw.text((20, 760),
              "cut_ready %s" % st["cut_ready"],
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _shotstack_args(d):
    return (d.get("title"), d.get("shots"),
            d.get("session"),
            d.get("width", 540), d.get("height", 960))


def shotstack_svg_text(title, shots, session=None, **kw):
    proof = shotstack_compile(title, shots, session, **kw)
    bars = []
    for i, row in enumerate(proof["cut_rows"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="#346e8c"/><text x="20" y="%d" '
            'font-size="13">%s v%s %s-&gt;%s</text>'
            % (30 + i * 30, int(row["duration"] * 40),
               44 + i * 30, row["shot"], row["v"],
               row["first"], row["last"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">shots %d ready %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), proof["stats"]["shots"],
               proof["stats"]["cut_ready"]))


def shotstack_manifest_text(title, shots, session=None,
                            **kw):
    proof = shotstack_compile(title, shots, session, **kw)
    st = proof["stats"]
    lines = ["shotstack %s" % title,
             "shots %d versions %d total %.2fs"
             % (st["shots"], st["versions"],
                st["total_duration"])]
    lines.append(proof["cutlist"].rstrip("\n"))
    lines.append("ready %s render %s sha256 %s"
                 % (st["cut_ready"],
                    proof["render_sha256"],
                    proof["sha256"]))
    return "\n".join(lines) + "\n"


def shotstack_export_json_text(title, shots, session=None,
                               **kw):
    return json.dumps(shotstack_compile(
        title, shots, session, **kw),
        indent=2, sort_keys=True) + "\n"


def shotstack_export_csv_text(title, shots, session=None,
                              **kw):
    proof = shotstack_compile(title, shots, session, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["shot", "v", "first", "last",
                     "start", "duration"])
    for row in proof["cut_rows"]:
        writer.writerow([row["shot"], row["v"],
                         row["first"], row["last"],
                         row["start"], row["duration"]])
    return buf.getvalue()


def _shotstack_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("shotstack-invalid-input", "error",
            "shotstack bundle must be a dict",
            "declare a shotstack bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("shotstack-board-undeclared", "error",
            "shotstack name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("shotstack-licence", "error",
            "licence %r is not contract-only "
            "(raydeStar/framewright, MIT per listing; "
            "local-first shot studio, immutable versions, "
            "explicit approval, first/last frames in the "
            "cut, consistent references; house pattern "
            "contract-only, host generation outside, no "
            "code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = shotstack_compile(*_shotstack_args(d))
    except (ValueError, TypeError) as exc:
        add("shotstack-invalid-input", "error", str(exc),
            "declare shots the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"shots": st["shots"],
                 "versions": st["versions"],
                 "approved": st["approved"],
                 "total_duration": st["total_duration"],
                 "cut_ready": st["cut_ready"]}
        labels = {
            "versions": ("shotstack-versions",
                         "immutable sequential version "
                         "stacks, hashes recomputed"),
            "approval": ("shotstack-approval",
                         "one explicit latest approval "
                         "per shot, in the cut"),
            "endpoints": ("shotstack-endpoints",
                          "approved first/last frames "
                          "are the cut endpoints"),
            "refs": ("shotstack-refs",
                     "known, consistent character/"
                     "wardrobe/world references"),
            "sequence": ("shotstack-sequence",
                         "cut in declared order, total "
                         "and cut list recomputed"),
            "feedback": ("shotstack-feedback",
                         "intent declared, feedback "
                         "pinned inside the frame"),
            "local": ("shotstack-local",
                      "local-first, unpaid studio")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        shots = [s for s in d.get("shots") or []
                 if isinstance(s, dict)]
        if shots and all(
                len([v for v in s.get("versions") or []
                     if isinstance(v, dict)]) == 1
                for s in shots):
            add("shotstack-single-version", "warning",
                "every shot has a single version; "
                "approval against alternatives is "
                "untested",
                "add a competing version or accept "
                "the single-version stacks", "approval")
        if complete:
            if rendered != proof:
                add("shotstack-rendered-mismatch", "error",
                    "rendered shotstack compile differs "
                    "from shotstack_compile output",
                    "ship shotstack_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SHOTSTACK_STATUSES:
        add("shotstack-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("shotstack-output-failed", "error",
            "shotstack marked failed",
            "recompile the cut; do not ship")
    return findings, complete, verified, facts


def _shotstack_evaluate(d):
    raw, complete, verified, facts = _shotstack_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "shotstack-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "shotstack-accept-unknown-code",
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



def _shotstack_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("shotstack bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "shots",
            "session")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def shotstack_plan(d):
    """تخطّط بوابة shotstack: board/licence/title/shots/session +
    width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("shotstack", _shotstack_normalise,
                      _shotstack_evaluate, d)


shotstack_check = _gate_check_fn(
    "shotstack", "a", _shotstack_evaluate,
    "shotstack_coverage",
    doc="تتحقق من قاموس :func:`shotstack_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


shotstack_report = _gate_report_fn(
    "shotstack", shotstack_check,
    doc="نتيجة البوابة + عدّات لكل كود لمكدّس نسخ لقطات.")


def shotstack_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة shotstack
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = shotstack_check(plan)
    lines = ["shotstack: %d error(s), %d warning(s), "
             "shotstack_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["shotstack_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def shotstack_coverage():
    """ضمانات shotstack العشر، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (نسخ كل لقطة مكدّس لا يتغيّر بأرقام متسلسلة
    وإطارات فريدة وبصمة محتوى معادة حرفيًا، نسخة
    واحدة معتمدة صراحة لكل لقطة بمن ومتى وهي
    الأحدث وهي في القص، إطارا أول/آخر النسخة
    المعتمدة متميزان ومنها وهما طرفا القص
    المعلنان، مراجع شخصية وملابس وعالم موجودة في
    المكتبة ومتسقة لكل شخصية ما لم يُعلن تغيير
    زي، القص يدرج كل لقطة مرة بترتيبها المعلن
    ومدته الكلية تساوي المجموع المعاد، كل لقطة
    تعلن قصدها وملاحظاتها مثبّتة داخل الإطار)؛
    توليد صور/فيديو المضيف ومعاينته ثلاثية
    الأبعاد واعتماداته (MIT كما دوّنها القلم،
    عقد فقط) تبقى خارجًا."""
    return _gate_coverage(SHOTSTACK_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SHOTSTACK_GUARANTEES])


def _handler(payload):
    """حكم film.shotstack على حزمة معلنة.

    بحمولة فيها title وshots بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("shotstack needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("shots") is None:
            raise ValueError(
                "shotstack needs rendered, or "
                "title+shots")
        bundle["rendered"] = shotstack_compile(
            bundle["title"], bundle["shots"],
            bundle.get("session"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = shotstack_report(shotstack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد مكدّس نسخ لقطات باعتماد صريح محليًا: نسخ كل لقطة مكدّس لا يتغيّر بأرقام متسلسلة وإطارات فريدة وبصمة محتوى معاد حسابها حرفيًا، ونسخة واحدة بالضبط لكل لقطة معتمدة صراحة بمن ومتى وهي أحدث نسخة وهي النسخة في القص، وإطارا أول وآخر النسخة المعتمدة متميزان وينتميان إليها وهما طرفا القص المعلنان، ومراجع الشخصية والملابس والعالم موجودة في مكتبة المراجع ومتسقة لكل شخصية ما لم يُعلن تغيير زي، والقص يدرج كل لقطة مرة واحدة بترتيبها المعلن ومدته الكلية تساوي المجموع المعاد حسابه وقائمة القص معادة، وكل لقطة تعلن قصدها وأي ملاحظة مثبّتة داخل الإطار بإحداثيات 0..1 وملحوظة، والاستوديو محلي أولًا غير مدفوع برخصة متساهلة ومشاريعه واعتماداته على الجهاز، ولوحة اللقطات مصيّرة محليًا فعلًا مبصومة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (shotstack shot version stacks immutable hash explicit approval endpoints references cutlist feedback ship auditable)',
        'board{name}, licence, title, shots, session?, width?, height?, rendered? | title+shots, accepted?'),
}
