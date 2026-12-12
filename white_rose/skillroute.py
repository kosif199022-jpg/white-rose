"""
بوابة عقد كتالوج مهارات مستقلة وتوجيه مهمة إليها
(film.skillroute).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``skillroute`` في القلم الحي: كتالوج مهارات
وكيل مستقلة قابلة للبحث، تُوجَّه المهمة إلى أصغر
مجموعة مؤهلة تغطي قدراتها المطلوبة، وتُثبَّت
بمسارات محسوبة لكل أداة. هنا تُعاد حسابات اتساق
الكتالوج والفهرس وترتيب البحث والخطة الدنيا
ومسارات التثبيت محليًا، وتُصيَّر لوحة التوجيه
محليًا. نموذج TerminalSkills/skills مدروس منها
(Apache-2.0 كما دوّنها القلم في مسح الاكتشاف
run 217: مكتبة مهارات وكيل مفتوحة، كل مهارة
SKILL.md مستقل تحت skills/<name>/ وبجانبه ملف
درجة مولّد وجذر كتالوج skills/index.json، بمعيار
مفتوح تعمل به المهارة نفسها عبر أدوات وكيل عدة،
قابلة للتثبيت بالاسم في مجلد مهارات الأداة، مع
موجّه مستضاف يعرض search / get / plan-task ليجد
الوكيل المهارة الصحيحة لمهمة ويحمّلها بنفسه؛
عقد فقط، وكلاء المضيف وموجّهه المستضاف ونماذجه
خارجًا) — لا كود ولا نص مضمّن، ولا يُدّعى أن
المضيف شُغّل. (بحث skillroute في ملفات .md
بمجلد القلم لم يجد توثيقًا إضافيًا؛ التوثيق
المعتمد هنا هو ما دوّنه القلم في وحدة البوابة
نفسها.)

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث skillroute في white_rose لم يجد شيئًا):
``film.shipflow`` تحكم على جولة تسليم واحدة
و``film.lanequeue`` على مسارات متوازية؛
skillroute تحكم على اختيار مهارات من كتالوج
لمهمة: اتساق كتالوج وفهرس ودرجات جودة وترتيب
بحث معاد حسابه وخطة تغطية دنيا دقيقة ومسارات
تثبيت لكل أداة.

- :func:`skillroute_search` ترتيب بحث معاد حسابه.
- :func:`skillroute_minimal_plan` أصغر تغطية دقيقة.
- :func:`skillroute_install_paths` مسارات التثبيت.
- :func:`skillroute_compile` تجميع التوجيه وحكمه.
- :func:`skillroute_png_bytes` لوحة التوجيه.
- :func:`skillroute_svg_text` ملخص SVG.
- :func:`skillroute_manifest_text` بيان التوجيه.
- :func:`skillroute_export_json_text` تصدير JSON.
- :func:`skillroute_export_csv_text` تصدير CSV.
البوابة ``skillroute_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, catalog,
index, search, task, install, width, height,
rendered, status, accepted} بتسع ضمانات. الإعفاءات
بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعدا العدد والبصمة
مربوطان بالمشترك (طيّ تدقيق 210). تحذير واحد خاص
بالوردة: التثبيت لأداة واحدة فقط يجعل قابلية
النقل بين الأدوات غير مُختبَرة فيحذّر (القلم لا
تحذير عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف TerminalSkills/skills (Apache-2.0
كما دوّنها القلم، عقد فقط) ووكلاؤه وموجّهه
المستضاف ونماذجه يبقون خارجًا؛ البوابة تحسب
وتصيّر وتحكم هنا محليًا.
"""

import csv
import hashlib
import io
import itertools
import json
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.skillroute"

