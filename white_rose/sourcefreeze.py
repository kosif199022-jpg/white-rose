"""
بوابة تجميد مصادر موجز قبل التصيير
(film.sourcefreeze).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``sourcefreeze`` في القلم الحي (دلتا بعد نقطة
التثبيت 5e301f3): أفكار سير عمل مدروسة 2026-12-12
من leeguooooo/motion-use (MIT كما دوّنها القلم،
عقد فقط؛ فيديوهات ترويج وشرح من موجزات JSON
تُصيَّر محليًا، وكل مشروع يحمل سجل SOURCES.md
لاحتياجات اللقطات ومقارنات المرشحين وسجلات
المزوّد والرخصة والملفات المجمّدة وتغطية المعاينة
الفعلية، بمصيّر أصلي يرجع إلى Chrome عند الحاجة).
لا كود ولا نص ولا بيانات منسوخة. خدمات التصيير
والمخزون المستضافة المدفوعة تبقى خارجًا: المصادر
هنا محلية مجمّدة فقط. البوابة تعيد حساب كل ادعاء
من الحزمة المعلنة محليًا وتصيّر لوحة الاحتياجات
محليًا: تبليط مشاهد الموجز، ومقارنة مرشحين على
الأقل لكل احتياج واختيار الأعلى درجة أو التبرير،
وتسجيل المزوّد والرخصة المسموحة، وتجميد الملف
المختار ببصمة معادة، وتغطية معاينة المختار فوق
العتبة، ومصيّر محلي ببديل محلي مختلف. المضيف
وخدماته واعتماداته تبقى خارجًا، ولا يُدّعى أن
المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.sourcecarry`` يحمل مصدرًا عبر
اللقطات؛ sourcefreeze تحكم تجميد مصادر الموجز
نفسه قبل أي تصيير: المرشحون ورخصهم وبصمات
تجميديهم ومعاينتهم.

- :func:`sourcefreeze_freeze_hash` بصمة تجميد مختار.
- :func:`sourcefreeze_audition_coverage` تغطية معاينة مرشح.
- :func:`sourcefreeze_best` أفضل مرشح بالدرجة.
- :func:`sourcefreeze_compile` تجميع العقد وحكمه.
- :func:`sourcefreeze_png_bytes` لوحة الاحتياجات.
- :func:`sourcefreeze_svg_text` ملخص SVG.
- :func:`sourcefreeze_manifest_text` بيان العقد.
- :func:`sourcefreeze_export_json_text` تصدير JSON.
- :func:`sourcefreeze_export_csv_text` تصدير CSV.
- :func:`sourcefreeze_demo_bundle` حزمة العرض الواقعية.
البوابة ``sourcefreeze_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, scenes,
shot_needs, declared_total_s, min_audition_coverage,
renderer, fallback_renderer, compile_hash, rendered,
status, accepted} بسبع ضمانات. الإعفاءات بكود دقيق
+ سبب. الفحص مربوط بمصنع ``gate_check_fn``
المشترك، ومساعدا العدد والبصمة مربوطان بالمشترك.
تحذير واحد خاص بالوردة: كل المختارين برخصة own
يجعل مسار رخص المصادر الخارجية غير مُختبَر فتحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف leeguooooo/motion-use (MIT كما
دوّنها القلم، عقد فقط) وخدمات تصييره ومخزونه
المستضافة المدفوعة واعتماداته تبقى خارجًا؛
البوابة تحسب وتصيّر وتحكم هنا محليًا.
"""
import csv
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

CAPABILITY = "film.sourcefreeze"

SOURCEFREEZE_GUARANTEES = (
    ("brief", "brief scenes tile the declared total in order, "
     "each naming its explainer look"),
    ("candidates", "every shot need compares at least two "
     "candidates and chooses the best scored, or justifies"),
    ("licence", "every candidate records provider and an "
     "allowed licence; unknown licences block"),
    ("frozen", "the chosen file is frozen: its freeze hash "
     "recomputes from file, provider, licence and duration"),
    ("audition", "audition coverage of the chosen candidate "
     "(auditioned / duration) meets the declared threshold"),
    ("renderer", "primary and fallback renderers are local; "
     "hosted or paid render services block"),
    ("ship", "compile shipped verbatim and hashed"))
SOURCEFREEZE_STATUSES = ("completed", "failed")
SOURCEFREEZE_LOCAL = ("local", "mock", "living-pen",
                      "hyperframes-local", "chrome-local",
                      "native-local", "ffmpeg", "canvas")
