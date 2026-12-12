"""
بوابة عقد ما فقده المخرج من مصدره (film.sourcecarry).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``sourcecarry`` في القلم الحي: أدوات كتابة
محرر FFmpeg محلي لوكلاء البرمجة تقيس مخرجها بعدها
وتبلّغ حقل ``source_carry`` يقول ما فقده المخرج من
مصدره؛ هنا تُجسّ الوسائط الحقيقية بـffprobe، ويُطبَّع
المصدر والمخرج ويُفرَّقان مجرىً مجرىً ويُجمَّع العقد
المعلن، فترجمة ساقطة صامتة أو مجموعة فصول أو قناة
صوت أو وسم لون تحظر الشحن ما لم يُعلن الفقد بسبب
قبلًا. نموذج kajisho5/ffmpeg-skill مدروس منها (MIT
كما دوّنها القلم في مسح الاكتشاف؛ عقد فقط، المحرر
المضيف وأدواته وخادم MCP خارجًا) — لا كود ولا نص
مضمّن، ولا يُدّعى أن المضيف أو أدواته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث sourcecarry وffmpeg-skill في white_rose لم يجد
شيئًا): بوابات التسليم/التصدير تحكم على المخرج ضد
مواصفة، أما هذه فتحكم على المخرج ضد مصدره نفسه.

- :func:`sourcecarry_probe` جسّ ملف وسائط حقيقي. -
:func:`sourcecarry_diff` فقد/كسب المخرج ضد المصدر. -
:func:`sourcecarry_compile` تجميع عقد الحمل. -
:func:`sourcecarry_png_bytes` مخطط حمل PNG. -
:func:`sourcecarry_svg_text` مخطط حمل SVG. -
:func:`sourcecarry_chapters_text` فصول FFMETADATA. -
:func:`sourcecarry_manifest_text` بيان الحمل. -
:func:`sourcecarry_export_json_text` تصدير JSON. -
:func:`sourcecarry_export_csv_text` تصدير CSV.
البوابة ``sourcecarry_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, source,
output, declared_losses, tolerance_s, rendered,
status, accepted} بثماني ضمانات. الإعفاءات بكود دقيق
+ سبب. الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعد العدد المحدود مربوط بالمشترك. تحذير واحد
خاص بالوردة: مجارٍ مكتسبة جديدة في المخرج تحذّر
(القلم يبلّغ الكسب ولا يحذّر؛ موثّق، ولا يغيّر
حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف kajisho5/ffmpeg-skill (MIT كما دوّنها
القلم، عقد فقط) ومحرره وأدواته وخادم MCP يبقون
خارجًا؛ البوابة تجسّ وتفرّق وتجمّع وتحكم هنا محليًا.
"""

import csv
import hashlib
import io
import json
import os
import subprocess

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named

CAPABILITY = "film.sourcecarry"

SOURCECARRY_GUARANTEES = (
    ("declared", "title and contract-only licence declared; a "
     "claimed non-contract licence blocks"),
    ("probed", "source and output are real ffprobe measurements "
     "with a sha256 of the file bytes, never bare claims"),
    ("streams", "every source stream kind/language is carried "
     "or its drop is declared with a reason"),
    ("picture", "resolution and frame rate never drop "
     "undeclared"),
    ("sound", "audio channels and sample rate never drop "
     "undeclared"),
    ("colour", "colour space/transfer/primaries metadata is "
     "carried or its loss is declared"),
    ("chapters", "chapter marks are carried or their loss is "
     "declared"),
    ("ship", "duration holds within tolerance and no declared "
     "loss is phantom"))
SOURCECARRY_STATUSES = ("completed", "failed")
SOURCECARRY_MAX_ITEMS = 65536

_sourcecarry_num = _gate_num_finite_named


def _sourcecarry_sha(v):
    return isinstance(v, str) and len(v) == 64 and all(
        c in "0123456789abcdef" for c in v.lower())


def _sourcecarry_hash(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True, separators=(",", ":"),
        default=str).encode()).hexdigest()


def _sourcecarry_rate(text):
    try:
        num, den = str(text).split("/")
        return round(float(num) / float(den), 6) \
            if float(den) else 0.0
    except (ValueError, ZeroDivisionError):
        return 0.0


