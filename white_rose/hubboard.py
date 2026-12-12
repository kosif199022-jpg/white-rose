"""
بوابة استوديو سبورة سوداء محور وأطراف
(film.hubboard).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``hubboard`` في القلم الحي (run228، هبط
أثناء دفعة النقل): أفكار عقد تنسيق مدروسة
2026-12-12 من Agions/kineo (MIT كما دوّنها
القلم، عقد فقط؛ استوديو سطح مكتب محلي متعدد
الوكلاء يحوّل نصوصًا وروايات وموجهات إلى فيديو
دراما مصورة: مخرج رئيسي ينسّق وكلاء متخصصين
عبر سبورة مشروع سوداء واحدة عبر الاستيعاب
وتصميم الشخصيات ولوحة القصة والصوت والتصيير،
وبيانات المشروع محلية، والاعتمادات في سلسلة
مفاتيح النظام). لا كود ولا نص ولا بيانات
منسوخة؛ كل مزوّد هنا محلي أو mock فقط. البوابة
تعيد حساب كل ادعاء من الحزمة المعلنة محليًا
وتصيّر لوحة السبورة محليًا: الأطراف لا تتحدث
مباشرة أبدًا، وكل طرف يكتب فضاء اسمه فقط،
والأسرار لا تهبط على السبورة أبدًا، ولقطة
تستأنف دون إعادة تشغيل منجز. المضيف ووكلاؤه
واعتماداته تبقى خارجًا، ولا يُدّعى أن المضيف
شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.comicdrama`` عقد إنتاج الدراما
القصيرة وتسليمات أدواره؛ hubboard تحكم تنسيق
المحور والأطراف نفسه — سبورة واحدة وفضاءات
أسماء واستئناف من لقطة.

- :func:`hubboard_board_chain` سلسلة سبورة معادة.
- :func:`hubboard_snapshot` لقطة استئناف معادة.
- :func:`hubboard_resume_point` نقطة استئناف معادة.
- :func:`hubboard_secret_scan` مسح أسرار السبورة.
- :func:`hubboard_compile` تجميع العقد وحكمه.
- :func:`hubboard_png_bytes` لوحة السبورة.
- :func:`hubboard_svg_text` ملخص SVG.
- :func:`hubboard_manifest_text` بيان العقد.
- :func:`hubboard_export_json_text` تصدير JSON.
- :func:`hubboard_export_csv_text` تصدير CSV.
- :func:`hubboard_demo_bundle` حزمة العرض الواقعية.
البوابة ``hubboard_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title,
source_kind, hub, spokes, entries, messages,
completed, project_dir, credentials, providers,
rerun, board_chain, snapshot, resume,
compile_hash, rendered, status, accepted} بتسع
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: حزمة بلا مراحل منجزة تجعل مسار
الاستئناف غير مُختبَر فتحذّر (القلم لا تحذير
عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف Agions/kineo (MIT كما دوّنها
القلم، عقد فقط) ووكلاؤه وسلسلة مفاتيحه
واعتماداته تبقى خارجًا؛ البوابة تحسب وتصيّر
وتحكم هنا محليًا.
"""
import csv
import hashlib
import io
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

CAPABILITY = "film.hubboard"

HUBBOARD_GUARANTEES = (
    ("hub", "one master director dispatches every stage in "
     "declared order; no second hub"),
    ("board", "blackboard entries are sequence-numbered, "
     "versioned per namespace and hash-chained, recomputed"),
    ("namespace", "a spoke writes only its own stage namespace; "
     "the hub writes only dispatch/approve entries"),
    ("spoke", "no spoke-to-spoke messages: every message goes "
     "through the blackboard via the hub"),
    ("reads", "a spoke reads only namespaces of earlier stages "
     "(no reading the future)"),
    ("secret", "credentials are keyring references only; a "
     "secret-looking value anywhere on the board blocks"),
    ("local", "project data stays in a relative local path and "
     "every provider is local or mock"),
    ("resume", "snapshot hash recomputes and the resume point "
     "is the first incomplete stage; finished stages never "
     "re-run"),
    ("ship", "compile shipped verbatim and hashed"))
HUBBOARD_STATUSES = ("completed", "failed")
HUBBOARD_STAGES = ("ingestion", "character", "storyboard",
                   "audio", "render")
HUBBOARD_HUB = "master-director"
HUBBOARD_LOCAL_PROVIDERS = ("local", "mock", "living-pen",
                            "ffmpeg", "none")
_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9]{8,}|api[_-]?key\s*[:=]\s*\S+|"
    r"bearer\s+[A-Za-z0-9._-]{8,}|password\s*[:=]\s*\S+)",
    re.IGNORECASE)