SKILLROUTE_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("catalog", "every entry is a standalone skill: slug "
     "name, category, description, triggers, capabilities, "
     "supported tools, permissive licence, path "
     "skills/<name>/SKILL.md, single file"),
    ("index", "the catalog index lists exactly the catalog "
     "names, sorted, no duplicates, no ghosts"),
    ("scores", "every skill carries a 0-100 quality score; "
     "a below-threshold skill is never routed to"),
    ("search", "search ranking is recomputed from the query "
     "(trigger > name/capability > description, ties by "
     "name); declared results must match the recomputation"),
    ("plan", "the task plan is the exact minimal set of "
     "eligible skills covering every required capability, "
     "recomputed, not declared"),
    ("install", "install paths are recomputed per tool for "
     "exactly the planned skills; nothing extra is "
     "installed"),
    ("rendered", "the routing board is really rendered "
     "locally and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
SKILLROUTE_STATUSES = ("completed", "failed")
SKILLROUTE_MAX_ITEMS = 65536
SKILLROUTE_MIN_SCORE = 50
SKILLROUTE_TOOLS = {
    "claude-code": ".claude/skills/{name}/SKILL.md",
    "codex": ".codex/skills/{name}/SKILL.md",
    "gemini-cli": ".gemini/skills/{name}/SKILL.md",
    "cursor": ".cursor/skills/{name}/SKILL.md"}
SKILLROUTE_LICENCES = ("Apache-2.0", "MIT", "BSD-3-Clause")
_SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

_skillroute_num = _gate_num_finite_named
_skillroute_hash = _gate_hash


def _tokens(text):
    return [t for t in re.split(r"[^a-z0-9]+",
                                str(text or "").lower()) if t]


def skillroute_search(catalog, query, limit=5):
    """ترتيب معاد حسابه: رمز مشغّل 3، رمز اسم أو
    قدرة 2، رمز وصف 1؛ الموجب فقط، والتعادل
    بالاسم، وأول ``limit``."""
    terms = set(_tokens(query))
    scored = []
    for entry in catalog or []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("name") or "")
        triggers, caps = set(), set()
        for trig in entry.get("triggers") or []:
            triggers.update(_tokens(trig))
        for cap in entry.get("capabilities") or []:
            caps.update(_tokens(cap))
        score = (3 * len(terms & triggers)
                 + 2 * len(terms & set(_tokens(name)))
                 + 2 * len(terms & caps)
                 + len(terms & set(_tokens(
                     entry.get("description")))))
        if score > 0:
            scored.append((name, score))
    scored.sort(key=lambda pair: (-pair[1], pair[0]))
    return [name for name, _ in scored[:max(0, int(limit))]]


def skillroute_minimal_plan(catalog, required):
    """أصغر تغطية دقيقة: أصغر مجموعة مهارات مؤهلة
    بالدرجة تغطي كل قدرة مطلوبة؛ التعادل بأصغر
    توبل مرتّب معجميًا. يعيد (الخطة، غير المغطى)."""
    required = sorted({str(r) for r in required or []
                       if str(r).strip()})
    eligible = []
    for entry in catalog or []:
        if not isinstance(entry, dict):
            continue
        try:
            score = _skillroute_num(entry.get("score"),
                                    "score")
        except (ValueError, TypeError):
            continue
        if score < SKILLROUTE_MIN_SCORE:
            continue
        caps = {str(c) for c in
                entry.get("capabilities") or []}
        if caps & set(required):
            eligible.append((str(entry.get("name") or ""),
                             caps))
    covered_all = set()
    for _, caps in eligible:
        covered_all |= caps
    uncovered = [r for r in required if r not in covered_all]
    if uncovered or not required:
        return [], uncovered
    eligible.sort()
    for size in range(1, len(eligible) + 1):
        for combo in itertools.combinations(eligible, size):
            covered = set()
            for _, caps in combo:
                covered |= caps
            if set(required) <= covered:
                return [name for name, _ in combo], []
    return [], required


def skillroute_install_paths(plan, tools):
    """بيان تثبيت معاد حسابه: مسار SKILL.md واحد
    لكل مهارة مخططة لكل أداة معلنة، مرتّبًا."""
    paths = []
    for tool in tools or []:
        template = SKILLROUTE_TOOLS.get(str(tool))
        if template is None:
            continue
        for name in plan or []:
            paths.append(template.format(name=name))
    return sorted(paths)