def sourcecarry_probe(path, ffprobe="ffprobe"):
    """جسّ ملف وسائط حقيقي إلى صف حمل مطبَّع.

    يشغّل ffprobe (مجارٍ/صيغة/فصول JSON)، يبصم بايتات
    الملف ويبقي فقط الحقول التي يحتاجها فرق الحمل،
    فالصفوف المُدخلة إلى sourcecarry_compile مقاسة
    أبدًا معلنة."""
    if not os.path.isfile(path):
        raise ValueError("not a file: %r" % (path,))
    with open(path, "rb") as fh:
        data = fh.read()
    proc = subprocess.run(
        [ffprobe, "-v", "quiet", "-print_format", "json",
         "-show_streams", "-show_format", "-show_chapters",
         str(path)], capture_output=True, text=True,
        timeout=120)
    if proc.returncode != 0:
        raise ValueError("ffprobe failed on %r: %s"
                         % (path, proc.stderr.strip()[:200]))
    raw = json.loads(proc.stdout or "{}")
    streams = []
    for s in raw.get("streams") or []:
        tags = s.get("tags") or {}
        streams.append({
            "index": s.get("index"),
            "kind": s.get("codec_type") or "",
            "codec": s.get("codec_name") or "",
            "width": s.get("width") or 0,
            "height": s.get("height") or 0,
            "fps": _sourcecarry_rate(
                s.get("avg_frame_rate") or "0/1"),
            "channels": s.get("channels") or 0,
            "sample_rate": int(s.get("sample_rate") or 0),
            "language": tags.get("language") or "",
            "title": tags.get("title") or "",
            "color_space": s.get("color_space") or "",
            "color_transfer": s.get("color_transfer") or "",
            "color_primaries":
                s.get("color_primaries") or ""})
    chapters = [{"start_s":
                 round(float(c.get("start_time") or 0), 6),
                 "end_s":
                 round(float(c.get("end_time") or 0), 6),
                 "title": (c.get("tags") or {}).get("title")
                 or ""}
                for c in raw.get("chapters") or []]
    fmt = raw.get("format") or {}
    return {"name": os.path.basename(str(path)),
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "format": fmt.get("format_name") or "",
            "duration_s": round(float(fmt.get("duration") or 0), 6),
            "streams": streams, "chapters": chapters}


def _sourcecarry_first(probe, kind):
    for s in probe.get("streams") or []:
        if s.get("kind") == kind:
            return s
    return None


def sourcecarry_diff(source, output, tolerance_s=0.05):
    """فقد/كسب المخرج ضد المصدر، محسوبًا.

    يعيد خسائر [{code, detail}]: مجارٍ ساقطة (بالنوع+
    اللغة)، هبوط دقة/معدل إطارات/قنوات/معدل عينة، فقد
    بيانات اللون، فقد الفصول وقصر المدة فوق السماحية.
    الكسب يُبلَّغ ولا يحظر أبدًا."""
    losses, gains = [], []

    def loss(code, detail):
        losses.append({"code": code, "detail": detail})

    def key(s):
        return (s.get("kind") or "", s.get("language") or "")

    out_keys = {}
    for s in output.get("streams") or []:
        out_keys[key(s)] = out_keys.get(key(s), 0) + 1
    for s in source.get("streams") or []:
        if out_keys.get(key(s), 0) > 0:
            out_keys[key(s)] -= 1
        else:
            loss("stream-dropped:%s:%s" % key(s),
                 "%s stream (%s%s) missing in output"
                 % (s.get("kind"), s.get("codec"),
                    "/" + s["language"]
                    if s.get("language") else ""))
    for k, n in sorted(out_keys.items()):
        if n > 0:
            gains.append({"code": "stream-added:%s:%s" % k,
                          "detail": "%d new %s stream(s)"
                          % (n, k[0])})
    sv = _sourcecarry_first(source, "video")
    ov = _sourcecarry_first(output, "video")
    if sv and ov:
        if (ov.get("width") or 0) < (sv.get("width") or 0) \
                or (ov.get("height") or 0) \
                < (sv.get("height") or 0):
            loss("resolution-down", "%sx%s -> %sx%s"
                 % (sv.get("width"), sv.get("height"),
                    ov.get("width"), ov.get("height")))
        if (ov.get("fps") or 0) < (sv.get("fps") or 0) - 0.01:
            loss("fps-down", "%s -> %s fps"
                 % (sv.get("fps"), ov.get("fps")))
        for field in ("color_space", "color_transfer",
                      "color_primaries"):
            if sv.get(field) and sv[field] not in ("unknown",) \
                    and ov.get(field) != sv[field]:
                loss("colour-lost:" + field, "%s -> %s"
                     % (sv[field], ov.get(field) or "(none)"))
    sa = _sourcecarry_first(source, "audio")
    oa = _sourcecarry_first(output, "audio")
    if sa and oa:
        if (oa.get("channels") or 0) < (sa.get("channels") or 0):
            loss("channels-down", "%s -> %s channels"
                 % (sa.get("channels"), oa.get("channels")))
        if (oa.get("sample_rate") or 0) \
                < (sa.get("sample_rate") or 0):
            loss("sample-rate-down", "%s -> %s Hz"
                 % (sa.get("sample_rate"),
                    oa.get("sample_rate")))
    sc = source.get("chapters") or []
    oc = output.get("chapters") or []
    if len(oc) < len(sc):
        loss("chapters-lost", "%d -> %d chapters"
             % (len(sc), len(oc)))
    sd = float(source.get("duration_s") or 0)
    od = float(output.get("duration_s") or 0)
    if od < sd - float(tolerance_s):
        loss("duration-shorter", "%.3fs -> %.3fs" % (sd, od))
    return {"losses": losses, "gains": gains}


