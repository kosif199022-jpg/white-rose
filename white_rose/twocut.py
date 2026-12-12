"""
بوابة عقد موجز واحد بقصّتين (film.twocut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``twocut`` في القلم الحي: موجز واحد يُعرض
بقصّتين بلغة بصرية مختلفة لكلٍّ منهما؛ هنا يُجمَّع
الموجز فعلًا، وتُصيَّر القصّتان محليًا ورقتي اتصال،
ويُثبت أن القصّتين تحملان المشاهد والتوقيت والنص
والقيم نفسها — لا تختلف إلا رموز الأسلوب، ولكلٍّ
تباين مقاس. نموذج PansaLegrand/dojo-video-agent
مدروس منها (MIT كما دوّنها القلم في مسح الاكتشاف
run 209: محرر محلي يعرض موجزًا واحدًا بقصّتين؛
عقد فقط، المحرر المضيف وحلقة وكيله وتصدير متصفحه
خارجًا) — لا كود ولا نص مضمّن، ولا يُدّعى أن
المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث twocut وdojo في white_rose لم يجد شيئًا):
بوابات الأسلوب تختار مظهرًا أو تعلنه؛ twocut تثبت
أن مظهرين للموجز نفسه لم يغيّرا المحتوى خفية.

- :func:`twocut_contrast` نسبة تباين WCAG.
- :func:`twocut_compile` تجميع الموجز بالأسلوبين.
- :func:`twocut_render_cut_png_bytes` ورقة قصّة.
- :func:`twocut_png_bytes` القصّتان جنبًا لجنب.
- :func:`twocut_svg_text` ملخص SVG.
- :func:`twocut_manifest_text` بيان القصّتين.
- :func:`twocut_export_json_text` تصدير JSON.
- :func:`twocut_export_csv_text` تصدير CSV.
البوابة ``twocut_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, scenes,
styles, width, height, rendered, status, accepted}
بثماني ضمانات. الإعفاءات بكود دقيق + سبب. الفحص
مربوط بمصنع ``gate_check_fn`` المشترك، ومساعدا
العدد والبصمة مربوطان بالمشترك (طيّ تدقيق 210).
تحذير واحد خاص بالوردة: مقياس خط متطابق في
الأسلوبين يجعل القصّتين تختلفان لونًا فقط فيحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف PansaLegrand/dojo-video-agent (MIT
كما دوّنها القلم، عقد فقط) ومحرره وحلقة وكيله
وتصديره يبقون خارجًا؛ البوابة تجمّع وتصيّر وتحكم
هنا محليًا.
"""

import csv
import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.twocut"

TWOCUT_GUARANTEES = (
    ("declared", "title and contract-only licence declared; a "
     "claimed non-contract licence blocks"),
    ("same-brief", "both cuts carry identical scene ids, order, "
     "timing, text and values (one content hash)"),
    ("two-styles", "exactly two named styles, measurably "
     "different backgrounds"),
    ("contrast", "each style's text/background contrast ratio "
     "is computed and at least 4.5"),
    ("tiling", "scenes tile the timeline with no gap, overlap "
     "or duplicate id"),
    ("fit", "every scene's text fits the frame at the style's "
     "type scale"),
    ("rendered", "both cuts are really rendered locally; the "
     "render hashes differ while content does not"),
    ("ship", "the compile is shipped verbatim and hashed"))
TWOCUT_STATUSES = ("completed", "failed")
TWOCUT_MAX_ITEMS = 65536
TWOCUT_MIN_CONTRAST = 4.5

_twocut_num = _gate_num_finite_named
_twocut_hash = _gate_hash


def _twocut_rgb(v, what):
    if not isinstance(v, (list, tuple)) or len(v) != 3:
        raise ValueError("%s must be [r, g, b]" % what)
    out = []
    for c in v:
        c = _twocut_num(c, what)
        if c < 0 or c > 255:
            raise ValueError(
                "%s channels must be within 0..255" % what)
        out.append(int(round(c)))
    return out