def _skillroute_catalog_rows(catalog):
    rows, catalog_p, scores_p, names = [], [], [], []
    for entry in catalog:
        if not isinstance(entry, dict):
            catalog_p.append("bad-entry")
            continue
        name = str(entry.get("name") or "")
        names.append(name)
        if not _SLUG.match(name):
            catalog_p.append("bad-slug:" + name)
        if not str(entry.get("category") or "").strip():
            catalog_p.append("no-category:" + name)
        if not str(entry.get("description") or "").strip():
            catalog_p.append("no-description:" + name)
        if not [t for t in entry.get("triggers") or []
                if str(t).strip()]:
            catalog_p.append("no-triggers:" + name)
        if not [c for c in entry.get("capabilities") or []
                if str(c).strip()]:
            catalog_p.append("no-capabilities:" + name)
        tools = [str(t) for t in entry.get("tools") or []]
        if not tools or any(t not in SKILLROUTE_TOOLS
                            for t in tools):
            catalog_p.append("bad-tools:" + name)
        if str(entry.get("licence") or "") \
                not in SKILLROUTE_LICENCES:
            catalog_p.append("bad-licence:" + name)
        if str(entry.get("path") or "") != \
                "skills/%s/SKILL.md" % name:
            catalog_p.append("bad-path:" + name)
        if [str(f) for f in entry.get("files") or []] \
                != ["SKILL.md"]:
            catalog_p.append("not-standalone:" + name)
        try:
            score = _skillroute_num(entry.get("score"),
                                    "score")
        except (ValueError, TypeError):
            score = -1.0
            scores_p.append("score-undeclared:" + name)
        if not 0 <= score <= 100:
            scores_p.append("score-out-of-range:" + name)
        rows.append({
            "name": name,
            "category": str(entry.get("category") or ""),
            "capabilities": [str(c) for c in
                             entry.get("capabilities")
                             or []],
            "tools": tools, "score": score,
            "eligible": score >= SKILLROUTE_MIN_SCORE})
    if len(names) != len(set(names)):
        catalog_p.append("duplicate-names")
    return rows, names, catalog_p, scores_p