_hubboard_num = _gate_num_finite_named
_hubboard_hash = _gate_hash


def hubboard_board_chain(entries):
    """Recompute seq/version/hash chain over board entries."""
    rows, prev, versions = [], "0" * 64, {}
    for i, entry in enumerate(entries, 1):
        namespace = entry.get("namespace")
        versions[namespace] = versions.get(namespace, 0) + 1
        payload = {"seq": i, "author": entry.get("author"),
                   "namespace": namespace,
                   "kind": entry.get("kind", "result"),
                   "summary": entry.get("summary", ""),
                   "version": versions[namespace],
                   "prev": prev}
        digest = _hubboard_hash(payload)
        rows.append(dict(payload, hash=digest))
        prev = digest
    return rows


def hubboard_snapshot(entries, completed):
    chain = hubboard_board_chain(entries)
    return {"entries": len(chain),
            "head": chain[-1]["hash"] if chain else "0" * 64,
            "completed": list(completed),
            "hash": _hubboard_hash(
                {"head": chain[-1]["hash"]
                 if chain else "0" * 64,
                 "completed": list(completed)})}


def hubboard_resume_point(completed):
    """First stage not completed, in declared order (or None)."""
    done = set(completed or [])
    _hubboard_num(len(done), "completed")
    for stage in HUBBOARD_STAGES:
        if stage not in done:
            return stage
    return None


def hubboard_secret_scan(bundle):
    """Find secret-looking values anywhere in the bundle."""
    hits = []

    def walk(value, path):
        if isinstance(value, dict):
            for key, item in value.items():
                walk(item, "%s.%s" % (path, key))
        elif isinstance(value, (list, tuple)):
            for i, item in enumerate(value):
                walk(item, "%s[%d]" % (path, i))
        elif isinstance(value, str) and _SECRET_RE.search(value):
            hits.append(path)

    walk(bundle, "bundle")
    return hits


def hubboard_compile(title, source_kind, spokes, entries,
                     messages=(), completed=(),
                     project_dir="project", credentials=(),
                     providers=None):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if source_kind not in ("script", "novel", "prompt"):
        raise ValueError("source_kind must be script/novel/prompt")
    providers = providers or {stage: "local"
                              for stage in HUBBOARD_STAGES}
    body = {
        "title": title, "source_kind": source_kind,
        "hub": HUBBOARD_HUB, "spokes": dict(spokes),
        "project_dir": project_dir,
        "credentials": list(credentials),
        "providers": dict(providers),
        "completed": list(completed),
        "resume": hubboard_resume_point(completed),
        "board": hubboard_board_chain(entries),
        "snapshot": hubboard_snapshot(entries, completed),
        "messages": len(messages)}
    body["compile_hash"] = _hubboard_hash(body)
    return body


def _hubboard_compile_bundle(b):
    return hubboard_compile(
        b.get("title"), b.get("source_kind"),
        b.get("spokes") or {}, b.get("entries") or [],
        b.get("messages") or [], b.get("completed") or [],
        b.get("project_dir", "project"),
        b.get("credentials") or [], b.get("providers"))


def hubboard_svg_text(bundle):
    entries = bundle.get("entries") or []
    rows = []
    for i, entry in enumerate(entries):
        y = 60 + i * 44
        colour = "#7a5c2e" if entry.get("author") == \
            HUBBOARD_HUB else "#2e5c7a"
        rows.append(
            '<rect x="20" y="%d" width="680" height="34" '
            'fill="%s"/><text x="30" y="%d" fill="#fff" '
            'font-size="14">%d %s %s %s</text>'
            % (y, colour, y + 22, i + 1, entry.get("author"),
               entry.get("namespace"),
               entry.get("kind", "result")))
    height = 90 + max(1, len(entries)) * 44
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="720" height="%d"><rect width="720" '
            'height="%d" fill="#101a14"/><text x="20" y="34" '
            'fill="#fff" font-size="19">hubboard %s</text>%s'
            '</svg>\n' % (height, height, bundle.get("title"),
                          "".join(rows)))


