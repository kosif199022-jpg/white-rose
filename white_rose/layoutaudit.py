"""
بوابة مشاهد شرح مدقّقة التخطيط
(film.layoutaudit).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``layoutaudit`` في القلم الحي (دلتا بعد
packcheck run230 حتى 5e301f3): أفكار سير عمل
مدروسة 2026-12-12 من Shrey-55/3b1b-explainer
(MIT per listing كما دوّنها القلم، عقد فقط؛ خط
أنابيب بايثون محلي لفيديوهات شرح متحركة — مشاهد
Manim CE ومدقّق تخطيط تلقائي وتعليق صوتي Kokoro
محلي وبناء انتقائي لمشهد واحد). لا كود ولا نص
ولا بيانات منسوخة. خدمات الصوت المستضافة/
المدفوعة تبقى خارجًا: السرد هنا محلي فقط.
البوابة تعيد حساب كل ادعاء من الحزمة المعلنة
محليًا وتصيّر لوحة المشاهد محليًا: صناديق
العناصر داخل الإطار الآمن، والتداخل الزوجي،
وملاءمة النص لصندوقه، وملاءمة السرد لمشهده،
وتبليط المشاهد، ومجموعة إعادة التصيير الانتقائية
(المشاهد المتغيرة وتابعوها لا غير). المضيف
وخدماته واعتماداته تبقى خارجًا، ولا يُدّعى أن
المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.gxinspect`` فحص مجموعة مشاهد
Manim بلوحة قصة؛ layoutaudit تحكم تدقيق
التخطيط نفسه: إطار آمن وتداخل وملاءمة نص وصوت
وتبليط وإعادة تصيير انتقائية بالبصمة.

- :func:`layoutaudit_overlap_area` مساحة تقاطع صندوقين.
- :func:`layoutaudit_text_lines` سطور نص في صندوق.
- :func:`layoutaudit_voice_seconds` ثواني سرد.
- :func:`layoutaudit_scene_hash` بصمة محتوى مشهد.
- :func:`layoutaudit_rerender_set` مجموعة إعادة التصيير.
- :func:`layoutaudit_compile` تجميع العقد وحكمه.
- :func:`layoutaudit_png_bytes` لوحة المشاهد.
- :func:`layoutaudit_svg_text` ملخص SVG.
- :func:`layoutaudit_manifest_text` بيان العقد.
- :func:`layoutaudit_export_json_text` تصدير JSON.
- :func:`layoutaudit_export_csv_text` تصدير CSV.
- :func:`layoutaudit_demo_bundle` حزمة العرض الواقعية.
البوابة ``layoutaudit_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, canvas,
speaking_wps, voice_pad_s, renderer, voice,
scenes, declared_total_s, previous_hashes,
rerender_set, compile_hash, rendered, status,
accepted} بثماني ضمانات. الإعفاءات بكود دقيق +
سبب. الفحص مربوط بمصنع ``gate_check_fn``
المشترك، ومساعدا العدد والبصمة مربوطان
بالمشترك. تحذير واحد خاص بالوردة: مجموعة إعادة
تصيير فارغة تجعل مسار الانتقائية غير مُختبَر
فتحذّر (القلم لا تحذير عنده؛ موثّق، ولا يغيّر
حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف Shrey-55/3b1b-explainer (MIT per
listing كما دوّنها القلم، عقد فقط) وخدمات صوته
المستضافة/المدفوعة واعتماداته تبقى خارجًا؛
البوابة تحسب وتصيّر وتحكم هنا محليًا.
"""
import csv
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

CAPABILITY = "film.layoutaudit"

LAYOUTAUDIT_GUARANTEES = (
    ("frame", "every element box sits inside the safe frame "
     "margins of the declared canvas"),
    ("overlap", "element boxes in a scene do not overlap beyond "
     "the declared tolerance unless layered on purpose"),
    ("textfit", "declared text fits its box at the declared "
     "font size, recomputed line by line"),
    ("voice", "narration word count fits the scene duration at "
     "the declared speaking rate, with head/tail silence kept"),
    ("tiling", "scenes tile the declared total duration with "
     "no gaps or overlaps, in declared order"),
    ("selective", "the re-render set is exactly the scenes "
     "whose content hash changed plus their dependents"),
    ("local", "renderer and voice are local; hosted or paid "
     "voice/render services block"),
    ("ship", "compile shipped verbatim and hashed"))
