"""
بوابة اعتمادين قبل دفع ثمن التصيير النهائي وقتًا
(film.twogate): اعتماد الشكل ثم الأنيماتيك.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``twogate`` في القلم الحي (run225): نموذج
bypshkn/emaki (MIT موثّقة ببحث ويب 2026-12-12 كما
دوّنها القلم، عقد فقط) — مهارة تكتب فيديو حركة
قصيرًا بالكود كله: موجز ومفهوم وشكل، وبوابة أولى
إطارات أسلوب 3-5 لحظات بجودة نهائية، وأنيماتيك
بنصف الحجم مع مزيج الصوت الحقيقي وفحص آلي ونقد
مستقل، وبوابة ثانية، ثم تصيير 1080p النهائي؛
وضع sketch يتخطى البوابتين لاختبار أسلوب سريع.
قاعدة ضد العرض الشرائحي: لقطة واحدة متصلة يعيش
فيها عنصر حامل طوال الفيلم ويتحول إيقاعًا
بإيقاع. هنا تُعاد حسابات بلاط الإيقاعات وسلسلة
الحامل وحصة التحول وبصمات إطارات الأسلوب وترتيب
البوابات ونصف حجم الأنيماتيك ومدته ومحاذاة
شبكة الموسيقى وأعداد إطارات النهائي محليًا،
وتُصيَّر لوحة البوابات محليًا. كاتب الكود
والمُصيِّر المضيف يبقيان خارجًا؛ التصيير معلن
محلي غير مدفوع. لا كود ولا نص منسوخ، ولا يُدّعى
أن المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.gxinspect`` تفحص مجموعة مشاهد
معلنة، و``film.stagegate`` بوابات مراحل؛
twogate تحكم الاعتمادين البشريين واستمرارية
الحامل التي تمنع فيلم الكود من أن يصير عرض
شرائح.

- :func:`twogate_beat_hash` بصمة إيقاع معادة.
- :func:`twogate_model_hash` بصمة نموذج معادة.
- :func:`twogate_frame_hash` بصمة إطار أسلوب معادة.
- :func:`twogate_beat_rows` صفوف إيقاعات معادة.
- :func:`twogate_transform_share` حصة تحول الحامل.
- :func:`twogate_compile` تجميع الجلسة وحكمها.
- :func:`twogate_png_bytes` لوحة البوابات.
- :func:`twogate_svg_text` ملخص SVG.
- :func:`twogate_manifest_text` بيان البوابات.
- :func:`twogate_export_json_text` تصدير JSON.
- :func:`twogate_export_csv_text` تصدير CSV.
- :func:`twogate_demo_bundle` حزمة العرض الواقعية.
البوابة ``twogate_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, beats,
session, width, height, rendered, status,
accepted} بعشر ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك. تحذير
واحد خاص بالوردة: وضع sketch يتخطى الاعتمادين
فتحذّر البوابة (القلم لا تحذير عنده؛ موثّق، ولا
يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف bypshkn/emaki (MIT كما دوّنها
القلم، عقد فقط) وكاتب كوده ومُصيِّره واعتماداته
تبقى خارجًا؛ البوابة تحسب وتصيّر وتحكم هنا
محليًا.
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

CAPABILITY = "film.twogate"

TWOGATE_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("brief", "10-120 s, aspect 9:16/16:9/1:1, known kind, "
     "mode full or sketch"),
    ("concept", "carrier, camera path and a design file "
     "(palette/type/light/easing) where every decision "
     "says why"),
    ("beats", "at least four beats tiling the duration, "
     "starts on the music grid, carrier chain unbroken "
     "(each beat starts where the last carrier ended)"),
    ("carrier", "anti-slideshow recomputed: at least 70% "
     "of beats transform the carrier, no slide/fade-only "
     "transition"),
    ("gate1", "3-5 style frames at final quality inside "
     "their beats, hashes recompute, approved before the "
     "animatic (full mode)"),
    ("animatic", "half the final size, real sound mix "
     "hash, full duration, automated QA and critic pass"),
    ("gate2", "approved after the animatic and before the "
     "final render (full mode); sketch mode declares its "
     "single preview instead"),
    ("render", "local unpaid final at 1080-class size, "
     "fps in 24/25/30/60, frames recompute"),
    ("ship", "the compile is shipped verbatim and hashed; "
     "model hash recomputes"))
TWOGATE_STATUSES = ("completed", "failed")
TWOGATE_MAX_ITEMS = 65536
TWOGATE_KINDS = ("promo", "explainer", "kinetic", "data",
                 "dua", "lyric")
TWOGATE_ASPECTS = ("9:16", "16:9", "1:1")
TWOGATE_MODES = ("full", "sketch")
TWOGATE_TRANSFORMS = ("morph", "write", "become", "unfold",
                      "grow", "split", "orbit", "trace")
TWOGATE_FPS = (24, 25, 30, 60)
TWOGATE_MIN_TRANSFORM_SHARE = 0.7

_twogate_num = _gate_num_finite_named
_twogate_hash = _gate_hash


def twogate_beat_hash(beat):
    b = beat if isinstance(beat, dict) else {}
    return _twogate_hash({k: b.get(k) for k in
                  ("name", "start_s", "end_s",
                   "carrier_from", "carrier_to",
                   "transform", "transition")})


def twogate_model_hash(title, beats):
    return _twogate_hash({"title": str(title or ""),
                  "beats": [twogate_beat_hash(b)
                            for b in beats or []]})


def twogate_frame_hash(beat, time_s):
    """Recomputed style-frame hash for one beat moment."""
    return _twogate_hash({"beat": twogate_beat_hash(beat),
                  "time_s": time_s})


def twogate_beat_rows(beats):
    rows = []
    for b in beats or []:
        if not isinstance(b, dict):
            continue
        try:
            start = _twogate_num(b.get("start_s"), "start_s")
            end = _twogate_num(b.get("end_s"), "end_s")
        except (ValueError, TypeError):
            start, end = 0.0, 0.0
        rows.append({
            "name": str(b.get("name") or ""),
            "start_s": start, "end_s": end,
            "duration_s": round(end - start, 6),
            "carrier_from": str(b.get("carrier_from") or ""),
            "carrier_to": str(b.get("carrier_to") or ""),
            "transform": str(b.get("transform") or ""),
            "transition": str(b.get("transition") or ""),
            "hash": twogate_beat_hash(b)})
    return rows


def twogate_transform_share(beats):
    """Share of beats whose carrier really transforms."""
    rows = twogate_beat_rows(beats)
    if not rows:
        return 0.0
    good = sum(1 for r in rows
               if r["transform"] in TWOGATE_TRANSFORMS
               and r["carrier_from"] != r["carrier_to"])
    return round(good / len(rows), 6)


def twogate_compile(title, beats, session=None,
                    width=540, height=960):
    """Compile one twogate session: brief, concept, beats,
    carrier, gate1, animatic, gate2 and final render."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(beats, list) or not beats:
        raise ValueError("beats must be a non-empty list")
    if len(beats) > TWOGATE_MAX_ITEMS:
        raise ValueError("too many beats")
    width = int(_twogate_num(width, "width"))
    height = int(_twogate_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")
    se = session if isinstance(session, dict) else {}
    rows = twogate_beat_rows(beats)

    brief = se.get("brief") if isinstance(
        se.get("brief"), dict) else {}
    brief_p = []
    try:
        duration = _twogate_num(brief.get("duration_s"),
                                "duration_s")
        if not 10.0 <= duration <= 120.0:
            brief_p.append("duration-outside-10-120")
    except (ValueError, TypeError):
        duration = 0.0
        brief_p.append("bad-duration")
    if str(brief.get("aspect") or "") not in TWOGATE_ASPECTS:
        brief_p.append("bad-aspect")
    if str(brief.get("kind") or "") not in TWOGATE_KINDS:
        brief_p.append("bad-kind")
    mode = str(brief.get("mode") or "")
    if mode not in TWOGATE_MODES:
        brief_p.append("bad-mode")

    concept = se.get("concept") if isinstance(
        se.get("concept"), dict) else {}
    concept_p = []
    if not str(concept.get("carrier") or "").strip():
        concept_p.append("no-carrier")
    if not str(concept.get("camera_path") or "").strip():
        concept_p.append("no-camera-path")
    design = concept.get("design") if isinstance(
        concept.get("design"), dict) else {}
    for key in ("palette", "type", "light", "easing"):
        entry = design.get(key)
        if not isinstance(entry, dict) \
                or not str(entry.get("value") or "").strip() \
                or not str(entry.get("why") or "").strip():
            concept_p.append("design-without-why:" + key)
    try:
        bpm = _twogate_num(concept.get("bpm"), "bpm")
        if not 40.0 <= bpm <= 240.0:
            concept_p.append("bpm-out-of-range")
            bpm = 0.0
    except (ValueError, TypeError):
        bpm = 0.0
        concept_p.append("bad-bpm")

    beats_p, carrier_p = [], []
    names = [r["name"] for r in rows]
    if len(rows) < 4 or len(rows) != len(beats) \
            or not all(names) \
            or len(names) != len(set(names)):
        beats_p.append("bad-beats")
    grid = 60.0 / bpm if bpm else 0.0
    prev = None
    for row in rows:
        if row["duration_s"] <= 0:
            beats_p.append("bad-span:" + row["name"])
        if prev is not None \
                and abs(row["start_s"] - prev["end_s"]) > 1e-6:
            beats_p.append("beats-do-not-tile:" + row["name"])
        if grid and abs(row["start_s"] / grid
                        - round(row["start_s"] / grid)) > 0.02:
            beats_p.append("off-music-grid:" + row["name"])
        if prev is not None and row["carrier_from"] \
                != prev["carrier_to"]:
            beats_p.append("carrier-chain-broken:"
                           + row["name"])
        if row["transition"] in ("slide", "fade", "cut"):
            carrier_p.append("slideshow-transition:"
                             + row["name"])
        prev = row
    if rows and (abs(rows[0]["start_s"]) > 1e-6
                 or abs(rows[-1]["end_s"] - duration) > 1e-6):
        beats_p.append("beats-do-not-cover-duration")
    share = twogate_transform_share(beats)
    if share < TWOGATE_MIN_TRANSFORM_SHARE:
        carrier_p.append("transform-share-below-70pct")

    by_name = {r["name"]: b for r, b in zip(rows, beats)
               if isinstance(b, dict)}
    frames = [f for f in se.get("style_frames") or []
              if isinstance(f, dict)]
    gate1 = se.get("gate1") if isinstance(
        se.get("gate1"), dict) else {}
    gate1_p = []
    if mode == "full":
        if not 3 <= len(frames) <= 5:
            gate1_p.append("style-frames-not-3-to-5")
        for frame in frames:
            bname = str(frame.get("beat") or "")
            beat = by_name.get(bname)
            if beat is None:
                gate1_p.append("frame-unknown-beat:" + bname)
                continue
            if str(frame.get("quality") or "") != "final":
                gate1_p.append("frame-not-final-quality:"
                               + bname)
            try:
                at = _twogate_num(frame.get("time_s"), "time_s")
                inside = _twogate_num(beat.get("start_s"),
                                      "s") <= at \
                    <= _twogate_num(beat.get("end_s"), "e")
            except (ValueError, TypeError):
                at, inside = None, False
            if not inside:
                gate1_p.append("frame-outside-beat:" + bname)
            elif str(frame.get("sha256") or "") != \
                    twogate_frame_hash(beat,
                                       frame.get("time_s")):
                gate1_p.append("frame-hash-mismatch:" + bname)
        if gate1.get("approved") is not True:
            gate1_p.append("gate1-not-approved")

    render = se.get("render") if isinstance(
        se.get("render"), dict) else {}
    animatic = se.get("animatic") if isinstance(
        se.get("animatic"), dict) else {}
    animatic_p = []
    try:
        fw = _twogate_num(render.get("width"), "width")
        fh = _twogate_num(render.get("height"), "height")
        aw = _twogate_num(animatic.get("width"), "width")
        ah = _twogate_num(animatic.get("height"), "height")
        half_ok = abs(aw * 2 - fw) <= 2 and abs(ah * 2 - fh) <= 2
    except (ValueError, TypeError):
        fw = fh = 0.0
        half_ok = False
    if mode == "full" and not half_ok:
        animatic_p.append("animatic-not-half-size")
    if mode == "full":
        if not str(animatic.get("sound_mix_sha256")
                   or "").strip():
            animatic_p.append("no-real-sound-mix")
        try:
            if abs(_twogate_num(animatic.get("duration_s"),
                        "duration_s") - duration) > 1e-6:
                animatic_p.append("animatic-duration-mismatch")
        except (ValueError, TypeError):
            animatic_p.append("animatic-duration-mismatch")
        if animatic.get("qa_pass") is not True:
            animatic_p.append("animatic-qa-not-passed")
        if animatic.get("critic_pass") is not True:
            animatic_p.append("animatic-critic-not-passed")

    gate2 = se.get("gate2") if isinstance(
        se.get("gate2"), dict) else {}
    gate2_p = []
    try:
        t1 = _twogate_num(gate1.get("approved_at"),
                          "approved_at")
        ta = _twogate_num(animatic.get("at"), "at")
        t2 = _twogate_num(gate2.get("approved_at"),
                          "approved_at")
        tf = _twogate_num(render.get("at"), "at")
        order_ok = t1 < ta < t2 < tf
    except (ValueError, TypeError):
        order_ok = False
    if mode == "full":
        if gate2.get("approved") is not True:
            gate2_p.append("gate2-not-approved")
        if not order_ok:
            gate2_p.append("gate-order-broken")
    elif mode == "sketch":
        if not str(se.get("sketch_preview") or "").strip():
            gate2_p.append("sketch-without-preview")

    render_p = []
    if str(render.get("backend") or "") != "local" \
            or render.get("local") is not True \
            or render.get("paid") or render.get("cloud"):
        render_p.append("render-not-local-unpaid")
    if max(fw, fh) < 1080:
        render_p.append("final-not-1080-class")
    try:
        fps = _twogate_num(render.get("fps"), "fps")
        frames_total = int(_twogate_num(render.get("frames"),
                                "frames"))
        frames_ok = fps in TWOGATE_FPS and frames_total \
            == int(round(duration * fps))
    except (ValueError, TypeError):
        fps, frames_total, frames_ok = 0, 0, False
    if not frames_ok:
        render_p.append("bad-final-frames")
    if str(se.get("model_sha256") or "") != \
            twogate_model_hash(title, beats):
        render_p.append("model-hash-mismatch")

    problems = {"brief": sorted(set(brief_p)),
                "concept": sorted(set(concept_p)),
                "beats": sorted(set(beats_p)),
                "carrier": sorted(set(carrier_p)),
                "gate1": sorted(set(gate1_p)),
                "animatic": sorted(set(animatic_p)),
                "gate2": sorted(set(gate2_p)),
                "render": sorted(set(render_p))}
    stats = {"beats": len(rows), "duration_s": duration,
             "mode": mode, "bpm": bpm,
             "transform_share": share,
             "style_frames": len(frames),
             "fps": fps, "frames": frames_total,
             "problems": problems,
             "twogate_ready": not any(problems.values())}
    body = {"kind": "twogate-compile", "title": str(title),
            "width": width, "height": height,
            "beats": beats, "session": se,
            "beat_rows": rows, "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        twogate_png_bytes(title, beats, session, width,
                          height, _compiled=body)).hexdigest()
    body["sha256"] = _twogate_hash(body)
    return body


