"""
بوابة حزم مهارات موشن مفحوصة ذاتيًا
(film.packcheck).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``packcheck`` في القلم الحي (run230، دلتا
بعد نقطة التثبيت 95e56e2): أفكار سير عمل مدروسة
2026-12-12 من iart-ai/motion-skills (MIT كما
دوّنها القلم، عقد فقط؛ مكتبة مهارات رسوم حركة
لوكلاء برمجة منظمة حزمًا قابلة للتثبيت منفصلة
حسب الجمهور، كل مهارة مجلد مكتمل ذاتيًا فيه
SKILL.md ومراجع وأدوات فحص ذاتي صغيرة — تجميد
إطار وبلاط ورقة تماس ومسبار MP4 — فيفحص الوكيل
مخرجه بنفسه قبل التسليم؛ فيديوهات الإطلاق
تتبع كل حقيقة على الشاشة لملف مصدر، ورسوم
بيانية متحركة تبقى دقيقة في كل إطار). لا كود
ولا نص ولا بيانات منسوخة. الخدمة المستضافة
المدفوعة وأوقات التشغيل ذات شروط رخصة مدفوعة
تبقى خارجًا: المهارات هنا محلية فقط. البوابة
تعيد حساب كل ادعاء من الحزمة المعلنة محليًا
وتصيّر لوحة الحزم محليًا: عدّات الحزم، وتثبيت
المختار فقط، واكتمال المجلدات، وتتبع الحقائق،
ودقة الرسم البياني، وفحص تسليم
التجميد/التماس/المسبار. المضيف وخدمته
واعتماداته تبقى خارجًا، ولا يُدّعى أن المضيف
شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.skillroute`` توجيه مهارة لمهمة؛
packcheck تحكم حزم المهارات نفسها: اختيارها
ومجلداتها وحقائقها وتسليمها المفحوص ذاتيًا.

- :func:`packcheck_install_set` مجموعة التثبيت معادة.
- :func:`packcheck_chart_value` قيمة رسم دقيقة.
- :func:`packcheck_contact_tiles` بلاطات ورقة التماس.
- :func:`packcheck_compile` تجميع العقد وحكمه.
- :func:`packcheck_png_bytes` لوحة الحزم.
- :func:`packcheck_svg_text` ملخص SVG.
- :func:`packcheck_manifest_text` بيان العقد.
- :func:`packcheck_export_json_text` تصدير JSON.
- :func:`packcheck_export_csv_text` تصدير CSV.
- :func:`packcheck_demo_bundle` حزمة العرض الواقعية.
البوابة ``packcheck_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, packs,
skills, declared_total, selected_packs,
install_set, sources, facts, chart, handover,
compile_hash, rendered, status, accepted} بثماني
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: اختيار كل الحزم يجعل مسار «المختار
فقط» غير مُختبَر فتحذّر (القلم لا تحذير عنده؛
موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف iart-ai/motion-skills (MIT كما
دوّنها القلم، عقد فقط) وخدمته المستضافة
المدفوعة وأوقات تشغيله ذات الرخص المدفوعة
واعتماداته تبقى خارجًا؛ البوابة تحسب وتصيّر
وتحكم هنا محليًا.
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

CAPABILITY = "film.packcheck"

PACKCHECK_GUARANTEES = (
    ("packs", "pack skill counts sum to the declared total and "
     "every skill belongs to exactly one pack"),
    ("select", "the install set is exactly the skills of the "
     "selected packs — nothing unselected is installed"),
    ("folder", "every installed skill folder carries SKILL.md, "
     "references and the freeze/contact/probe self-check toolkit"),
    ("facts", "every on-screen fact traces to a source file and "
     "line whose hash recomputes and which contains the value"),
    ("chart", "animated chart frames recompute exactly from the "
     "data rows and land on the true values, never overshooting"),
    ("handover", "freeze-frame hash, contact-sheet tile count and "
     "probe duration/fps/size match the declared render"),
    ("local", "skill licences are permissive and runtimes are "
     "local; paid-licence runtimes and hosted services block"),
    ("ship", "compile shipped verbatim and hashed"))
PACKCHECK_STATUSES = ("completed", "failed")
PACKCHECK_LICENCES = ("MIT", "Apache-2.0", "BSD-3-Clause")
PACKCHECK_LOCAL_RUNTIMES = ("local", "mock", "living-pen",
                            "ffmpeg", "canvas", "manim-local")
PACKCHECK_SELFCHECK_TOOLS = ("freeze", "contact", "probe")

_packcheck_num = _gate_num_finite_named
_packcheck_hash = _gate_hash


def packcheck_install_set(bundle):
    """Skills installed by the selected packs, recomputed."""
    selected = set(bundle.get("selected_packs") or [])
    installed = []
    for pack in bundle.get("packs") or []:
        if pack["id"] in selected:
            installed.extend(pack.get("skills") or [])
    return sorted(installed)


def packcheck_chart_value(row, progress):
    """Exact animated value of one data row at progress 0..1."""
    start = float(row.get("from", 0.0))
    target = float(row["value"])
    p = min(max(_packcheck_num(progress, "progress"), 0.0), 1.0)
    return start + (target - start) * p


def packcheck_contact_tiles(duration_s, interval_s):
    if interval_s <= 0:
        return 0
    return int(math.ceil(float(duration_s) / float(interval_s)))


def packcheck_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    body = {"title": title,
            "install_set": packcheck_install_set(bundle),
            "total_skills": sum(len(p.get("skills") or [])
                                for p in bundle.get("packs")
                                or []),
            "facts": len(_packcheck_facts(bundle))}
    body["compile_hash"] = _packcheck_hash(body)
    return body


def _packcheck_facts(b):
    # plan dicts carry gate "facts"; bundle facts ride
    # as "source_facts" after normalise.
    facts = b.get("source_facts")
    if facts is None and isinstance(b.get("facts"), list):
        facts = b["facts"]
    return facts or []


def _packcheck_compile_bundle(b):
    return packcheck_compile(b.get("title"), b)


def packcheck_svg_text(bundle):
    packs = bundle.get("packs") or []
    selected = set(bundle.get("selected_packs") or [])
    rows = []
    for i, pack in enumerate(packs):
        y = 60 + i * 52
        fill = "#2e7a5c" if pack["id"] in selected else "#444c55"
        rows.append(
            '<rect x="20" y="%d" width="680" height="38" '
            'fill="%s"/><text x="32" y="%d" fill="#fff" '
            'font-size="14">%s — %d skills%s</text>'
            % (y, fill, y + 24, pack["id"],
               len(pack.get("skills") or []),
               " (installed)" if pack["id"] in selected
               else ""))
    height = 90 + max(1, len(packs)) * 52
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="720" height="%d"><rect width="720" '
            'height="%d" fill="#101a14"/><text x="20" y="34" '
            'fill="#fff" font-size="19">packcheck %s</text>%s'
            '</svg>\n' % (height, height, bundle.get("title"),
                          "".join(rows)))


def packcheck_png_bytes(bundle):
    from PIL import Image, ImageDraw
    packs = bundle.get("packs") or []
    selected = set(bundle.get("selected_packs") or [])
    height = 120 + max(1, len(packs)) * 54
    img = Image.new("RGB", (720, height), (16, 26, 20))
    draw = ImageDraw.Draw(img)
    draw.text((20, 16), "packcheck %s" % bundle.get("title"),
              fill=(255, 255, 255))
    draw.text((20, 38),
              "packs %d skills %d installed %d"
              % (len(packs), len(bundle.get("skills") or []),
                 len(packcheck_install_set(bundle))),
              fill=(255, 220, 120))
    for i, pack in enumerate(packs):
        y = 70 + i * 54
        fill = (46, 122, 92) if pack["id"] in selected \
            else (68, 76, 85)
        draw.rectangle([20, y, 700, y + 40], fill=fill,
                       outline=(240, 240, 240))
        draw.text((32, y + 13),
                  "%s — %d skills%s"
                  % (pack["id"], len(pack.get("skills") or []),
                     " (installed)"
                     if pack["id"] in selected else ""),
                  fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def packcheck_manifest_text(bundle):
    compiled = _packcheck_compile_bundle(bundle)
    lines = ["packcheck %s" % compiled["title"],
             "total skills %d installed %d facts %d"
             % (compiled["total_skills"],
                len(compiled["install_set"]),
                compiled["facts"]),
             "compile %s" % compiled["compile_hash"],
             "install " + ",".join(compiled["install_set"])]
    return "\n".join(lines) + "\n"


def packcheck_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def packcheck_export_csv_text(bundle):
    installed = set(packcheck_install_set(bundle))
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["pack", "skill", "licence", "runtime",
                     "installed"])
    for skill in bundle.get("skills") or []:
        writer.writerow([skill.get("pack"), skill["id"],
                         skill.get("licence"),
                         skill.get("runtime"),
                         skill["id"] in installed])
    return buf.getvalue()


def _packcheck_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("packcheck-invalid-input", "error",
            "packcheck bundle must be a dict",
            "declare a packcheck bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("packcheck-board-undeclared", "error",
            "packcheck name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("packcheck-licence", "error",
            "licence %r is not contract-only "
            "(iart-ai/motion-skills, MIT as Pen "
            "documented 2026-12-12; motion-skill packs, "
            "self-checked folders, traced facts; house "
            "pattern contract-only, hosted paid service "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    packs = d.get("packs") or []
    skills = {s["id"]: s for s in d.get("skills") or []}
    if not packs:
        add("packcheck-packs", "error",
            "no packs declared",
            "declare at least one pack", "packs")
    selected = set(d.get("selected_packs") or [])
    if packs and selected >= {p["id"] for p in packs}:
        add("packcheck-all-selected", "warning",
            "bundle selects every pack; the "
            "install-only-what-you-selected path is "
            "untested",
            "select a subset or accept the "
            "all-selected bundle", "select")
    seen = {}
    for pack in packs:
        for sid in pack.get("skills") or []:
            if sid in seen:
                add("packcheck-packs", "error",
                    "skill %s in two packs %s and %s"
                    % (sid, seen[sid], pack["id"]),
                    "give every skill exactly one pack",
                    "packs")
            seen[sid] = pack["id"]
            skill = skills.get(sid)
            if skill is None:
                add("packcheck-packs", "error",
                    "pack %s lists unknown skill %s"
                    % (pack["id"], sid),
                    "declare every listed skill", "packs")
            elif skill.get("pack") != pack["id"]:
                add("packcheck-packs", "error",
                    "skill %s declares pack %s, listed "
                    "in %s" % (sid, skill.get("pack"),
                               pack["id"]),
                    "make the skill's pack agree", "packs")
    for sid in skills:
        if sid not in seen:
            add("packcheck-packs", "error",
                "skill %s belongs to no pack" % sid,
                "place every skill in a pack", "packs")
    if d.get("declared_total") is not None and \
            d["declared_total"] != len(seen):
        add("packcheck-packs", "error",
            "declared total %s != counted skills %d"
            % (d["declared_total"], len(seen)),
            "declare the counted total", "packs")
    installed = packcheck_install_set(d)
    if sorted(d.get("install_set") or []) != installed:
        add("packcheck-select", "error",
            "install set %s != selected packs' skills "
            "%s" % (sorted(d.get("install_set") or []),
                    installed),
            "install exactly the selected packs' "
            "skills", "select")
    if not installed:
        add("packcheck-select", "error",
            "no pack selected; nothing to install",
            "select at least one pack", "select")
    for sid in installed:
        skill = skills.get(sid) or {}
        files = skill.get("files") or {}
        for part in ("skill_md", "references", "scripts"):
            if not str(files.get(part) or "").strip():
                add("packcheck-folder", "error",
                    "skill %s folder missing %s"
                    % (sid, part),
                    "carry SKILL.md, references and "
                    "scripts in every folder", "folder")
        tools = set(skill.get("selfcheck_tools") or [])
        missing = [t for t in PACKCHECK_SELFCHECK_TOOLS
                   if t not in tools]
        if missing:
            add("packcheck-folder", "error",
                "skill %s self-check toolkit missing "
                "%s" % (sid, ",".join(missing)),
                "carry freeze, contact and probe",
                "folder")
        if skill.get("licence") not in PACKCHECK_LICENCES:
            add("packcheck-local", "error",
                "skill %s licence %r is not permissive"
                % (sid, skill.get("licence")),
                "use a permissive skill licence", "local")
        if skill.get("runtime") not in \
                PACKCHECK_LOCAL_RUNTIMES:
            add("packcheck-local", "error",
                "skill %s runtime %r is not local "
                "(paid-licence or hosted runtimes block)"
                % (sid, skill.get("runtime")),
                "use a local runtime", "local")
    sources = d.get("sources") or {}
    for fact in _packcheck_facts(d):
        lines = sources.get(fact.get("source_file"))
        if lines is None:
            add("packcheck-facts", "error",
                "fact %r traces to unknown file %r"
                % (fact.get("text"), fact.get("source_file")),
                "trace every fact to a source file",
                "facts")
            continue
        line_no = fact.get("source_line")
        if not isinstance(line_no, int) or \
                not 1 <= line_no <= len(lines):
            add("packcheck-facts", "error",
                "fact %r line %r outside %s"
                % (fact.get("text"), line_no,
                   fact.get("source_file")),
                "trace every fact to a real line", "facts")
            continue
        line = lines[line_no - 1]
        digest = hashlib.sha256(line.encode()).hexdigest()
        if digest != fact.get("source_hash"):
            add("packcheck-facts", "error",
                "fact %r source line hash does not "
                "recompute" % fact.get("text"),
                "ship the recomputed line hash", "facts")
        if str(fact.get("value")) not in line:
            add("packcheck-facts", "error",
                "fact value %r not present in traced "
                "line %r" % (fact.get("value"), line),
                "trace the value to a line containing "
                "it", "facts")
    chart = d.get("chart") or {}
    rows = chart.get("rows") or []
    for frame in chart.get("frames") or []:
        progress = frame.get("progress")
        values = frame.get("values") or []
        if len(values) != len(rows):
            add("packcheck-chart", "error",
                "frame at progress %s has %d values "
                "for %d rows" % (progress, len(values),
                                 len(rows)),
                "value every row in every frame", "chart")
            continue
        for row, value in zip(rows, values):
            exact = packcheck_chart_value(row, progress)
            if abs(float(value) - exact) > 1e-9:
                add("packcheck-chart", "error",
                    "row %s at progress %s shows %s, "
                    "exact value is %s"
                    % (row.get("label"), progress, value,
                       exact),
                    "recompute chart frames exactly",
                    "chart")
            lo = min(float(row.get("from", 0.0)),
                     float(row["value"]))
            hi = max(float(row.get("from", 0.0)),
                     float(row["value"]))
            if not lo - 1e-9 <= float(value) <= hi + 1e-9:
                add("packcheck-chart", "error",
                    "row %s value %s overshoots [%s, %s]"
                    % (row.get("label"), value, lo, hi),
                    "never overshoot the true value",
                    "chart")
    frames = chart.get("frames") or []
    if rows and (not frames or
                 frames[-1].get("progress") != 1.0):
        add("packcheck-chart", "error",
            "chart never lands on the true values "
            "(no final progress=1.0 frame)",
            "land the chart on the true values", "chart")
    hand = d.get("handover") or {}
    declared = hand.get("declared") or {}
    probe = hand.get("probe") or {}
    if hand.get("freeze_hash") != _packcheck_hash(
            hand.get("freeze_state") or {}):
        add("packcheck-handover", "error",
            "freeze-frame hash does not recompute "
            "from the frozen frame state",
            "ship the recomputed freeze hash", "handover")
    tiles = packcheck_contact_tiles(
        declared.get("duration_s", 0),
        hand.get("contact_interval_s", 0))
    if hand.get("contact_tiles") != tiles:
        add("packcheck-handover", "error",
            "contact sheet has %s tiles, recomputed "
            "%d" % (hand.get("contact_tiles"), tiles),
            "tile the contact sheet as recomputed",
            "handover")
    if abs(float(probe.get("duration_s", -1)) -
           float(declared.get("duration_s", 0))) > 0.05:
        add("packcheck-handover", "error",
            "probe duration %s != declared %s"
            % (probe.get("duration_s"),
               declared.get("duration_s")),
            "probe the declared render", "handover")
    for key in ("fps", "width", "height"):
        if probe.get(key) != declared.get(key):
            add("packcheck-handover", "error",
                "probe %s %s != declared %s"
                % (key, probe.get(key), declared.get(key)),
                "probe the declared render", "handover")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _packcheck_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("packcheck-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"packs": len(packs),
                 "skills": len(skills),
                 "installed": len(installed),
                 "facts": len(_packcheck_facts(d)),
                 "compile_hash": compiled["compile_hash"],
                 "packcheck_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("packcheck-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["packcheck_ready"] = False
        if complete:
            if rendered != compiled:
                add("packcheck-rendered-mismatch", "error",
                    "rendered packcheck compile differs "
                    "from packcheck_compile output",
                    "ship packcheck_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in PACKCHECK_STATUSES:
        add("packcheck-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("packcheck-output-failed", "error",
            "packcheck marked failed",
            "re-check the packs; do not ship", "ship")
    return findings, complete, verified, facts


def _packcheck_evaluate(d):
    raw, complete, verified, facts = \
        _packcheck_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "packcheck-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "packcheck-accept-unknown-code",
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


def _packcheck_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("packcheck bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "packs", "skills",
            "declared_total", "selected_packs", "install_set",
            "sources", "chart", "handover",
            "compile_hash")}
    out["source_facts"] = _packcheck_facts(d)
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def packcheck_plan(d):
    """تخطّط بوابة packcheck: board/licence/title/
    packs/skills/selected/facts/chart/handover +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("packcheck", _packcheck_normalise,
                      _packcheck_evaluate, d)