LAYOUTAUDIT_STATUSES = ("completed", "failed")
LAYOUTAUDIT_LOCAL = ("local", "mock", "living-pen", "manim-local",
                     "kokoro-local", "ffmpeg", "canvas")
LAYOUTAUDIT_MAX_OVERLAP = 0.02  # fraction of the smaller box

_layoutaudit_num = _gate_num_finite_named
_layoutaudit_hash = _gate_hash


def layoutaudit_overlap_area(a, b):
    """Intersection area of two [x, y, w, h] boxes."""
    x = max(0.0, min(a[0] + a[2], b[0] + b[2])
            - max(a[0], b[0]))
    y = max(0.0, min(a[1] + a[3], b[1] + b[3])
            - max(a[1], b[1]))
    return x * y


def layoutaudit_text_lines(text, box_w, font_px):
    """Lines the text needs in a box: 0.52em mean glyph advance."""
    if font_px <= 0 or box_w <= 0:
        return 10 ** 9
    chars = max(1, int(box_w / (0.52 * font_px)))
    lines = 0
    for para in str(text).split("\n"):
        lines += max(1, math.ceil(len(para) / chars))
    return lines


def layoutaudit_voice_seconds(words, wps):
    words = _layoutaudit_num(words, "words")
    if wps <= 0:
        return float("inf")
    return words / float(wps)


def layoutaudit_scene_hash(scene):
    return _layoutaudit_hash({k: scene.get(k) for k in
                              ("id", "duration_s",
                               "elements", "narration")})


def layoutaudit_rerender_set(bundle):
    """Changed scenes plus transitive dependents, recomputed."""
    scenes = {s["id"]: s for s in bundle.get("scenes") or []}
    previous = bundle.get("previous_hashes") or {}
    changed = {sid for sid, s in scenes.items()
               if previous.get(sid)
               != layoutaudit_scene_hash(s)}
    grew = True
    while grew:
        grew = False
        for sid, s in scenes.items():
            if sid not in changed and \
                    set(s.get("depends_on") or []) & changed:
                changed.add(sid)
                grew = True
    return sorted(changed)


def layoutaudit_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    body = {"title": title,
            "scenes": len(bundle.get("scenes") or []),
            "rerender": layoutaudit_rerender_set(bundle),
            "total_s": sum(float(s.get("duration_s", 0))
                           for s in bundle.get("scenes")
                           or [])}
    body["compile_hash"] = _layoutaudit_hash(body)
    return body


def _layoutaudit_compile_bundle(b):
    return layoutaudit_compile(b.get("title"), b)


def layoutaudit_svg_text(bundle):
    scenes = bundle.get("scenes") or []
    rerender = set(layoutaudit_rerender_set(bundle))
    rows = []
    for i, s in enumerate(scenes):
        y = 60 + i * 52
        fill = "#8a5a2e" if s["id"] in rerender else "#2e5a7a"
        rows.append(
            '<rect x="20" y="%d" width="680" height="38" '
            'fill="%s"/><text x="32" y="%d" fill="#fff" '
            'font-size="14">%s — %.0fs, %d elements%s</text>'
            % (y, fill, y + 24, s["id"],
               float(s.get("duration_s", 0)),
               len(s.get("elements") or []),
               " (re-render)" if s["id"] in rerender else ""))
    height = 90 + max(1, len(scenes)) * 52
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="720" height="%d"><rect width="720" '
            'height="%d" fill="#101418"/><text x="20" y="34" '
            'fill="#fff" font-size="19">layoutaudit %s</text>%s'
            '</svg>\n' % (height, height, bundle.get("title"),
                          "".join(rows)))