def twogate_png_bytes(title, beats, session=None,
                      width=540, height=960, _compiled=None):
    """Render the gate board locally: beat timeline with
    the carrier chain and both approval gates."""
    from PIL import Image, ImageDraw
    body = _compiled or twogate_compile(
        title, beats, session, width, height)
    img = Image.new("RGB", (720, 760), (16, 14, 24))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "twogate %s" % body["title"],
              fill=(255, 255, 255))
    rows = body["beat_rows"][:8]
    total = max([r["end_s"] for r in rows] or [1.0]) or 1.0
    for i, row in enumerate(rows):
        y = 60 + i * 62
        x0 = 20 + row["start_s"] / total * 680
        x1 = 20 + row["end_s"] / total * 680
        draw.rectangle([x0, y, x1, y + 34],
                       fill=(52, 40, 92),
                       outline=(240, 240, 240))
        draw.text((x0 + 5, y + 4),
                   "%s %s" % (row["name"], row["transform"]),
                   fill=(255, 255, 255))
        draw.text((x0 + 5, y + 19),
                   "%s -> %s" % (row["carrier_from"][:16],
                                 row["carrier_to"][:16]),
                   fill=(255, 220, 120))
    st = body["stats"]
    draw.text((20, 590),
              "beats %d duration %ss bpm %s share %s"
              % (st["beats"], st["duration_s"], st["bpm"],
                 st["transform_share"]),
              fill=(255, 220, 120))
    draw.text((20, 620),
              "style_frames %d frames %d fps %s mode %s"
              % (st["style_frames"], st["frames"], st["fps"],
                 st["mode"]), fill=(160, 255, 200))
    draw.text((20, 650), "GATE1 style -> animatic -> "
              "GATE2 -> final", fill=(255, 255, 255))
    draw.text((20, 680), "twogate_ready %s"
              % st["twogate_ready"], fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _twogate_args(d):
    return (d.get("title"), d.get("beats"),
            d.get("session"),
            d.get("width", 540), d.get("height", 960))


def twogate_svg_text(title, beats, session=None, **kw):
    proof = twogate_compile(title, beats, session, **kw)
    bars = []
    for i, row in enumerate(proof["beat_rows"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="#3a2d5c"/><text x="20" y="%d" '
            'font-size="13">%s %s %s-&gt;%s</text>'
            % (30 + i * 30,
               min(600, int(row["duration_s"] * 60)),
               44 + i * 30, row["name"], row["transform"],
               row["carrier_from"], row["carrier_to"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">beats %d ready %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), proof["stats"]["beats"],
               proof["stats"]["twogate_ready"]))


def twogate_manifest_text(title, beats, session=None, **kw):
    proof = twogate_compile(title, beats, session, **kw)
    st = proof["stats"]
    lines = ["twogate %s" % title,
             "beats %d duration %ss share %s"
             % (st["beats"], st["duration_s"],
                st["transform_share"]),
             "style_frames %d frames %d fps %s mode %s"
             % (st["style_frames"], st["frames"], st["fps"],
                st["mode"]),
             "ready %s render %s sha256 %s"
             % (st["twogate_ready"], proof["render_sha256"],
                proof["sha256"])]
    return "\n".join(lines) + "\n"


def twogate_export_json_text(title, beats, session=None,
                             **kw):
    return json.dumps(twogate_compile(
        title, beats, session, **kw),
        indent=2, sort_keys=True) + "\n"


def twogate_export_csv_text(title, beats, session=None,
                            **kw):
    proof = twogate_compile(title, beats, session, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["name", "start_s", "end_s",
                     "carrier_from", "carrier_to",
                     "transform"])
    for row in proof["beat_rows"]:
        writer.writerow([row["name"], row["start_s"],
                         row["end_s"], row["carrier_from"],
                         row["carrier_to"], row["transform"]])
    return buf.getvalue()


def _twogate_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("twogate-invalid-input", "error",
            "twogate bundle must be a dict",
            "declare a twogate bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("twogate-board-undeclared", "error",
            "twogate name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("twogate-licence", "error",
            "licence %r is not contract-only "
            "(bypshkn/emaki, MIT verified 2026-12-12; "
            "style-frame gate, half-size animatic with real "
            "sound, second gate, one continuous carrier "
            "shot, sketch mode; house pattern contract-only, "
            "host renderer outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = twogate_compile(*_twogate_args(d))
    except (ValueError, TypeError) as exc:
        add("twogate-invalid-input", "error", str(exc),
            "declare beats the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"beats": st["beats"],
                 "duration_s": st["duration_s"],
                 "transform_share": st["transform_share"],
                 "style_frames": st["style_frames"],
                 "frames": st["frames"],
                 "twogate_ready": st["twogate_ready"]}
        labels = {
            "brief": ("twogate-brief",
                      "10-120 s, known aspect/kind/mode"),
            "concept": ("twogate-concept",
                        "carrier, camera path, design "
                        "decisions each with a why, bpm"),
            "beats": ("twogate-beats",
                      "four-plus beats tiling the duration "
                      "on the music grid, carrier chain "
                      "unbroken"),
            "carrier": ("twogate-carrier",
                        "70%+ carrier transforms, no "
                        "slide/fade/cut transitions"),
            "gate1": ("twogate-gate1",
                      "3-5 final-quality style frames, "
                      "hashes recomputed, approved"),
            "animatic": ("twogate-animatic",
                         "half size, real sound mix, full "
                         "duration, QA + critic pass"),
            "gate2": ("twogate-gate2",
                      "approved after animatic, before "
                      "final; sketch declares a preview"),
            "render": ("twogate-render",
                       "local unpaid 1080-class final, "
                       "frames and model hash recomputed")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        if st["mode"] == "sketch":
            add("twogate-sketch-mode", "warning",
                "sketch mode skips both approval gates; "
                "the look and animatic are unapproved",
                "run full mode before the final render",
                "gate2")
        if complete:
            if rendered != proof:
                add("twogate-rendered-mismatch", "error",
                    "rendered twogate compile differs from "
                    "twogate_compile output",
                    "ship twogate_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TWOGATE_STATUSES:
        add("twogate-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("twogate-output-failed", "error",
            "twogate marked failed",
            "re-run the gates; do not ship")
    return findings, complete, verified, facts


def _twogate_evaluate(d):
    raw, complete, verified, facts = _twogate_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "twogate-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "twogate-accept-unknown-code",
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


def _twogate_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("twogate bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "beats",
            "session")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def twogate_plan(d):
    """تخطّط بوابة twogate: board/licence/title/beats/session +
    width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("twogate", _twogate_normalise,
                      _twogate_evaluate, d)


twogate_check = _gate_check_fn(
    "twogate", "a", _twogate_evaluate,
    "twogate_coverage",
    doc="تتحقق من قاموس :func:`twogate_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


twogate_report = _gate_report_fn(
    "twogate", twogate_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def twogate_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة twogate
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = twogate_check(plan)
    lines = ["twogate: %d error(s), %d warning(s), "
             "twogate_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["twogate_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def twogate_coverage():
    """ضمانات twogate العشر، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (موجز 10-120 ثانية، حامل ومسار كاميرا
    وملف تصميم كل قرار فيه لماذا، أربعة إيقاعات
    على الأقل تبلّط المدة على شبكة الموسيقى
    وسلسلة حامل غير منقطعة، 70% على الأقل تحولات
    حامل بلا انتقالات شرائح، بوابة أولى 3-5
    إطارات أسلوب بجودة نهائية مبصومة معادًا
    ومعتمدة قبل الأنيماتيك، أنيماتيك نصف الحجم
    بمزيج صوت حقيقي ومدة كاملة وفحص ونقد، بوابة
    ثانية بعد الأنيماتيك وقبل النهائي، تصيير
    محلي غير مدفوع 1080 بإطارات وبصمة نموذج
    معادة)؛ كاتب كود المضيف ومُصيِّره واعتماداته
    (bypshkn/emaki، MIT كما دوّنها القلم، عقد
    فقط) تبقى خارجًا."""
    return _gate_coverage(TWOGATE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in TWOGATE_GUARANTEES])


def _handler(payload):
    """حكم film.twogate على حزمة معلنة.

    بحمولة فيها title وbeats بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("twogate needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("beats") is None:
            raise ValueError(
                "twogate needs rendered, or "
                "title+beats")
        bundle["rendered"] = twogate_compile(
            bundle["title"], bundle["beats"],
            bundle.get("session"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = twogate_report(twogate_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة اعتمادين قبل التصيير النهائي: موجز 10-120 ثانية بأبعاد 9:16 أو 16:9 أو 1:1 ونوع معروف ووضع full أو sketch، وحامل ومسار كاميرا وملف تصميم لوحة وخط وإضاءة وتسهيل كل قرار فيه لماذا، وأربعة إيقاعات على الأقل تبلّط المدة بداياتها على شبكة الموسيقى وسلسلة الحامل غير منقطعة كل إيقاع يبدأ حيث انتهى حامل سابقه، وضد الشرائح معاد حسابه 70% على الأقل من الإيقاعات تحوّل الحامل وبلا انتقال slide أو fade أو cut، وبوابة أولى 3-5 إطارات أسلوب بجودة نهائية داخل إيقاعاتها بصماتها معاد حسابها ومعتمدة قبل الأنيماتيك في الوضع الكامل، وأنيماتيك نصف الحجم النهائي بمزيج صوت حقيقي مبصوم ومدة كاملة وفحص آلي ونقد ناجحان، وبوابة ثانية معتمدة بعد الأنيماتيك وقبل التصيير النهائي أو وضع sketch يعلن معاينته الواحدة، وتصيير نهائي محلي غير مدفوع بحجم 1080 ومعدل في 24 و25 و30 و60 وإطارات معاد حسابها وبصمة نموذج معادة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (twogate brief concept beats carrier gate1 style frames animatic gate2 render ship anti-slideshow)',
        'board{name}, licence, title, beats, session?, width?, height?, rendered? | title+beats, accepted?'),
}


def twogate_demo_bundle():
    """Realistic demo: a 24 s Arabic dua kinetic piece, one
    crescent carrier becoming word, lantern, dome and hands,
    approved at both gates."""
    beats = [
        {"name": "hook", "start_s": 0.0, "end_s": 4.0,
         "carrier_from": "dot", "carrier_to": "crescent",
         "transform": "grow", "transition": "morph"},
        {"name": "word", "start_s": 4.0, "end_s": 10.0,
         "carrier_from": "crescent", "carrier_to": "word",
         "transform": "write", "transition": "trace"},
        {"name": "lantern", "start_s": 10.0, "end_s": 16.0,
         "carrier_from": "word", "carrier_to": "lantern",
         "transform": "become", "transition": "unfold"},
        {"name": "dome", "start_s": 16.0, "end_s": 20.0,
         "carrier_from": "lantern", "carrier_to": "dome",
         "transform": "unfold", "transition": "orbit"},
        {"name": "hands", "start_s": 20.0, "end_s": 24.0,
         "carrier_from": "dome", "carrier_to": "hands",
         "transform": "morph", "transition": "morph"}]
    session = {
        "brief": {"duration_s": 24.0, "aspect": "9:16",
                  "kind": "dua", "mode": "full"},
        "concept": {
            "carrier": "crescent of light",
            "camera_path": "slow push-in, one shot",
            "bpm": 60,
            "design": {
                "palette": {"value": "deep indigo + gold",
                            "why": "night dua calm"},
                "type": {"value": "Amiri bold",
                         "why": "Arabic first"},
                "light": {"value": "soft glow",
                          "why": "carrier reads as light"},
                "easing": {"value": "ease-in-out",
                           "why": "no slide-deck snap"}}},
        "style_frames": [
            {"beat": b["name"],
             "time_s": (b["start_s"] + b["end_s"]) / 2.0,
             "quality": "final",
             "sha256": twogate_frame_hash(
                 b, (b["start_s"] + b["end_s"]) / 2.0)}
            for b in beats[:4]],
        "gate1": {"approved": True, "approved_at": 100},
        "animatic": {"width": 540, "height": 960,
                     "duration_s": 24.0, "at": 200,
                     "sound_mix_sha256": "a" * 64,
                     "qa_pass": True, "critic_pass": True},
        "gate2": {"approved": True, "approved_at": 300},
        "render": {"backend": "local", "local": True,
                   "paid": False, "cloud": False,
                   "width": 1080, "height": 1920,
                   "fps": 30, "frames": 720, "at": 400},
        "model_sha256": twogate_model_hash(
            "twogate-dua-kinetic", beats)}
    bundle = {"board": {"name": "twogate-dua-kinetic"},
              "licence": "contract-only",
              "title": "twogate-dua-kinetic",
              "beats": beats, "session": session}
    bundle["rendered"] = twogate_compile(
        bundle["title"], beats, session)
    return bundle