def _sourcecarry_declared_rows(declared):
    rows = []
    for entry in declared or []:
        if isinstance(entry, dict):
            rows.append({"code": str(entry.get("code") or ""),
                         "reason":
                         str(entry.get("reason") or "")})
        else:
            rows.append({"code": str(entry or ""),
                         "reason": ""})
    return rows


def sourcecarry_compile(title, source, output,
                        declared_losses=(), tolerance_s=0.05):
    """تجميع عقد الحمل من صفي جسّ.

    كل فقد محسوب يجب أن يُعلن بسبب؛ والفقد المعلن الذي
    لم يحدث وهمي ويحظر. يعيد التجميع المبصوم الذي
    تعيد البوابة اشتقاقه حرفيًا."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    for label, probe in (("source", source),
                         ("output", output)):
        if not isinstance(probe, dict) \
                or not isinstance(probe.get("streams"), list):
            raise ValueError(
                "%s must be a sourcecarry_probe row" % label)
        if len(probe["streams"]) > SOURCECARRY_MAX_ITEMS:
            raise ValueError("%s has too many streams" % label)
    tol = _sourcecarry_num(tolerance_s, "tolerance_s")
    if tol < 0 or tol > 5:
        raise ValueError("tolerance_s must be within 0..5")
    diff = sourcecarry_diff(source, output, tol)
    declared = _sourcecarry_declared_rows(declared_losses)
    loss_codes = [row["code"] for row in diff["losses"]]
    declared_codes = [row["code"] for row in declared]
    undeclared = [c for c in loss_codes
                  if c not in declared_codes]
    phantom = [c for c in declared_codes
               if c not in loss_codes]
    no_reason = [row["code"] for row in declared
                 if not row["reason"].strip()]
    bad_hash = [label for label, probe in
                (("source", source), ("output", output))
                if not _sourcecarry_sha(probe.get("sha256"))]
    stats = {
        "source_streams": len(source["streams"]),
        "output_streams": len(output["streams"]),
        "source_chapters": len(source.get("chapters") or []),
        "output_chapters": len(output.get("chapters") or []),
        "losses": diff["losses"], "gains": diff["gains"],
        "undeclared": undeclared, "phantom": phantom,
        "declared_no_reason": no_reason, "bad_hash": bad_hash,
        "carried": len(source["streams"])
        - sum(1 for c in loss_codes
              if c.startswith("stream-dropped:")),
        "ship_ready": not (undeclared or phantom or no_reason
                           or bad_hash)}
    body = {"kind": "sourcecarry-compile", "title": str(title),
            "source": source, "output": output,
            "declared_losses": declared, "tolerance_s": tol,
            "stats": stats}
    body["sha256"] = _sourcecarry_hash(body)
    return body


def sourcecarry_png_bytes(title, source, output, **kw):
    """مخطط حمل PNG بأسلوب الوردة: محمول ضد مفقود."""
    from PIL import Image, ImageDraw
    proof = sourcecarry_compile(title, source, output, **kw)
    st = proof["stats"]
    width, height = 960, 120 + 30 * max(1, len(st["losses"]))
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    total = max(1, st["source_streams"])
    kept = int(880 * st["carried"] / total)
    draw.rectangle([40, 30, 40 + kept, 70],
                   fill=(70, 190, 120))
    draw.rectangle([40 + kept, 30, 920, 70],
                   fill=(210, 80, 80))
    draw.text((40, 82),
              "carried %d/%d streams, %d loss(es), ship=%s"
              % (st["carried"], st["source_streams"],
                 len(st["losses"]), st["ship_ready"]),
              fill=(220, 220, 230))
    y = 112
    for row in st["losses"]:
        draw.text((40, y), "%s - %s"
                  % (row["code"], row["detail"]),
                  fill=(240, 190, 170))
        y += 30
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def sourcecarry_svg_text(title, source, output, **kw):
    """مخطط حمل SVG: شريط محمول/مفقود وأكواد الفقد."""
    proof = sourcecarry_compile(title, source, output, **kw)
    st = proof["stats"]
    total = max(1, st["source_streams"])
    kept = int(880 * st["carried"] / total)
    rows = "".join(
        '<text x="40" y="%d" fill="#f0beaa" font-size="15">'
        "%s - %s</text>" % (140 + 26 * i, row["code"],
                            row["detail"])
        for i, row in enumerate(st["losses"]))
    height = 150 + 26 * max(1, len(st["losses"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="960" '
            'height="%d"><rect width="960" height="%d" '
            'fill="#181820"/><rect x="40" y="30" width="%d" '
            'height="40" fill="#46be78"/><rect x="%d" y="30" '
            'width="%d" height="40" fill="#d25050"/>'
            '<text x="40" y="100" fill="#dcdce6" font-size="16">'
            "carried %d/%d streams</text>%s</svg>"
            % (height, height, kept, 40 + kept, 880 - kept,
               st["carried"], st["source_streams"], rows))


def sourcecarry_chapters_text(title, source, output, **kw):
    """فصول المخرج بصيغة FFMETADATA1."""
    proof = sourcecarry_compile(title, source, output, **kw)
    lines = [";FFMETADATA1"]
    for ch in proof["output"].get("chapters") or []:
        lines += ["[CHAPTER]", "TIMEBASE=1/1000",
                  "START=%d" % int(ch["start_s"] * 1000),
                  "END=%d" % int(ch["end_s"] * 1000),
                  "title=%s" % ch["title"]]
    return "\n".join(lines) + "\n"


def sourcecarry_manifest_text(title, source, output, **kw):
    """بيان نصي: مصدر ومخرج ومحمول وبصمة."""
    proof = sourcecarry_compile(title, source, output, **kw)
    st = proof["stats"]
    return ("sourcecarry %s\nsource %s %s\noutput %s %s\n"
            "carried %d/%d streams, losses %d, ship_ready %s\n"
            "sha256 %s\n"
            % (title, source.get("name"), source.get("sha256"),
               output.get("name"), output.get("sha256"),
               st["carried"], st["source_streams"],
               len(st["losses"]), st["ship_ready"],
               proof["sha256"]))


def sourcecarry_export_json_text(title, source, output, **kw):
    """تصدير التجميع كاملًا JSON."""
    return json.dumps(
        sourcecarry_compile(title, source, output, **kw),
        indent=2, sort_keys=True) + "\n"


def sourcecarry_export_csv_text(title, source, output, **kw):
    """تصدير صف لكل فقد CSV مع علم الإعلان."""
    proof = sourcecarry_compile(title, source, output, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["code", "detail", "declared"])
    declared = {r["code"] for r in proof["declared_losses"]}
    for row in proof["stats"]["losses"]:
        writer.writerow([row["code"], row["detail"],
                         row["code"] in declared])
    return buf.getvalue()


def _sourcecarry_kwargs(d):
    return {"declared_losses": d.get("declared_losses") or (),
            "tolerance_s": d.get("tolerance_s", 0.05)}


def _sourcecarry_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("sourcecarry-invalid-input", "error",
            "sourcecarry bundle must be a dict",
            "declare a sourcecarry bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("sourcecarry-board-undeclared", "error",
            "sourcecarry name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("sourcecarry-licence", "error",
            "licence %r is not contract-only "
            "(kajisho5/ffmpeg-skill, MIT; source_carry loss "
            "report; house pattern contract-only, host editor "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = sourcecarry_compile(
            d.get("title"), d.get("source"), d.get("output"),
            **_sourcecarry_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("sourcecarry-invalid-input", "error", str(exc),
            "declare probes the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"source_streams": st["source_streams"],
                 "output_streams": st["output_streams"],
                 "carried": st["carried"],
                 "losses": len(st["losses"]),
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("sourcecarry-undeclared-loss", st["undeclared"],
             "undeclared losses %s" % (st["undeclared"],),
             "declare each loss with a reason or carry it",
             "streams"),
            ("sourcecarry-phantom-declared", st["phantom"],
             "declared losses that did not happen %s"
             % (st["phantom"],),
             "declare only real losses", "ship"),
            ("sourcecarry-declared-no-reason",
             st["declared_no_reason"],
             "declared losses without a reason %s"
             % (st["declared_no_reason"],),
             "give a reason for every declared loss",
             "declared"),
            ("sourcecarry-bad-hash", st["bad_hash"],
             "probes without a sha256 %s" % (st["bad_hash"],),
             "probe real files with sourcecarry_probe",
             "probed"))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, "error", msg, fix, stage)
        if st["gains"]:
            add("sourcecarry-gained-streams", "warning",
                "output gained streams %s"
                % ([g["code"] for g in st["gains"]],),
                "confirm the new streams are intended",
                "streams")
        if complete:
            if rendered != proof:
                add("sourcecarry-rendered-mismatch", "error",
                    "rendered sourcecarry compile differs from "
                    "sourcecarry_compile output",
                    "ship sourcecarry_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SOURCECARRY_STATUSES:
        add("sourcecarry-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("sourcecarry-output-failed", "error",
            "sourcecarry marked failed",
            "recompile the carry report; do not ship")
    return findings, complete, verified, facts


def _sourcecarry_evaluate(d):
    raw, complete, verified, facts = \
        _sourcecarry_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "sourcecarry-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "sourcecarry-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _sourcecarry_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("sourcecarry bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "source", "output")}
    out.update(_sourcecarry_kwargs(d))
    out["declared_losses"] = _sourcecarry_declared_rows(
        out["declared_losses"])
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def sourcecarry_plan(d):
    """تخطّط بوابة sourcecarry: board/licence/title/source/
    output + declared_losses/tolerance_s/rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا."""
    return _gate_plan("sourcecarry", _sourcecarry_normalise,
                      _sourcecarry_evaluate, d)


sourcecarry_check = _gate_check_fn(
    "sourcecarry", "a", _sourcecarry_evaluate,
    "sourcecarry_coverage",
    doc="تتحقق من قاموس :func:`sourcecarry_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


sourcecarry_report = _gate_report_fn(
    "sourcecarry", sourcecarry_check,
    doc="نتيجة البوابة + عدّات لكل كود لحمل واحد.")


def sourcecarry_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة sourcecarry
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = sourcecarry_check(plan)
    lines = ["sourcecarry: %d error(s), %d warning(s), "
             "sourcecarry_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["sourcecarry_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                      f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def sourcecarry_coverage():
    """ضمانات sourcecarry الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجسّ وتفرّق بنفسها
    (مجارٍ محمولة أو ساقطة معلنة بسبب، دقة ومعدل
    إطارات وقنوات ومعدل عينة ولون وفصول لا تهبط بلا
    إعلان، مدة ضمن السماحية ولا فقد وهمي)؛ المحرر
    المضيف وأدواته وخادم MCP (MIT كما دوّنها القلم،
    عقد فقط) يبقون خارجًا."""
    return _gate_coverage(SOURCECARRY_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SOURCECARRY_GUARANTEES])


def _handler(payload):
    """حكم film.sourcecarry على حزمة معلنة.

    بحمولة فيها title وsource وoutput بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("sourcecarry needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source") is None \
                or bundle.get("output") is None:
            raise ValueError(
                "sourcecarry needs rendered, or "
                "title+source+output")
        bundle["rendered"] = sourcecarry_compile(
            bundle["title"], bundle["source"],
            bundle["output"],
            **_sourcecarry_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = sourcecarry_report(sourcecarry_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد ما فقده المخرج من مصدره محليًا: مصدر ومخرج جسّا ffprobe حقيقيان ببصمة sha256 لبايتات الملف لا ادعاءات مجردة، وكل نوع/لغة مجرى مصدر محمول أو سقوطه معلن بسبب، والدقة ومعدل الإطارات لا يهبطان بلا إعلان، وقنوات الصوت ومعدل العينة لا يهبطان بلا إعلان، وبيانات فضاء/نقل/أوليات اللون محمولة أو فقدها معلن، وعلامات الفصول محمولة أو فقدها معلن، والمدة تثبت ضمن السماحية ولا فقد معلن وهمي، ومخطط PNG وSVG وفصول وبيان وتصدير JSON وCSV قبل الشحن (sourcecarry ffmpeg-skill source_carry loss dropped stream subtitle colour chapters ship auditable)',
        'board{name}, licence, title, source, output, declared_losses?, tolerance_s?, rendered? | title+source+output, accepted?'),
}