def layoutaudit_png_bytes(bundle):
    from PIL import Image, ImageDraw
    scenes = bundle.get("scenes") or []
    rerender = set(layoutaudit_rerender_set(bundle))
    height = 120 + max(1, len(scenes)) * 54
    img = Image.new("RGB", (720, height), (16, 20, 24))
    draw = ImageDraw.Draw(img)
    draw.text((20, 16), "layoutaudit %s" % bundle.get("title"),
              fill=(255, 255, 255))
    draw.text((20, 38),
              "scenes %d rerender %d"
              % (len(scenes), len(rerender)),
              fill=(255, 220, 120))
    for i, s in enumerate(scenes):
        y = 70 + i * 54
        fill = (138, 90, 46) if s["id"] in rerender \
            else (46, 90, 122)
        draw.rectangle([20, y, 700, y + 40], fill=fill,
                       outline=(240, 240, 240))
        draw.text((32, y + 13),
                  "%s — %.0fs, %d elements%s"
                  % (s["id"], float(s.get("duration_s", 0)),
                     len(s.get("elements") or []),
                     " (re-render)"
                     if s["id"] in rerender else ""),
                  fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def layoutaudit_manifest_text(bundle):
    compiled = _layoutaudit_compile_bundle(bundle)
    lines = ["layoutaudit %s" % compiled["title"],
             "scenes %d total %.1fs rerender %d"
             % (compiled["scenes"], compiled["total_s"],
                len(compiled["rerender"])),
             "compile %s" % compiled["compile_hash"],
             "rerender " + ",".join(compiled["rerender"])]
    return "\n".join(lines) + "\n"


def layoutaudit_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def layoutaudit_export_csv_text(bundle):
    rerender = set(layoutaudit_rerender_set(bundle))
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["scene", "duration_s", "elements",
                     "words", "rerender"])
    for s in bundle.get("scenes") or []:
        writer.writerow([s["id"], s.get("duration_s"),
                         len(s.get("elements") or []),
                         len(str(s.get("narration")
                                 or "").split()),
                         s["id"] in rerender])
    return buf.getvalue()