def twocut_contrast(fg, bg):
    """نسبة تباين WCAG بين لونين [r,g,b]."""
    def lum(rgb):
        chans = []
        for c in _twocut_rgb(rgb, "colour"):
            s = c / 255.0
            chans.append(s / 12.92 if s <= 0.03928
                         else ((s + 0.055) / 1.055) ** 2.4)
        return 0.2126 * chans[0] + 0.7152 * chans[1] \
            + 0.0722 * chans[2]
    hi, lo = sorted((lum(fg), lum(bg)), reverse=True)
    return round((hi + 0.05) / (lo + 0.05), 4)


def _twocut_scenes(scenes):
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("scenes must be a non-empty list")
    if len(scenes) > TWOCUT_MAX_ITEMS:
        raise ValueError("too many scenes")
    rows = []
    for s in scenes:
        if not isinstance(s, dict):
            raise ValueError("each scene must be a dict")
        rows.append({
            "id": str(s.get("id") or ""),
            "start_s": round(
                _twocut_num(s.get("start_s"), "start_s"), 6),
            "end_s": round(
                _twocut_num(s.get("end_s"), "end_s"), 6),
            "text": str(s.get("text") or ""),
            "value": round(
                _twocut_num(s.get("value", 0), "value"), 6)})
    return rows


def _twocut_styles(styles):
    if not isinstance(styles, list):
        raise ValueError("styles must be a list of two styles")
    rows = []
    for s in styles:
        if not isinstance(s, dict):
            raise ValueError("each style must be a dict")
        scale = _twocut_num(s.get("scale", 1.0), "scale")
        if scale <= 0 or scale > 4:
            raise ValueError("scale must be within (0, 4]")
        rows.append({
            "name": str(s.get("name") or ""),
            "bg": _twocut_rgb(s.get("bg"), "bg"),
            "fg": _twocut_rgb(s.get("fg"), "fg"),
            "accent": _twocut_rgb(s.get("accent"), "accent"),
            "scale": round(scale, 6)})
    return rows