def hubboard_png_bytes(bundle):
    from PIL import Image, ImageDraw
    entries = bundle.get("entries") or []
    height = 120 + max(1, len(entries)) * 46
    img = Image.new("RGB", (720, height), (16, 26, 20))
    draw = ImageDraw.Draw(img)
    draw.text((20, 16), "hubboard %s" % bundle.get("title"),
              fill=(255, 255, 255))
    draw.text((20, 38), "source %s resume %s completed %s"
              % (bundle.get("source_kind"), bundle.get("resume"),
                 ",".join(bundle.get("completed") or [])),
              fill=(255, 220, 120))
    for i, entry in enumerate(entries):
        y = 70 + i * 46
        fill = (122, 92, 46) if entry.get("author") == \
            HUBBOARD_HUB else (46, 92, 122)
        draw.rectangle([20, y, 700, y + 36], fill=fill,
                       outline=(240, 240, 240))
        draw.text((30, y + 11), "%d %s -> %s (%s)"
                  % (i + 1, entry.get("author"),
                     entry.get("namespace"),
                     entry.get("kind", "result")),
                  fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def hubboard_manifest_text(bundle):
    compiled = _hubboard_compile_bundle(bundle)
    lines = ["hubboard %s" % compiled["title"],
             "source %s hub %s project %s"
             % (compiled["source_kind"], compiled["hub"],
                compiled["project_dir"]),
             "completed %s resume %s"
             % (",".join(compiled["completed"]) or "-",
                compiled["resume"]),
             "snapshot %s" % compiled["snapshot"]["hash"],
             "compile %s" % compiled["compile_hash"]]
    lines += ["board %d %s/%s v%d %s"
              % (row["seq"], row["author"], row["namespace"],
                 row["version"], row["hash"])
              for row in compiled["board"]]
    return "\n".join(lines) + "\n"


def hubboard_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def hubboard_export_csv_text(entries):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["seq", "author", "namespace", "kind",
                     "reads", "summary"])
    for i, entry in enumerate(entries, 1):
        writer.writerow([i, entry.get("author"),
                         entry.get("namespace"),
                         entry.get("kind", "result"),
                         "|".join(entry.get("reads") or []),
                         entry.get("summary", "")])
    return buf.getvalue()