packcheck_check = _gate_check_fn(
    "packcheck", "a", _packcheck_evaluate,
    "packcheck_coverage",
    doc="تتحقق من قاموس :func:`packcheck_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


packcheck_report = _gate_report_fn(
    "packcheck", packcheck_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def packcheck_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    packcheck الخاصة (الكود ثم الشدة بين قوسين)."""
    result = packcheck_check(plan)
    lines = ["packcheck: %d error(s), %d warning(s), "
             "packcheck_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["packcheck_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def packcheck_coverage():
    """ضمانات packcheck الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (عدّات الحزم تجمع للكل المعلن وكل
    مهارة في حزمة واحدة، مجموعة التثبيت مهارات
    الحزم المختارة بالضبط، كل مجلد مثبت يحمل
    SKILL.md ومراجع وأدوات تجميد/تماس/مسبار، كل
    حقيقة تتبع لملف وسطر بصمته تعاد وفيه القيمة،
    إطارات الرسم تعاد بدقة وتهبط على القيم
    الحقيقية بلا تجاوز، بصمة التجميد وبلاطات
    التماس ومسبار المدة/الإطارات/الحجم تطابق
    المعلن، رخص متساهلة وأوقات تشغيل محلية)؛
    خدمة المضيف المستضافة المدفوعة وأوقات
    تشغيله ذات الرخص المدفوعة واعتماداته
    (iart-ai/motion-skills، MIT كما دوّنها
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(PACKCHECK_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in PACKCHECK_GUARANTEES])


def _handler(payload):
    """حكم film.packcheck على حزمة معلنة.

    بحمولة فيها title وpacks بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")؛ حزمة داخل مفتاح bundle تُفك
    أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("packcheck needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("packs") is None:
            raise ValueError(
                "packcheck needs rendered, or "
                "title+packs")
        bundle["rendered"] = _packcheck_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = packcheck_report(packcheck_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة حزم مهارات موشن مفحوصة ذاتيًا: عدّات الحزم تجمع للكل المعلن وكل مهارة في حزمة واحدة بالضبط، ومجموعة التثبيت مهارات الحزم المختارة بالضبط لا شيء غير مختار يُثبَّت، وكل مجلد مهارة مثبت يحمل SKILL.md ومراجع وأدوات الفحص الذاتي تجميد/تماس/مسبار، وكل حقيقة على الشاشة تتبع لملف مصدر وسطر بصمته تعاد وفيه القيمة، وإطارات الرسم البياني المتحرك تعاد بدقة من صفوف البيانات وتهبط على القيم الحقيقية بلا تجاوز أبدًا، وبصمة إطار التجميد وعدد بلاطات ورقة التماس ومسبار المدة والإطارات والحجم تطابق التصيير المعلن، ورخص المهارات متساهلة وأوقات التشغيل محلية وأوقات الرخص المدفوعة والخدمات المستضافة تحظر، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (packcheck packs select folder facts chart handover local ship motion skills self-check)',
        'board{name}, licence, title, packs, skills, selected_packs, install_set, sources, facts, chart, handover, rendered? | title+packs, accepted?'),
}


def _demo_skill(sid, pack, runtime="canvas"):
    return {"id": sid, "pack": pack, "licence": "MIT",
            "runtime": runtime,
            "files": {"skill_md": "sha256:%s-md" % sid,
                      "references": "sha256:%s-refs" % sid,
                      "scripts": "sha256:%s-scripts" % sid},
            "selfcheck_tools": list(PACKCHECK_SELFCHECK_TOOLS)}


def packcheck_demo_bundle():
    packs = [
        {"id": "shortform", "audience": "reels creators",
         "skills": ["beat-cuts", "caption-pop"]},
        {"id": "data", "audience": "analysts",
         "skills": ["chart-exact", "counter-cards"]},
        {"id": "explainer", "audience": "educators",
         "skills": ["narrated-board"]}]
    skills = [_demo_skill("beat-cuts", "shortform"),
              _demo_skill("caption-pop", "shortform"),
              _demo_skill("chart-exact", "data"),
              _demo_skill("counter-cards", "data"),
              _demo_skill("narrated-board", "explainer",
                          runtime="ffmpeg")]
    sources = {"README.md": [
        "# Lantern Board",
        "Renders a 24 second narrated board locally.",
        "Ships 5 motion skills in 3 packs."]}
    facts = []
    for text, value, line_no in (
            ("24 second board", "24", 2),
            ("5 motion skills", "5", 3),
            ("3 packs", "3", 3)):
        line = sources["README.md"][line_no - 1]
        facts.append({
            "text": text, "value": value,
            "source_file": "README.md",
            "source_line": line_no,
            "source_hash": hashlib.sha256(
                line.encode()).hexdigest()})
    rows = [{"label": "views", "from": 0, "value": 1200},
            {"label": "saves", "from": 100, "value": 340}]
    frames = [{"progress": p,
               "values": [packcheck_chart_value(r, p)
                          for r in rows]}
              for p in (0.0, 0.25, 0.5, 1.0)]
    freeze_state = {"t": 12.0, "shown": ["title", "chart"]}
    bundle = {"board": {"name": "packcheck-lantern-demo"},
              "licence": "contract-only",
              "title": "packcheck-lantern-demo",
              "packs": packs, "skills": skills,
              "declared_total": 5,
              "selected_packs": ["shortform", "data"],
              "sources": sources, "facts": facts,
              "chart": {"rows": rows, "frames": frames},
              "handover": {
                  "declared": {"duration_s": 24.0, "fps": 30,
                               "width": 1080, "height": 1920},
                  "probe": {"duration_s": 24.02, "fps": 30,
                            "width": 1080, "height": 1920},
                  "freeze_state": freeze_state,
                  "freeze_hash": _packcheck_hash(freeze_state),
                  "contact_interval_s": 2.0,
                  "contact_tiles": packcheck_contact_tiles(
                      24.0, 2.0)}}
    bundle["install_set"] = packcheck_install_set(bundle)
    compiled = _packcheck_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