def twocut_compile(title, scenes, styles, width=540,
                   height=960):
    """تجميع موجز واحد بأسلوبين وحساب كل فحص.

    يعيد التجميع المبصوم الذي تعيد البوابة اشتقاقه
    حرفيًا: صفوف القصّتين تتشارك بصمة محتوى واحدة،
    وبصمات الأسلوب والتصيير تختلف، والتباين والملاءمة
    والتبليط مقاسة."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    width = int(_twocut_num(width, "width"))
    height = int(_twocut_num(height, "height"))
    if width < 64 or height < 64:
        raise ValueError("frame must be at least 64x64")
    rows, looks = _twocut_scenes(scenes), \
        _twocut_styles(styles)
    content_hash = _twocut_hash(rows)
    ids = [r["id"] for r in rows]
    dup = sorted({i for i in ids if ids.count(i) > 1 or not i})
    gaps, overlaps, bad_span, empty = [], [], [], []
    cursor = None
    for r in rows:
        if r["end_s"] <= r["start_s"]:
            bad_span.append(r["id"])
        if not r["text"].strip():
            empty.append(r["id"])
        if cursor is not None:
            if r["start_s"] > cursor + 1e-6:
                gaps.append(r["id"])
            elif r["start_s"] < cursor - 1e-6:
                overlaps.append(r["id"])
        cursor = max(cursor or r["end_s"], r["end_s"])
    cuts, low_contrast, overflow = [], [], []
    for look in looks:
        ratio = twocut_contrast(look["fg"], look["bg"])
        if ratio < TWOCUT_MIN_CONTRAST:
            low_contrast.append("%s:%.2f" % (look["name"], ratio))
        font_px = 28.0 * look["scale"]
        for r in rows:
            est = len(r["text"]) * 0.55 * font_px
            lines = max(1, math.ceil(est / max(1, width - 64)))
            if lines * font_px * 1.25 > height * 0.5:
                overflow.append("%s:%s" % (look["name"], r["id"]))
        cuts.append({
            "style": look, "contrast": ratio,
            "content_hash": content_hash,
            "style_hash": _twocut_hash(look),
            "render_sha256": hashlib.sha256(
                twocut_render_cut_png_bytes(
                    title, rows, look, width, height)).hexdigest()})
    bg_dist = None
    if len(looks) == 2:
        bg_dist = round(math.sqrt(sum(
            (a - b) ** 2 for a, b in
            zip(looks[0]["bg"], looks[1]["bg"]))), 4)
    stats = {
        "scenes": len(rows), "styles": len(looks),
        "duration_s": round(max(r["end_s"] for r in rows)
                            - min(r["start_s"] for r in rows), 6),
        "content_hash": content_hash,
        "same_content": len({c["content_hash"]
                             for c in cuts}) == 1,
        "renders_differ": len(cuts) == 2 and cuts[0][
            "render_sha256"] != cuts[1]["render_sha256"],
        "bg_distance": bg_dist,
        "duplicate_ids": dup, "gaps": gaps,
        "overlaps": overlaps,
        "bad_span": bad_span, "empty_text": empty,
        "low_contrast": low_contrast,
        "text_overflow": overflow,
        "unnamed_styles": [i for i, s in enumerate(looks)
                           if not s["name"].strip()],
        "ship_ready": len(looks) == 2 and not (
            dup or gaps or overlaps or bad_span or empty
            or low_contrast or overflow)
        and bg_dist is not None and bg_dist >= 40}
    body = {"kind": "twocut-compile", "title": str(title),
            "width": width, "height": height, "scenes": rows,
            "cuts": cuts, "stats": stats}
    body["sha256"] = _twocut_hash(body)
    return body


def twocut_render_cut_png_bytes(title, scenes, style,
                                width=540, height=960):
    """تصيير قصّة واحدة ورقة اتصال: شريط لكل مشهد،
    ارتفاعه بنسبة مدته، وشريط قيمة بلون التمييز، ونص
    المشهد بلون المقدمة على الخلفية. بكسلات حقيقية
    مرسومة محليًا."""
    from PIL import Image, ImageDraw
    rows, look = _twocut_scenes(scenes), \
        _twocut_styles([style])[0]
    width, height = int(width), int(height)
    img = Image.new("RGB", (width, height), tuple(look["bg"]))
    draw = ImageDraw.Draw(img)
    total = max(1e-9, sum(r["end_s"] - r["start_s"]
                          for r in rows))
    vmax = max([abs(r["value"]) for r in rows] + [1e-9])
    y = 0.0
    for r in rows:
        band = height * (r["end_s"] - r["start_s"]) / total
        draw.rectangle([0, y, width, y + band],
                       outline=tuple(look["accent"]), width=2)
        bar = int((width - 64) * abs(r["value"]) / vmax)
        draw.rectangle([32, y + band - 18, 32 + bar,
                        y + band - 8],
                       fill=tuple(look["accent"]))
        draw.text((32, y + 10), r["text"][:60],
                  fill=tuple(look["fg"]))
        draw.text((32, y + 28), "%s  %.1f-%.1fs"
                  % (r["id"], r["start_s"], r["end_s"]),
                  fill=tuple(look["fg"]))
        y += band
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def twocut_png_bytes(title, scenes, styles, width=540,
                     height=960):
    """القصّتان جنبًا لجنب في ورقة إثبات واحدة."""
    from PIL import Image
    looks = _twocut_styles(styles)
    if len(looks) != 2:
        raise ValueError("twocut needs exactly two styles")
    sheets = [Image.open(io.BytesIO(
        twocut_render_cut_png_bytes(
            title, scenes, look, width, height)))
        for look in looks]
    out = Image.new("RGB", (width * 2 + 12, height),
                    (16, 16, 20))
    out.paste(sheets[0], (0, 0))
    out.paste(sheets[1], (width + 12, 0))
    buf = io.BytesIO()
    out.save(buf, format="PNG")
    return buf.getvalue()


def twocut_svg_text(title, scenes, styles, **kw):
    proof = twocut_compile(title, scenes, styles, **kw)
    st = proof["stats"]
    cols = []
    for i, cut in enumerate(proof["cuts"]):
        bg = "#%02x%02x%02x" % tuple(cut["style"]["bg"])
        fg = "#%02x%02x%02x" % tuple(cut["style"]["fg"])
        cols.append(
            '<rect x="%d" y="0" width="300" height="200" '
            'fill="%s"/><text x="%d" y="40" fill="%s" '
            'font-size="16">%s contrast %.2f</text>'
            % (i * 312, bg, i * 312 + 20, fg,
               cut["style"]["name"], cut["contrast"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="624" '
            'height="240">%s<text x="20" y="228" '
            'font-size="14">same content %s, ship %s</text></svg>'
            % ("".join(cols), st["same_content"],
               st["ship_ready"]))


def twocut_manifest_text(title, scenes, styles, **kw):
    proof = twocut_compile(title, scenes, styles, **kw)
    st = proof["stats"]
    lines = ["twocut %s" % title,
             "scenes %d duration %.3fs content %s"
             % (st["scenes"], st["duration_s"],
                st["content_hash"])]
    for cut in proof["cuts"]:
        lines.append("cut %s contrast %.2f render %s"
                     % (cut["style"]["name"], cut["contrast"],
                        cut["render_sha256"]))
    lines.append("ship_ready %s sha256 %s"
                 % (st["ship_ready"], proof["sha256"]))
    return "\n".join(lines) + "\n"


def twocut_export_json_text(title, scenes, styles, **kw):
    return json.dumps(
        twocut_compile(title, scenes, styles, **kw),
        indent=2, sort_keys=True) + "\n"


def twocut_export_csv_text(title, scenes, styles, **kw):
    proof = twocut_compile(title, scenes, styles, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    names = [c["style"]["name"] for c in proof["cuts"]]
    writer.writerow(["id", "start_s", "end_s", "text", "value"]
                    + names)
    for r in proof["scenes"]:
        writer.writerow([r["id"], r["start_s"], r["end_s"],
                         r["text"], r["value"]]
                        + [proof["stats"]["content_hash"][:12]]
                        * len(names))
    return buf.getvalue()


def _twocut_kwargs(d):
    return {"width": d.get("width", 540),
            "height": d.get("height", 960)}


def _twocut_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("twocut-invalid-input", "error",
            "twocut bundle must be a dict",
            "declare a twocut bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("twocut-board-undeclared", "error",
            "twocut name not declared", "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("twocut-licence", "error",
            "licence %r is not contract-only "
            "(PansaLegrand/dojo-video-agent, MIT; one brief, two "
            "cuts; house pattern contract-only, host editor "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = twocut_compile(d.get("title"), d.get("scenes"),
                               d.get("styles"),
                               **_twocut_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("twocut-invalid-input", "error", str(exc),
            "declare scenes/styles the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scenes": st["scenes"], "styles": st["styles"],
                 "duration_s": st["duration_s"],
                 "same_content": st["same_content"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("twocut-not-two-styles", st["styles"] != 2,
             "%d styles declared" % st["styles"],
             "declare exactly two styles", "two-styles"),
            ("twocut-styles-too-similar",
             st["bg_distance"] is not None
             and st["bg_distance"] < 40,
             "background distance %s" % (st["bg_distance"],),
             "make the two looks measurably different",
             "two-styles"),
            ("twocut-low-contrast", st["low_contrast"],
             "contrast below 4.5: %s" % (st["low_contrast"],),
             "raise fg/bg contrast to at least 4.5", "contrast"),
            ("twocut-tiling", st["gaps"] or st["overlaps"]
             or st["duplicate_ids"] or st["bad_span"],
             "gaps %s overlaps %s dup %s bad span %s"
             % (st["gaps"], st["overlaps"], st["duplicate_ids"],
                st["bad_span"]),
             "tile scenes back to back with unique ids", "tiling"),
            ("twocut-empty-text", st["empty_text"],
             "scenes without text %s" % (st["empty_text"],),
             "give every scene its brief text", "same-brief"),
            ("twocut-text-overflow", st["text_overflow"],
             "text overflows the frame %s"
             % (st["text_overflow"],),
             "shorten text or lower the type scale", "fit"),
            ("twocut-renders-identical",
             st["styles"] == 2 and not st["renders_differ"],
             "both cuts rendered identical pixels",
             "differentiate the styles", "rendered"))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, "error", msg, fix, stage)
        scales = [c["style"]["scale"] for c in proof["cuts"]]
        if len(scales) == 2 and scales[0] == scales[1]:
            add("twocut-identical-scale", "warning",
                "both styles share type scale %s; the cuts "
                "differ by colour only" % (scales[0],),
                "vary the type scale between cuts", "two-styles")
        if complete:
            if rendered != proof:
                add("twocut-rendered-mismatch", "error",
                    "rendered twocut compile differs from "
                    "twocut_compile output",
                    "ship twocut_compile(...) verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TWOCUT_STATUSES:
        add("twocut-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("twocut-output-failed", "error",
            "twocut marked failed",
            "recompile both cuts; do not ship")
    return findings, complete, verified, facts


def _twocut_evaluate(d):
    raw, complete, verified, facts = \
        _twocut_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "twocut-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding without "
                                     "a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "twocut-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _twocut_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("twocut bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "scenes", "styles")}
    out.update(_twocut_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def twocut_plan(d):
    """تخطّط بوابة twocut: board/licence/title/scenes/styles
    + width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("twocut", _twocut_normalise,
                      _twocut_evaluate, d)