SOURCEFREEZE_LICENCES = ("CC0", "CC-BY", "CC-BY-SA", "MIT",
                         "Apache-2.0", "OFL", "own",
                         "public-domain")
SOURCEFREEZE_LOOKS = ("kinetic-type", "chart-story", "diagram",
                      "product-tour", "before-after", "timeline",
                      "map-route", "quote-card")

_sourcefreeze_num = _gate_num_finite_named
_sourcefreeze_hash = _gate_hash


def sourcefreeze_freeze_hash(candidate):
    """بصمة تجميد هوية مرشح مختار واحد."""
    return _sourcefreeze_hash(
        {k: candidate.get(k) for k in
         ("file", "provider", "licence", "duration_s")})


def sourcefreeze_audition_coverage(candidate):
    dur = float(candidate.get("duration_s", 0))
    if dur <= 0:
        return 0.0
    return float(candidate.get("auditioned_s", 0)) / dur


def sourcefreeze_best(need):
    cands = need.get("candidates") or []
    if not cands:
        return None
    return max(cands, key=lambda c: float(c.get("score", 0)))


def _chosen(need):
    for c in need.get("candidates") or []:
        if c.get("file") == need.get("chosen"):
            return c
    return None


def sourcefreeze_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    needs = bundle.get("shot_needs") or []
    body = {"title": title,
            "scenes": len(bundle.get("scenes") or []),
            "needs": len(needs),
            "frozen": sorted(
                sourcefreeze_freeze_hash(c)
                for n in needs
                for c in (n.get("candidates") or [])
                if c.get("file") == n.get("chosen")),
            "total_s": sum(float(s.get("duration_s", 0))
                           for s in bundle.get("scenes") or [])}
    body["compile_hash"] = _sourcefreeze_hash(body)
    return body


def _sourcefreeze_compile_bundle(b):
    return sourcefreeze_compile(b.get("title"), b)


def sourcefreeze_svg_text(bundle):
    needs = bundle.get("shot_needs") or []
    rows = []
    for i, n in enumerate(needs):
        y = 60 + i * 52
        chosen = _chosen(n)
        rows.append(
            '<rect x="20" y="%d" width="680" height="38" '
            'fill="#2e5a7a"/><text x="32" y="%d" fill="#fff" '
            'font-size="14">%s — %s (%s, audition %.0f%%)</text>'
            % (y, y + 24, n["id"], n["chosen"],
               chosen.get("licence"),
               100.0 * sourcefreeze_audition_coverage(chosen)))
    height = 90 + max(1, len(needs)) * 52
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="720" height="%d"><rect width="720" '
            'height="%d" fill="#101418"/><text x="20" y="34" '
            'fill="#fff" font-size="19">sourcefreeze %s</text>%s'
            '</svg>\n' % (height, height, bundle.get("title"),
                          "".join(rows)))


def sourcefreeze_png_bytes(bundle):
    from PIL import Image, ImageDraw
    needs = bundle.get("shot_needs") or []
    height = 120 + max(1, len(needs)) * 54
    img = Image.new("RGB", (720, height), (16, 20, 24))
    draw = ImageDraw.Draw(img)
    draw.text((20, 16), "sourcefreeze %s" % bundle.get("title"),
              fill=(255, 255, 255))
    draw.text((20, 38), "scenes %d needs %d frozen"
              % (len(bundle.get("scenes") or []), len(needs)),
              fill=(255, 220, 120))
    for i, n in enumerate(needs):
        y = 70 + i * 54
        chosen = _chosen(n)
        draw.rectangle([20, y, 700, y + 40], fill=(46, 90, 122),
                       outline=(240, 240, 240))
        draw.text((32, y + 13),
                  "%s — %s (%s, audition %.0f%%)"
                  % (n["id"], n["chosen"], chosen.get("licence"),
                     100.0 * sourcefreeze_audition_coverage(chosen)),
                  fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def sourcefreeze_manifest_text(bundle):
    compiled = _sourcefreeze_compile_bundle(bundle)
    lines = ["sourcefreeze %s" % compiled["title"],
             "scenes %d needs %d total %.1fs"
             % (compiled["scenes"], compiled["needs"],
                compiled["total_s"]),
             "compile %s" % compiled["compile_hash"]]
    for n in bundle.get("shot_needs") or []:
        lines.append("frozen %s %s" % (n["id"], n["chosen"]))
    return "\n".join(lines) + "\n"


def sourcefreeze_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def sourcefreeze_export_csv_text(bundle):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["need", "scene", "chosen", "provider",
                     "licence", "coverage", "freeze"])
    for n in bundle.get("shot_needs") or []:
        chosen = _chosen(n)
        writer.writerow([n["id"], n.get("scene"), n["chosen"],
                         chosen.get("provider"),
                         chosen.get("licence"),
                         "%.2f" % sourcefreeze_audition_coverage(chosen),
                         (n.get("freeze_hash") or "")[:12]])
    return buf.getvalue()