def skillroute_compile(title, catalog, index=None,
                       search=None, task=None, install=None,
                       width=540, height=960):
    """تجميع قرار توجيه واحد: صلاحية الكتالوج واتساق
    الفهرس والدرجات وترتيب البحث والخطة الدنيا
    ومسارات التثبيت. يعيد التجميع المبصوم الذي
    تعيد البوابة اشتقاقه حرفيًا."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(catalog, list) or not catalog:
        raise ValueError("catalog must be a non-empty list")
    if len(catalog) > SKILLROUTE_MAX_ITEMS:
        raise ValueError("too many catalog entries")
    width = int(_skillroute_num(width, "width"))
    height = int(_skillroute_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")

    rows, names, catalog_p, scores_p = \
        _skillroute_catalog_rows(catalog)

    index_p = []
    declared_index = [str(x) for x in index or []]
    if declared_index != sorted(set(names)):
        index_p.append("index-mismatch")
    if len(declared_index) != len(set(declared_index)):
        index_p.append("index-duplicates")

    srch = search if isinstance(search, dict) else {}
    expected_results = skillroute_search(
        catalog, srch.get("query"), srch.get("limit", 5))
    search_p = []
    if not str(srch.get("query") or "").strip():
        search_p.append("search-no-query")
    if [str(x) for x in srch.get("results") or []] \
            != expected_results:
        search_p.append("search-results-mismatch")

    tsk = task if isinstance(task, dict) else {}
    required = [str(r) for r in tsk.get("required") or []]
    expected_plan, uncovered = skillroute_minimal_plan(
        catalog, required)
    plan_p = []
    if not required:
        plan_p.append("task-no-required-capabilities")
    if uncovered:
        plan_p.append("uncovered:" + ",".join(uncovered))
    declared_plan = [str(x) for x in tsk.get("plan") or []]
    if declared_plan != expected_plan:
        plan_p.append("plan-not-minimal-cover")
    by_name = {r["name"]: r for r in rows}
    for name in declared_plan:
        row = by_name.get(name)
        if row is None:
            plan_p.append("plan-unknown-skill:" + name)
        elif not row["eligible"]:
            scores_p.append("routed-below-threshold:" + name)

    inst = install if isinstance(install, dict) else {}
    install_tools = [str(t) for t in inst.get("tools") or []]
    expected_paths = skillroute_install_paths(
        expected_plan, install_tools)
    install_p = []
    if not install_tools or any(
            t not in SKILLROUTE_TOOLS for t in install_tools):
        install_p.append("install-bad-tools")
    if sorted(str(p) for p in inst.get("paths") or []) \
            != expected_paths:
        install_p.append("install-paths-mismatch")

    problems = {
        "catalog": sorted(set(catalog_p)),
        "index": sorted(set(index_p)),
        "scores": sorted(set(scores_p)),
        "search": sorted(set(search_p)),
        "plan": sorted(set(plan_p)),
        "install": sorted(set(install_p))}
    stats = {"skills": len(rows),
             "eligible": sum(1 for r in rows
                             if r["eligible"]),
             "query": str(srch.get("query") or ""),
             "results": expected_results,
             "required": sorted(set(required)),
             "plan": expected_plan,
             "install_paths": expected_paths,
             "problems": problems,
             "route_ready": not any(problems.values())}
    body = {"kind": "skillroute-compile",
            "title": str(title), "width": width,
            "height": height, "catalog": rows,
            "index": declared_index, "search": srch,
            "task": tsk, "install": inst, "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        skillroute_png_bytes(title, catalog, index, search,
                             task, install, width, height,
                             _compiled=body)).hexdigest()
    body["sha256"] = _skillroute_hash(body)
    return body


def skillroute_png_bytes(title, catalog, index=None,
                         search=None, task=None, install=None,
                         width=540, height=960,
                         _compiled=None):
    """تصيير لوحة التوجيه: الكتالوج بدرجاته ونتائج
    البحث والخطة الدنيا ومسارات التثبيت. بكسلات
    حقيقية محليًا."""
    from PIL import Image, ImageDraw
    body = _compiled or skillroute_compile(
        title, catalog, index, search, task, install,
        width, height)
    img = Image.new("RGB", (720, 900), (16, 16, 20))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "skillroute %s" % body["title"],
              fill=(255, 255, 255))
    st = body["stats"]
    for i, row in enumerate(body["catalog"][:12]):
        y = 48 + i * 44
        planned = row["name"] in st["plan"]
        fill = (64, 140, 110) if planned else (
            (70, 70, 90) if row["eligible"]
            else (120, 60, 60))
        draw.rectangle([20, y, 470, y + 36], fill=fill,
                       outline=(240, 240, 240))
        draw.text((28, y + 4),
                   "%s%s" % (row["name"],
                             "  <- plan" if planned else ""),
                   fill=(255, 255, 255))
        draw.text((28, y + 20),
                   "%s | score %g | %s"
                   % (row["category"], row["score"],
                      ",".join(row["capabilities"])),
                   fill=(220, 240, 220))
    draw.text((20, 640), "query %s" % st["query"],
              fill=(255, 220, 120))
    draw.text((20, 670),
              "results %s" % ">".join(st["results"]),
              fill=(160, 255, 200))
    draw.text((20, 700),
              "required %s" % ",".join(st["required"]),
              fill=(200, 220, 255))
    draw.text((20, 730),
              "plan %s" % ">".join(st["plan"]),
              fill=(255, 255, 255))
    draw.text((20, 760),
              "installs %d route_ready %s"
              % (len(st["install_paths"]),
                 st["route_ready"]),
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _skillroute_args(d):
    return (d.get("title"), d.get("catalog"), d.get("index"),
            d.get("search"), d.get("task"), d.get("install"),
            d.get("width", 540), d.get("height", 960))


def skillroute_svg_text(title, catalog, index=None,
                        search=None, task=None, install=None,
                        **kw):
    proof = skillroute_compile(title, catalog, index, search,
                               task, install, **kw)
    bars = []
    for i, row in enumerate(proof["catalog"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="%s"/><text x="20" y="%d" '
            'font-size="13">%s score %g</text>'
            % (30 + i * 30, int(row["score"] * 3),
               "#408c6e" if row["name"]
               in proof["stats"]["plan"] else "#46465a",
               44 + i * 30, row["name"], row["score"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">plan %s route %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars),
               ">".join(proof["stats"]["plan"]),
               proof["stats"]["route_ready"]))


def skillroute_manifest_text(title, catalog, index=None,
                             search=None, task=None,
                             install=None, **kw):
    proof = skillroute_compile(title, catalog, index, search,
                               task, install, **kw)
    st = proof["stats"]
    lines = ["skillroute %s" % title,
             "skills %d eligible %d query %s results %s"
             % (st["skills"], st["eligible"], st["query"],
                ">".join(st["results"]))]
    for row in proof["catalog"]:
        lines.append("skill %s %s score %g eligible %s"
                     % (row["name"], row["category"],
                        row["score"], row["eligible"]))
    lines.append("required %s plan %s"
                 % (",".join(st["required"]),
                    ">".join(st["plan"])))
    for path in st["install_paths"]:
        lines.append("install %s" % path)
    lines.append("route %s render %s sha256 %s"
                 % (st["route_ready"],
                    proof["render_sha256"],
                    proof["sha256"]))
    return "\n".join(lines) + "\n"


def skillroute_export_json_text(title, catalog, index=None,
                                search=None, task=None,
                                install=None, **kw):
    return json.dumps(skillroute_compile(
        title, catalog, index, search, task, install, **kw),
        indent=2, sort_keys=True) + "\n"


def skillroute_export_csv_text(title, catalog, index=None,
                               search=None, task=None,
                               install=None, **kw):
    proof = skillroute_compile(title, catalog, index, search,
                               task, install, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["skill", "category", "score",
                     "eligible", "planned"])
    for row in proof["catalog"]:
        writer.writerow([row["name"], row["category"],
                         row["score"], row["eligible"],
                         row["name"]
                         in proof["stats"]["plan"]])
    return buf.getvalue()


def _skillroute_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("skillroute-invalid-input", "error",
            "skillroute bundle must be a dict",
            "declare a skillroute bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("skillroute-board-undeclared", "error",
            "skillroute name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("skillroute-licence", "error",
            "licence %r is not contract-only "
            "(TerminalSkills/skills, Apache-2.0; standalone "
            "SKILL.md catalog with index and scores, "
            "cross-tool install by name, search/get/plan "
            "routing; house pattern contract-only, host "
            "agents outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = skillroute_compile(*_skillroute_args(d))
    except (ValueError, TypeError) as exc:
        add("skillroute-invalid-input", "error", str(exc),
            "declare a catalog the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"skills": st["skills"],
                 "eligible": st["eligible"],
                 "results": st["results"],
                 "required": st["required"],
                 "plan": st["plan"],
                 "install_paths": st["install_paths"],
                 "route_ready": st["route_ready"]}
        labels = {
            "catalog": ("skillroute-catalog",
                        "standalone slug skills with "
                        "triggers, capabilities, tools, "
                        "permissive licence, canonical path"),
            "index": ("skillroute-index",
                      "index lists exactly the catalog, "
                      "sorted, no ghosts"),
            "scores": ("skillroute-scores",
                       "0-100 scores; never route below "
                       "the threshold"),
            "search": ("skillroute-search",
                       "declared results equal the "
                       "recomputed ranking"),
            "plan": ("skillroute-plan",
                     "plan is the exact minimal cover of "
                     "the required capabilities"),
            "install": ("skillroute-install",
                        "install exactly the planned skills "
                        "at the recomputed per-tool paths")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        install = d.get("install") \
            if isinstance(d.get("install"), dict) else {}
        tools = [str(t) for t in install.get("tools") or []]
        if len(tools) == 1 and tools[0] in SKILLROUTE_TOOLS:
            add("skillroute-single-tool", "warning",
                "install targets a single tool (%s); "
                "cross-tool portability is untested"
                % tools[0],
                "install into a second tool or accept "
                "the single-tool risk", "install")
        if complete:
            if rendered != proof:
                add("skillroute-rendered-mismatch", "error",
                    "rendered skillroute compile differs "
                    "from skillroute_compile output",
                    "ship skillroute_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SKILLROUTE_STATUSES:
        add("skillroute-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("skillroute-output-failed", "error",
            "skillroute marked failed",
            "recompile the routing; do not ship")
    return findings, complete, verified, facts


def _skillroute_evaluate(d):
    raw, complete, verified, facts = \
        _skillroute_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "skillroute-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "skillroute-accept-unknown-code",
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


def _skillroute_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("skillroute bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "catalog", "index",
            "search", "task", "install")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def skillroute_plan(d):
    """تخطّط بوابة skillroute: board/licence/title/
    catalog/index/search/task/install + width/height/
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("skillroute", _skillroute_normalise,
                      _skillroute_evaluate, d)