def _hubboard_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("hubboard-invalid-input", "error",
            "hubboard bundle must be a dict",
            "declare a hubboard bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("hubboard-board-undeclared", "error",
            "hubboard name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("hubboard-licence", "error",
            "licence %r is not contract-only "
            "(Agions/kineo, MIT as Pen documented "
            "2026-12-12; master-director hub, shared "
            "blackboard, local project data, keyring "
            "credentials; house pattern contract-only, "
            "host agents/keyring outside, no code or "
            "text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    if d.get("hub") != HUBBOARD_HUB:
        add("hubboard-hub", "error",
            "hub must be the single master director",
            "declare one master-director hub", "hub")
    spokes = d.get("spokes") or {}
    if sorted(spokes) != sorted(HUBBOARD_STAGES):
        add("hubboard-hub", "error",
            "spokes must cover exactly the five stages: %s"
            % sorted(spokes),
            "cover the five stages exactly", "hub")
    if len(set(spokes.values())) != len(spokes):
        add("hubboard-hub", "error",
            "one agent holds two spokes",
            "one agent per spoke", "hub")
    entries = d.get("entries") or []
    chain = hubboard_board_chain(entries)
    if d.get("board_chain") is not None \
            and d["board_chain"] != chain:
        add("hubboard-board", "error",
            "blackboard chain does not recompute",
            "ship the recomputed chain", "board")
    stage_index = {s: i for i, s in enumerate(HUBBOARD_STAGES)}
    dispatched, approved = [], []
    for entry in entries:
        author, namespace = entry.get("author"), \
            entry.get("namespace")
        kind = entry.get("kind", "result")
        if author == HUBBOARD_HUB:
            if kind not in ("dispatch", "approve"):
                add("hubboard-namespace", "error",
                    "hub wrote a %s entry" % kind,
                    "hub writes dispatch/approve only",
                    "namespace")
            elif kind == "dispatch":
                dispatched.append(namespace)
            else:
                approved.append(namespace)
        elif spokes.get(namespace) != author:
            add("hubboard-namespace", "error",
                "%s wrote namespace %s it does not own"
                % (author, namespace),
                "write only your own namespace", "namespace")
        for read in entry.get("reads") or []:
            if read not in stage_index or namespace not in \
                    stage_index or \
                    stage_index[read] >= stage_index[namespace]:
                add("hubboard-reads", "error",
                    "%s read %s (not an earlier stage)"
                    % (namespace, read),
                    "read earlier stages only", "reads")
    if dispatched != list(HUBBOARD_STAGES):
        add("hubboard-hub", "error",
            "dispatch order/coverage wrong: %s" % dispatched,
            "dispatch every stage in declared order", "hub")
    completed = list(d.get("completed") or [])
    if completed != list(HUBBOARD_STAGES[:len(completed)]):
        add("hubboard-resume", "error",
            "completed stages are not an ordered "
            "prefix: %s" % completed,
            "complete stages as an ordered prefix", "resume")
    if sorted(approved) != sorted(completed):
        add("hubboard-resume", "error",
            "approved %s != completed %s"
            % (approved, completed),
            "approve exactly the completed stages", "resume")
    if not completed:
        add("hubboard-no-completed", "warning",
            "bundle completes no stage; the resume "
            "path is untested",
            "complete a stage or accept the "
            "fresh-start bundle", "resume")
    for message in d.get("messages") or []:
        if message.get("via") != "blackboard" or \
                message.get("to") not in (HUBBOARD_HUB,
                                          "blackboard"):
            add("hubboard-spoke", "error",
                "direct spoke message %s -> %s"
                % (message.get("from"), message.get("to")),
                "route every message via the blackboard",
                "spoke")
    for ref in d.get("credentials") or []:
        if not str(ref).startswith("keyring:"):
            add("hubboard-secret", "error",
                "credential %r is not a keyring "
                "reference" % ref,
                "reference credentials via keyring:",
                "secret")
    hits = hubboard_secret_scan(
        {k: v for k, v in d.items()
         if k not in ("board", "licence", "rendered",
                      "status", "accepted")})
    if hits:
        add("hubboard-secret", "error",
            "secret-looking values at %s" % hits,
            "keep secrets off the board", "secret")
    project_dir = str(d.get("project_dir") or "")
    if not project_dir or project_dir.startswith(("/", "~")) \
            or ".." in project_dir.split("/"):
        add("hubboard-local", "error",
            "project_dir %r is not a relative local "
            "path" % project_dir,
            "keep project data in a relative local path",
            "local")
    for stage, provider in (d.get("providers") or {}).items():
        if provider not in HUBBOARD_LOCAL_PROVIDERS:
            add("hubboard-local", "error",
                "stage %s provider %r is not local"
                % (stage, provider),
                "use a local or mock provider", "local")
    snapshot = hubboard_snapshot(entries, completed)
    if d.get("snapshot") is not None \
            and d["snapshot"] != snapshot:
        add("hubboard-resume", "error",
            "snapshot does not recompute",
            "ship the recomputed snapshot", "resume")
    if d.get("resume") != hubboard_resume_point(completed):
        add("hubboard-resume", "error",
            "resume point %r != first incomplete "
            "stage %r" % (d.get("resume"),
                          hubboard_resume_point(completed)),
            "resume at the first incomplete stage", "resume")
    rerun = set(d.get("rerun") or []) & set(completed)
    if rerun:
        add("hubboard-resume", "error",
            "finished stages scheduled to re-run: %s"
            % sorted(rerun),
            "never re-run finished stages", "resume")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _hubboard_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("hubboard-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"entries": len(entries),
                 "completed": len(completed),
                 "resume": compiled["resume"],
                 "compile_hash": compiled["compile_hash"],
                 "hubboard_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("hubboard-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["hubboard_ready"] = False
        if complete:
            if rendered != compiled:
                add("hubboard-rendered-mismatch", "error",
                    "rendered hubboard compile differs "
                    "from hubboard_compile output",
                    "ship hubboard_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in HUBBOARD_STATUSES:
        add("hubboard-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("hubboard-output-failed", "error",
            "hubboard marked failed",
            "re-run the board; do not ship", "ship")
    return findings, complete, verified, facts


def _hubboard_evaluate(d):
    raw, complete, verified, facts = \
        _hubboard_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "hubboard-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "hubboard-accept-unknown-code",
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


def _hubboard_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("hubboard bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "source_kind",
            "hub", "spokes", "entries", "messages",
            "completed", "project_dir", "credentials",
            "providers", "rerun", "board_chain",
            "snapshot", "resume", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def hubboard_plan(d):
    """تخطّط بوابة hubboard: board/licence/title/
    source_kind/spokes/entries + rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا."""
    return _gate_plan("hubboard", _hubboard_normalise,
                      _hubboard_evaluate, d)


hubboard_check = _gate_check_fn(
    "hubboard", "a", _hubboard_evaluate,
    "hubboard_coverage",
    doc="تتحقق من قاموس :func:`hubboard_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


hubboard_report = _gate_report_fn(
    "hubboard", hubboard_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def hubboard_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    hubboard الخاصة (الكود ثم الشدة بين قوسين)."""
    result = hubboard_check(plan)
    lines = ["hubboard: %d error(s), %d warning(s), "
             "hubboard_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["hubboard_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def hubboard_coverage():
    """ضمانات hubboard التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (محور مخرج رئيسي واحد يوزع كل مرحلة
    بالترتيب المعلن، مداخل سبورة مرقمة تسلسليًا
    ومصدّرة لكل فضاء اسم ومبصومة بسابقها، طرف
    يكتب فضاء مرحلته فقط والمحور يكتب توزيعًا
    واعتمادًا فقط، لا رسائل طرف لطرف، طرف يقرأ
    فضاءات مراحل أبكر فقط، اعتمادات مراجع سلسلة
    مفاتيح فقط وقيمة شبيهة بسر تحظر، بيانات
    مشروع في مسار محلي نسبي وكل مزوّد محلي أو
    mock، بصمة لقطة معادة ونقطة استئناف أول
    مرحلة غير منجزة والمنجز لا يعاد أبدًا)؛
    وكلاء المضيف وسلسلة مفاتيحه واعتماداته
    (Agions/kineo، MIT كما دوّنها القلم، عقد
    فقط) تبقى خارجًا."""
    return _gate_coverage(HUBBOARD_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in HUBBOARD_GUARANTEES])


def _handler(payload):
    """حكم film.hubboard على حزمة معلنة.

    بحمولة فيها title وspokes بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode:
    "declared")؛ حزمة داخل مفتاح bundle تُفك
    أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("hubboard needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("spokes") is None:
            raise ValueError(
                "hubboard needs rendered, or "
                "title+spokes")
        bundle["rendered"] = _hubboard_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = hubboard_report(hubboard_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة استوديو سبورة سوداء محور وأطراف: محور مخرج رئيسي واحد يوزع كل مرحلة استيعاب وشخصية ولوحة قصة وصوت وتصيير بالترتيب المعلن ولا محور ثانٍ، ومداخل سبورة مرقمة تسلسليًا ومصدّرة لكل فضاء اسم ومبصومة بسابقها معاد حسابها، وطرف يكتب فضاء مرحلته فقط والمحور يكتب مداخل توزيع واعتماد فقط، ولا رسائل طرف لطرف كل رسالة عبر السبورة السوداء بواسطة المحور، وطرف يقرأ فضاءات مراحل أبكر فقط لا قراءة مستقبل، واعتمادات مراجع سلسلة مفاتيح فقط وقيمة شبيهة بسر في أي مكان على السبورة تحظر، وبيانات مشروع تبقى في مسار محلي نسبي وكل مزوّد محلي أو mock، وبصمة لقطة معاد حسابها ونقطة استئناف أول مرحلة غير منجزة والمراحل المنتهية لا تعاد أبدًا، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (hubboard hub blackboard namespace spoke reads secret keyring local resume ship)',
        'board{name}, licence, title, source_kind, spokes, entries, rendered? | title+spokes, accepted?'),
}


def hubboard_demo_bundle():
    spokes = {stage: "agent-%s" % stage
              for stage in HUBBOARD_STAGES}
    entries, messages = [], []
    summaries = {
        "ingestion": "novel split into 12 scenes",
        "character": "two locked character sheets",
        "storyboard": "24 shots boarded",
        "audio": "local narration timed per shot",
        "render": "1080x1920 local render queued"}
    for i, stage in enumerate(HUBBOARD_STAGES):
        entries.append({"author": HUBBOARD_HUB,
                        "namespace": stage, "kind": "dispatch",
                        "summary": "dispatch %s" % stage})
        entries.append({
            "author": spokes[stage], "namespace": stage,
            "kind": "result", "summary": summaries[stage],
            "reads": list(HUBBOARD_STAGES[:i])})
        messages.append({"from": spokes[stage],
                         "to": "blackboard",
                         "via": "blackboard"})
    completed = list(HUBBOARD_STAGES[:3])
    for stage in completed:
        entries.append({"author": HUBBOARD_HUB,
                        "namespace": stage, "kind": "approve",
                        "summary": "approved %s" % stage})
    bundle = {"board": {"name": "hubboard-lantern-demo"},
              "licence": "contract-only",
              "title": "hubboard-lantern-demo",
              "source_kind": "novel", "hub": HUBBOARD_HUB,
              "spokes": spokes, "entries": entries,
              "messages": messages, "completed": completed,
              "project_dir": "projects/lantern",
              "credentials": ["keyring:living-pen-local"],
              "providers": {stage: "local"
                            for stage in HUBBOARD_STAGES},
              "rerun": []}
    compiled = hubboard_compile(
        bundle["title"], bundle["source_kind"], spokes, entries,
        messages, completed, bundle["project_dir"],
        bundle["credentials"], bundle["providers"])
    bundle["board_chain"] = compiled["board"]
    bundle["snapshot"] = compiled["snapshot"]
    bundle["resume"] = compiled["resume"]
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