def _layoutaudit_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("layoutaudit-invalid-input", "error",
            "layoutaudit bundle must be a dict",
            "declare a layoutaudit bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("layoutaudit-board-undeclared", "error",
            "layoutaudit name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("layoutaudit-licence", "error",
            "licence %r is not contract-only "
            "(Shrey-55/3b1b-explainer, MIT per listing "
            "as Pen documented 2026-12-12; explainer "
            "scenes, layout auditor, selective builds; "
            "house pattern contract-only, hosted/paid "
            "voice outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    canvas = d.get("canvas") or {}
    width = float(canvas.get("width", 0))
    height = float(canvas.get("height", 0))
    margin = float(canvas.get("safe_margin", 0))
    if width <= 0 or height <= 0 or margin < 0:
        add("layoutaudit-frame", "error",
            "canvas width/height/safe_margin invalid",
            "declare a canvas with a safe margin", "frame")
    scenes = d.get("scenes") or []
    if not scenes:
        add("layoutaudit-tiling", "error",
            "no scenes declared",
            "declare at least one scene", "tiling")
    if scenes and not layoutaudit_rerender_set(d):
        add("layoutaudit-no-rerender", "warning",
            "bundle re-renders nothing; the selective "
            "path is untested",
            "change a scene or accept the "
            "no-rerender bundle", "selective")
    wps = float(d.get("speaking_wps", 2.5))
    pad = float(d.get("voice_pad_s", 0.4))
    cursor = 0.0
    for scene in scenes:
        sid = scene.get("id")
        dur = float(scene.get("duration_s", 0))
        if dur <= 0:
            add("layoutaudit-tiling", "error",
                "scene %s duration %s not positive"
                % (sid, dur),
                "give every scene a positive duration",
                "tiling")
        start = scene.get("start_s")
        if start is not None and \
                abs(float(start) - cursor) > 1e-6:
            add("layoutaudit-tiling", "error",
                "scene %s starts %s, tiling cursor "
                "is %s (gap or overlap)"
                % (sid, start, cursor),
                "tile scenes without gaps or overlaps",
                "tiling")
        cursor += dur
        elements = scene.get("elements") or []
        for el in elements:
            box = el.get("box") or [0, 0, 0, 0]
            x, y, w, h = (float(v) for v in box)
            if w <= 0 or h <= 0:
                add("layoutaudit-frame", "error",
                    "scene %s element %s box not "
                    "positive" % (sid, el.get("id")),
                    "give every element a positive box",
                    "frame")
            if x < margin or y < margin or \
                    x + w > width - margin or \
                    y + h > height - margin:
                add("layoutaudit-frame", "error",
                    "scene %s element %s box %s "
                    "crosses safe margin %s of %sx%s"
                    % (sid, el.get("id"), box, margin,
                       width, height),
                    "keep boxes inside the safe frame",
                    "frame")
            text = el.get("text")
            if text:
                font = float(el.get("font_px", 0))
                lines = layoutaudit_text_lines(text, w, font)
                need_h = lines * 1.25 * font
                if need_h > h + 1e-9:
                    add("layoutaudit-textfit", "error",
                        "scene %s element %s text "
                        "needs %d lines (%.0fpx) in "
                        "%.0fpx box"
                        % (sid, el.get("id"), lines,
                           need_h, h),
                        "fit the text to its box",
                        "textfit")
        for i in range(len(elements)):
            for j in range(i + 1, len(elements)):
                a, c = elements[i], elements[j]
                if a.get("layered") or c.get("layered"):
                    continue
                area = layoutaudit_overlap_area(
                    [float(v) for v in a["box"]],
                    [float(v) for v in c["box"]])
                smaller = min(a["box"][2] * a["box"][3],
                              c["box"][2] * c["box"][3])
                if smaller > 0 and \
                        area / smaller > \
                        LAYOUTAUDIT_MAX_OVERLAP:
                    add("layoutaudit-overlap", "error",
                        "scene %s elements %s/%s "
                        "overlap %.1f%% of the smaller "
                        "box" % (sid, a.get("id"),
                                 c.get("id"),
                                 100.0 * area / smaller),
                        "separate boxes or layer them on "
                        "purpose", "overlap")
        narration = scene.get("narration") or ""
        words = len(str(narration).split())
        need = layoutaudit_voice_seconds(words, wps) + 2 * pad
        if words and need > dur + 1e-9:
            add("layoutaudit-voice", "error",
                "scene %s narration %d words needs "
                "%.2fs at %.2f wps + pads, scene is "
                "%.2fs" % (sid, words, need, wps, dur),
                "fit narration to the scene duration",
                "voice")
    if d.get("declared_total_s") is not None and \
            abs(float(d["declared_total_s"]) - cursor) > 1e-6:
        add("layoutaudit-tiling", "error",
            "declared total %s != tiled scenes %.3f"
            % (d["declared_total_s"], cursor),
            "declare the tiled total", "tiling")
    rerender = layoutaudit_rerender_set(d)
    if sorted(d.get("rerender_set") or []) != rerender:
        add("layoutaudit-selective", "error",
            "re-render set %s != changed scenes "
            "+ dependents %s"
            % (sorted(d.get("rerender_set") or []), rerender),
            "re-render exactly the changed scenes "
            "plus dependents", "selective")
    for key in ("renderer", "voice"):
        if d.get(key) not in LAYOUTAUDIT_LOCAL:
            add("layoutaudit-local", "error",
                "%s %r is not local (hosted/paid "
                "services block)" % (key, d.get(key)),
                "use a local renderer and voice", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _layoutaudit_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("layoutaudit-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"scenes": len(scenes),
                 "elements": sum(
                     len(s.get("elements") or [])
                     for s in scenes),
                 "rerender": len(compiled["rerender"]),
                 "total_s": compiled["total_s"],
                 "compile_hash": compiled["compile_hash"],
                 "layoutaudit_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("layoutaudit-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["layoutaudit_ready"] = False
        if complete:
            if rendered != compiled:
                add("layoutaudit-rendered-mismatch", "error",
                    "rendered layoutaudit compile "
                    "differs from layoutaudit_compile "
                    "output",
                    "ship layoutaudit_compile(...) "
                    "verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in LAYOUTAUDIT_STATUSES:
        add("layoutaudit-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("layoutaudit-output-failed", "error",
            "layoutaudit marked failed",
            "re-audit the layout; do not ship", "ship")
    return findings, complete, verified, facts


def _layoutaudit_evaluate(d):
    raw, complete, verified, facts = \
        _layoutaudit_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "layoutaudit-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "layoutaudit-accept-unknown-code",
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


def _layoutaudit_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("layoutaudit bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "canvas",
            "speaking_wps", "voice_pad_s", "renderer",
            "voice", "scenes", "declared_total_s",
            "previous_hashes", "rerender_set",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def layoutaudit_plan(d):
    """تخطّط بوابة layoutaudit: board/licence/title/
    canvas/scenes/renderer/voice + rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا."""
    return _gate_plan("layoutaudit",
                      _layoutaudit_normalise,
                      _layoutaudit_evaluate, d)


layoutaudit_check = _gate_check_fn(
    "layoutaudit", "a", _layoutaudit_evaluate,
    "layoutaudit_coverage",
    doc="تتحقق من قاموس :func:`layoutaudit_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


layoutaudit_report = _gate_report_fn(
    "layoutaudit", layoutaudit_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def layoutaudit_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    layoutaudit الخاصة (الكود ثم الشدة بين قوسين)."""
    result = layoutaudit_check(plan)
    lines = ["layoutaudit: %d error(s), %d warning(s), "
             "layoutaudit_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["layoutaudit_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def layoutaudit_coverage():
    """ضمانات layoutaudit الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (كل صندوق عنصر داخل هوامش الإطار
    الآمن، صناديق المشهد لا تتداخل فوق التسامح
    إلا طبقيًا قصدًا، النص المعلن يلائم صندوقه
    بحجم خطه معادًا سطرًا بسطر، عدد كلمات السرد
    يلائم مدة المشهد بمعدل الكلام المعلن مع
    صمت رأس وذيل، المشاهد تبلّط الكلي المعلن
    بلا فجوات أو تداخل بالترتيب، مجموعة إعادة
    التصيير المشاهد المتغيرة بصمتها وتابعوها
    بالضبط، المصيّر والصوت محليان)؛ خدمات صوت
    المضيف المستضافة/المدفوعة واعتماداته
    (Shrey-55/3b1b-explainer، MIT per listing
    كما دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(LAYOUTAUDIT_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in LAYOUTAUDIT_GUARANTEES])


def _handler(payload):
    """حكم film.layoutaudit على حزمة معلنة.

    بحمولة فيها title وscenes بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")؛ حزمة داخل مفتاح bundle تُفك
    أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("layoutaudit needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("scenes") is None:
            raise ValueError(
                "layoutaudit needs rendered, or "
                "title+scenes")
        bundle["rendered"] = \
            _layoutaudit_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = layoutaudit_report(layoutaudit_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مشاهد شرح مدقّقة التخطيط: كل صندوق عنصر داخل هوامش الإطار الآمن للوحة المعلنة، وصناديق عناصر المشهد لا تتداخل فوق التسامح المعلن إلا طبقيًا قصدًا، والنص المعلن يلائم صندوقه بحجم خطه معادًا سطرًا بسطر، وعدد كلمات السرد يلائم مدة المشهد بمعدل الكلام المعلن مع صمت رأس وذيل محفوظ، والمشاهد تبلّط المدة الكلية المعلنة بلا فجوات أو تداخل بالترتيب المعلن، ومجموعة إعادة التصيير المشاهد المتغيرة بصمة محتواها وتابعوها بالضبط، والمصيّر والصوت محليان وخدمات الصوت والتصيير المستضافة أو المدفوعة تحظر، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (layoutaudit frame overlap textfit voice tiling selective local ship explainer scenes manim)',
        'board{name}, licence, title, canvas, speaking_wps, voice_pad_s, renderer, voice, scenes, declared_total_s, previous_hashes, rerender_set, rendered? | title+scenes, accepted?'),
}


def layoutaudit_demo_bundle():
    scenes = [
        {"id": "hook", "start_s": 0.0, "duration_s": 8.0,
         "narration": "Why does a lantern swing slower "
                      "when its string grows longer",
         "elements": [
             {"id": "title", "box": [80, 80, 920, 90],
              "text": "The swinging lantern", "font_px": 54},
             {"id": "diagram", "box": [240, 240, 600, 420]},
             {"id": "caption", "box": [80, 760, 920, 80],
              "text": "period grows with length",
              "font_px": 36}]},
        {"id": "derive", "start_s": 8.0, "duration_s": 12.0,
         "depends_on": ["hook"],
         "narration": "Gravity pulls it back while inertia "
                      "carries it forward and the balance "
                      "sets the rhythm of every swing",
         "elements": [
             {"id": "equation", "box": [140, 120, 800, 140],
              "text": "T = 2 pi sqrt(L / g)", "font_px": 60},
             {"id": "graph", "box": [190, 340, 700, 420]}]},
        {"id": "payoff", "start_s": 20.0, "duration_s": 8.0,
         "narration": "Double the string and the lantern "
                      "keeps a slower steadier beat",
         "elements": [
             {"id": "title", "box": [80, 80, 920, 90],
              "text": "Slower, steadier", "font_px": 54},
             {"id": "diagram", "box": [240, 240, 600, 420]}]}]
    bundle = {"board": {"name": "layoutaudit-lantern-demo"},
              "licence": "contract-only",
              "title": "layoutaudit-lantern-demo",
              "canvas": {"width": 1080, "height": 1080,
                         "safe_margin": 60},
              "speaking_wps": 2.5, "voice_pad_s": 0.4,
              "renderer": "manim-local",
              "voice": "kokoro-local",
              "scenes": scenes, "declared_total_s": 28.0,
              "previous_hashes": {
                  "hook": "stale-hash",
                  "derive": layoutaudit_scene_hash(scenes[1]),
                  "payoff": layoutaudit_scene_hash(scenes[2])}}
    bundle["rerender_set"] = layoutaudit_rerender_set(bundle)
    compiled = _layoutaudit_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