skillroute_check = _gate_check_fn(
    "skillroute", "a", _skillroute_evaluate,
    "skillroute_coverage",
    doc="تتحقق من قاموس :func:`skillroute_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


skillroute_report = _gate_report_fn(
    "skillroute", skillroute_check,
    doc="نتيجة البوابة + عدّات لكل كود لتوجيه واحد.")


def skillroute_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة skillroute
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = skillroute_check(plan)
    lines = ["skillroute: %d error(s), %d warning(s), "
             "skillroute_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["skillroute_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def skillroute_coverage():
    """ضمانات skillroute التسع، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (كتالوج مهارات مستقلة بمسار قانوني وملف واحد،
    فهرس يطابق الكتالوج مرتّبًا بلا أشباح، درجات
    0-100 ولا توجيه تحت العتبة، ترتيب بحث معاد
    حسابه، خطة أصغر تغطية دقيقة للقدرات المطلوبة،
    مسارات تثبيت معادة لكل أداة للمخطط فقط)؛ وكلاء
    المضيف وموجّهه المستضاف ونماذجه (Apache-2.0
    كما دوّنها القلم، عقد فقط) يبقون خارجًا."""
    return _gate_coverage(SKILLROUTE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SKILLROUTE_GUARANTEES])


def _handler(payload):
    """حكم film.skillroute على حزمة معلنة.

    بحمولة فيها title وcatalog بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("skillroute needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("catalog") is None:
            raise ValueError(
                "skillroute needs rendered, or "
                "title+catalog")
        bundle["rendered"] = skillroute_compile(
            bundle["title"], bundle["catalog"],
            bundle.get("index"), bundle.get("search"),
            bundle.get("task"), bundle.get("install"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = skillroute_report(skillroute_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد كتالوج مهارات وكيل مستقلة محليًا: كل إدخال مهارة مستقلة باسم slug وفئة ووصف ومشغّلات وقدرات وأدوات مدعومة ورخصة متساهلة ومسار skills/<name>/SKILL.md وملف واحد، والفهرس يدرج أسماء الكتالوج بالضبط مرتّبة بلا تكرار ولا أشباح، وكل مهارة بدرجة جودة 0-100 ولا يُوجَّه أبدًا لمهارة تحت العتبة، وترتيب البحث معاد حسابه من الاستعلام (مشغّل ثم اسم/قدرة ثم وصف والتعادل بالاسم) والنتائج المعلنة تطابق إعادة الحساب، وخطة المهمة أصغر مجموعة دقيقة من المهارات المؤهلة تغطي كل قدرة مطلوبة معادة الحساب لا معلنة، ومسارات التثبيت معادة لكل أداة للمهارات المخططة بالضبط ولا شيء زائد يُثبَّت، ولوحة التوجيه مصيّرة محليًا فعلًا مبصومة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (skillroute TerminalSkills standalone SKILL.md catalog index scores search plan-task minimal cover install routing ship auditable)',
        'board{name}, licence, title, catalog, index?, search?, task?, install?, width?, height?, rendered? | title+catalog, accepted?'),
}