twocut_check = _gate_check_fn(
    "twocut", "a", _twocut_evaluate,
    "twocut_coverage",
    doc="تتحقق من قاموس :func:`twocut_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


twocut_report = _gate_report_fn(
    "twocut", twocut_check,
    doc="نتيجة البوابة + عدّات لكل كود لقصّتين.")


def twocut_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة twocut
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = twocut_check(plan)
    lines = ["twocut: %d error(s), %d warning(s), "
             "twocut_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["twocut_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def twocut_coverage():
    """ضمانات twocut الثماني، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تجمّع وتصيّر بنفسها
    (محتوى واحد ببصمة واحدة، أسلوبان متباعدان، تباين
    4.5 على الأقل، تبليط بلا فجوات، نص ملائم،
    تصييرات مختلفة)؛ المحرر المضيف وحلقة وكيله
    وتصديره (MIT كما دوّنها القلم، عقد فقط) يبقون
    خارجًا."""
    return _gate_coverage(TWOCUT_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in TWOCUT_GUARANTEES])


def _handler(payload):
    """حكم film.twocut على حزمة معلنة.

    بحمولة فيها title وscenes وstyles بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("twocut needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("scenes") is None \
                or bundle.get("styles") is None:
            raise ValueError(
                "twocut needs rendered, or title+scenes+styles")
        bundle["rendered"] = twocut_compile(
            bundle["title"], bundle["scenes"],
            bundle["styles"], **_twocut_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = twocut_report(twocut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد موجز واحد بقصّتين محليًا: مشاهد الموجز بمعرّفات وترتيب وتوقيت ونص وقيم متطابقة في القصّتين ببصمة محتوى واحدة، وأسلوبان مسمّيان بالضبط بخلفيتين متباعدتين قياسًا، ونسبة تباين نص/خلفية كل أسلوب محسوبة و4.5 على الأقل، ومشاهد تبلط الخط الزمني بلا فجوة أو تداخل أو معرّف مكرر، ونص كل مشهد يلائم الإطار عند مقياس خط أسلوبه، وقصّتان مصيّرتان محليًا فعلًا وبصمتا تصييرهما تختلفان والمحتوى لا يختلف، والتجميع يُشحن حرفيًا مبصومًا وورقة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (twocut dojo-video-agent one brief two cuts same content contrast styles ship auditable)',
        'board{name}, licence, title, scenes, styles, width?, height?, rendered? | title+scenes+styles, accepted?'),
}