def _sourcefreeze_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("sourcefreeze-invalid-input", "error",
            "sourcefreeze bundle must be a dict",
            "declare a sourcefreeze bundle", "renderer")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("sourcefreeze-board-undeclared", "error",
            "sourcefreeze name not declared",
            "declare board {name}", "renderer")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("sourcefreeze-licence", "error",
            "licence %r is not contract-only "
            "(leeguooooo/motion-use, MIT as Pen "
            "documented 2026-12-12; brief sources "
            "frozen with provider/licence records; "
            "house pattern contract-only, hosted "
            "paid render/stock outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    scenes = d.get("scenes") or []
    if not scenes:
        add("sourcefreeze-brief", "error",
            "no brief scenes declared",
            "declare the brief scenes", "brief")
    cursor = 0.0
    for scene in scenes:
        dur = float(scene.get("duration_s", 0))
        if dur <= 0:
            add("sourcefreeze-brief", "error",
                "scene %s duration %s not positive"
                % (scene.get("id"), dur),
                "give every scene a positive duration",
                "brief")
        start = scene.get("start_s")
        if start is not None and abs(float(start) - cursor) > 1e-6:
            add("sourcefreeze-brief", "error",
                "scene %s starts %s, tiling cursor is %s "
                "(gap or overlap)"
                % (scene.get("id"), start, cursor),
                "tile the brief scenes in order", "brief")
        cursor += dur
        if scene.get("look") not in SOURCEFREEZE_LOOKS:
            add("sourcefreeze-brief", "error",
                "scene %s look %r not a declared "
                "explainer look" % (scene.get("id"),
                                    scene.get("look")),
                "name a declared explainer look", "brief")
    if d.get("declared_total_s") is not None and \
            abs(float(d["declared_total_s"]) - cursor) > 1e-6:
        add("sourcefreeze-brief", "error",
            "declared total %s != tiled scenes %.3f"
            % (d["declared_total_s"], cursor),
            "declare the tiled total", "brief")
    threshold = _sourcefreeze_num(
        d.get("min_audition_coverage", 0.8),
        "min_audition_coverage")
    needs = d.get("shot_needs") or []
    if not needs:
        add("sourcefreeze-candidates", "error",
            "no shot needs declared",
            "declare the shot needs", "candidates")
    scene_ids = {s.get("id") for s in scenes}
    chosen_licences = []
    for need in needs:
        nid = need.get("id")
        if need.get("scene") not in scene_ids:
            add("sourcefreeze-brief", "error",
                "shot need %s names unknown scene %r"
                % (nid, need.get("scene")),
                "name a brief scene", "brief")
        cands = need.get("candidates") or []
        if len(cands) < 2:
            add("sourcefreeze-candidates", "error",
                "shot need %s compares %d candidate(s), "
                "at least two required" % (nid, len(cands)),
                "compare at least two candidates",
                "candidates")
        for c in cands:
            if not str(c.get("provider") or "").strip():
                add("sourcefreeze-licence", "error",
                    "need %s candidate %s records no "
                    "provider" % (nid, c.get("file")),
                    "record every candidate's provider",
                    "licence")
            if c.get("licence") not in SOURCEFREEZE_LICENCES:
                add("sourcefreeze-licence", "error",
                    "need %s candidate %s licence %r not "
                    "allowed/recorded"
                    % (nid, c.get("file"), c.get("licence")),
                    "record an allowed licence", "licence")
        chosen = [c for c in cands
                  if c.get("file") == need.get("chosen")]
        if len(chosen) != 1:
            add("sourcefreeze-candidates", "error",
                "shot need %s chosen %r is not exactly "
                "one candidate" % (nid, need.get("chosen")),
                "choose exactly one candidate",
                "candidates")
            continue
        chosen = chosen[0]
        chosen_licences.append(chosen.get("licence"))
        best = sourcefreeze_best(need)
        if best is not chosen and \
                not str(need.get("justification") or "").strip():
            add("sourcefreeze-candidates", "error",
                "shot need %s chose %s (score %s) over "
                "best %s (score %s) without justification"
                % (nid, chosen.get("file"),
                   chosen.get("score"), best.get("file"),
                   best.get("score")),
                "choose the best scored or justify",
                "candidates")
        if need.get("freeze_hash") != \
                sourcefreeze_freeze_hash(chosen):
            add("sourcefreeze-frozen", "error",
                "shot need %s freeze hash does not "
                "recompute for chosen %s"
                % (nid, chosen.get("file")),
                "ship the recomputed freeze hash", "frozen")
        cov = sourcefreeze_audition_coverage(chosen)
        if cov < threshold - 1e-9:
            add("sourcefreeze-audition", "error",
                "shot need %s audition coverage %.2f "
                "below threshold %.2f"
                % (nid, cov, threshold),
                "audition the chosen candidate further",
                "audition")
    if chosen_licences and \
            all(x == "own" for x in chosen_licences):
        add("sourcefreeze-all-own", "warning",
            "every chosen source is own-licensed; the "
            "external-source licence path is untested",
            "freeze an external source or accept the "
            "all-own bundle", "licence")
    for key in ("renderer", "fallback_renderer"):
        if d.get(key) not in SOURCEFREEZE_LOCAL:
            add("sourcefreeze-renderer", "error",
                "%s %r is not local (hosted/paid "
                "services block)" % (key, d.get(key)),
                "render locally with a local fallback",
                "renderer")
    if d.get("renderer") == d.get("fallback_renderer"):
        add("sourcefreeze-renderer", "error",
            "fallback renderer must differ from the "
            "primary",
            "declare a different local fallback",
            "renderer")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _sourcefreeze_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("sourcefreeze-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"scenes": len(scenes), "needs": len(needs),
                 "frozen": len(compiled["frozen"]),
                 "total_s": compiled["total_s"],
                 "compile_hash": compiled["compile_hash"],
                 "sourcefreeze_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("sourcefreeze-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["sourcefreeze_ready"] = False
        if complete:
            if rendered != compiled:
                add("sourcefreeze-rendered-mismatch",
                    "error",
                    "rendered sourcefreeze compile differs "
                    "from sourcefreeze_compile output",
                    "ship sourcefreeze_compile(...) "
                    "verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SOURCEFREEZE_STATUSES:
        add("sourcefreeze-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("sourcefreeze-output-failed", "error",
            "sourcefreeze marked failed",
            "re-freeze the sources; do not ship", "ship")
    return findings, complete, verified, facts


def _sourcefreeze_evaluate(d):
    raw, complete, verified, facts = \
        _sourcefreeze_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "sourcefreeze-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "sourcefreeze-accept-unknown-code",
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


def _sourcefreeze_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("sourcefreeze bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "scenes",
            "shot_needs", "declared_total_s",
            "min_audition_coverage", "renderer",
            "fallback_renderer", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def sourcefreeze_plan(d):
    """تخطّط بوابة sourcefreeze: board/licence/title/
    scenes/shot_needs/renderer + rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا."""
    return _gate_plan("sourcefreeze",
                      _sourcefreeze_normalise,
                      _sourcefreeze_evaluate, d)


sourcefreeze_check = _gate_check_fn(
    "sourcefreeze", "a", _sourcefreeze_evaluate,
    "sourcefreeze_coverage",
    doc="تتحقق من قاموس :func:`sourcefreeze_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


sourcefreeze_report = _gate_report_fn(
    "sourcefreeze", sourcefreeze_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def sourcefreeze_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    sourcefreeze الخاصة (الكود ثم الشدة بين قوسين)."""
    result = sourcefreeze_check(plan)
    lines = ["sourcefreeze: %d error(s), %d warning(s), "
             "sourcefreeze_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["sourcefreeze_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def sourcefreeze_coverage():
    """ضمانات sourcefreeze السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (مشاهد الموجز تبلّط الكلي المعلن بالترتيب
    وكلٌّ يسمي مظهره، كل احتياج لقطة يقارن مرشحين
    على الأقل ويختار الأعلى درجة أو يبرّر، كل مرشح
    يسجل مزوّدًا ورخصة مسموحة، الملف المختار مجمّد
    ببصمة تعاد من الملف والمزوّد والرخصة والمدة،
    تغطية معاينة المختار تلائم العتبة المعلنة،
    المصيّر الأساسي والبديل محليان)؛ خدمات المضيف
    المستضافة المدفوعة واعتماداته
    (leeguooooo/motion-use، MIT كما دوّنها القلم،
    عقد فقط) تبقى خارجًا."""
    return _gate_coverage(SOURCEFREEZE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SOURCEFREEZE_GUARANTEES])


def _handler(payload):
    """حكم film.sourcefreeze على حزمة معلنة.

    بحمولة فيها title وshot_needs بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")؛ حزمة داخل مفتاح bundle تُفك
    أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("sourcefreeze needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("shot_needs") is None:
            raise ValueError(
                "sourcefreeze needs rendered, or "
                "title+shot_needs")
        bundle["rendered"] = \
            _sourcefreeze_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = sourcefreeze_report(sourcefreeze_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة تجميد مصادر موجز قبل التصيير: مشاهد الموجز تبلّط الكلي المعلن بالترتيب وكلٌّ يسمي مظهره الشرحي، وكل احتياج لقطة يقارن مرشحين على الأقل ويختار الأعلى درجة أو يبرّر غيره، وكل مرشح يسجل مزوّدًا ورخصة مسموحة والرخص المجهولة تحظر، والملف المختار مجمّد ببصمة تعاد من الملف والمزوّد والرخصة والمدة، وتغطية معاينة المختار (المعايَن على المدة) تلائم العتبة المعلنة، والمصيّر الأساسي والبديل محليان وخدمات التصيير المستضافة المدفوعة تحظر، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (sourcefreeze brief candidates licence frozen audition renderer ship sources freeze)',
        'board{name}, licence, title, scenes, shot_needs, declared_total_s, min_audition_coverage, renderer, fallback_renderer, rendered? | title+shot_needs, accepted?'),
}


def sourcefreeze_demo_bundle():
    scenes = [
        {"id": "hook", "start_s": 0.0, "duration_s": 6.0,
         "look": "kinetic-type"},
        {"id": "proof", "start_s": 6.0, "duration_s": 10.0,
         "look": "chart-story"},
        {"id": "close", "start_s": 16.0, "duration_s": 5.0,
         "look": "quote-card"}]
    needs = [
        {"id": "harbour-dawn", "scene": "hook",
         "chosen": "harbour_a.mp4",
         "candidates": [
             {"file": "harbour_a.mp4", "provider": "own-shoot",
              "licence": "own", "duration_s": 12.0,
              "auditioned_s": 11.0, "score": 9},
             {"file": "harbour_b.mp4", "provider": "archive",
              "licence": "public-domain", "duration_s": 20.0,
              "auditioned_s": 20.0, "score": 7}]},
        {"id": "chart-bed", "scene": "proof",
         "chosen": "paper_texture.png",
         "candidates": [
             {"file": "paper_texture.png", "provider": "local",
              "licence": "CC0", "duration_s": 10.0,
              "auditioned_s": 10.0, "score": 8},
             {"file": "linen_texture.png", "provider": "local",
              "licence": "CC-BY", "duration_s": 10.0,
              "auditioned_s": 9.0, "score": 6}]},
        {"id": "closing-music", "scene": "close",
         "chosen": "oud_loop.wav",
         "candidates": [
             {"file": "oud_loop.wav",
              "provider": "own-recording",
              "licence": "own", "duration_s": 30.0,
              "auditioned_s": 27.0, "score": 9},
             {"file": "piano_loop.wav", "provider": "archive",
              "licence": "CC-BY", "duration_s": 30.0,
              "auditioned_s": 30.0, "score": 5}]}]
    for n in needs:
        n["freeze_hash"] = sourcefreeze_freeze_hash(_chosen(n))
    bundle = {"board": {"name": "sourcefreeze-harbour-demo"},
              "licence": "contract-only",
              "title": "sourcefreeze-harbour-demo",
              "scenes": scenes, "shot_needs": needs,
              "declared_total_s": 21.0,
              "min_audition_coverage": 0.8,
              "renderer": "native-local",
              "fallback_renderer": "chrome-local"}
    compiled = _sourcefreeze_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
