"""
بوابة عقد خط تسليم واحد من الموجز إلى الدمج
(film.shipflow).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``shipflow`` في القلم الحي: خط تسليم واحد
يستأنف ويُرسل ويُرقّى بأمان — ملف إعداد ملتزم واحد
تقرأه كل خطوة، وبادئة ``auto-`` عقد العمل الذاتي
غير التفاعلي (آمن على جدول) بينما غيرها يعيد
التحكم بتسليم مسجل، والتشغيل المتعثر يستأنف من
أول خطوة غير معلّمة بنقطة حفظ لكل خطوة، ومرسِل
واحد يشخّص ويصنّف ويسلسل المهارات الموجودة دون
إعادة تنفيذها أو فتح PR مكرر، والدمج محروس ببوابة
QA، والمثبّت/الترقية لا يمسّ مهارات لا يملكها
ويحفظ التعديلات المحلية؛ هنا تُحسب ربطات الإعداد
وعقد التسمية ونقطة الاستئناف وسلسلة الإرسال
والدمج المحروس ومجموعة التثبيت الآمنة محليًا
وتُصيَّر لوحة التسليم هنا. نموذج
open-mercato/skills مدروس منها (MIT، 287 نجمة،
موثّقة في مسح اكتشاف القلم run 216 كما دوّنها في
ملف البوابة نفسه؛ بحث shipflow/open-mercato في
ملفات *.md بالقلم لم يجد وثيقة اكتشاف منفصلة،
فالتوثيق منقول عن تدوين القلم في البوابة لا عن
تحقق مستقل هنا؛ مهارات وكيل لتسليم PR ذاتي —
خطة وتنفيذ ومراجعة وبوابة QA ودمج؛ عقد فقط،
الوكلاء المضيفون واستضافة git والنماذج خارجًا) —
لا كود ولا نص مضمّن، ولا يُدّعى أن المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث shipflow وopen-mercato في white_rose لم يجد
شيئًا): ``film.stagegate`` مراحل خط فيديو قصير
واحد وموافقاته؛ shipflow تحكم على سلامة
استئناف/إرسال/دمج/ترقية تشغيل تسليم واحد، لا
مسارات متوازية ولا مراحل فيديو.

- :func:`shipflow_expected_chain` سلسلة التصنيف.
- :func:`shipflow_resume_point` أول خطوة مفتوحة.
- :func:`shipflow_compile` تجميع تشغيل التسليم.
- :func:`shipflow_png_bytes` لوحة التسليم.
- :func:`shipflow_svg_text` ملخص SVG.
- :func:`shipflow_manifest_text` بيان التشغيل.
- :func:`shipflow_export_json_text` تصدير JSON.
- :func:`shipflow_export_csv_text` تصدير CSV.
البوابة ``shipflow_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, config,
steps, dispatch, merge, install, width, height,
rendered, status, accepted} بتسع ضمانات. الإعفاءات
بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعدا العدد والبصمة
مربوطان بالمشترك. تحذير واحد خاص بالوردة: كل
الخطوات ذاتية بلا تسليم بشري واحد يجعل التشغيل
بلا نقطة تحكم بشرية فيحذّر (القلم لا تحذير عنده؛
موثّق، ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف open-mercato/skills (MIT كما دوّنها
القلم، عقد فقط) ووكلاؤه واستضافة git ونماذجه
يبقون خارجًا؛ البوابة تحسب وتصيّر وتحكم هنا
محليًا.
"""

import copy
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

CAPABILITY = "film.shipflow"

SHIPFLOW_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("config", "one committed config (base branch, "
     "validation commands, labels) read by every step: "
     "every step binds to the same config hash"),
    ("autonomy", "the auto- prefix is the contract: auto- "
     "steps are autonomous and never prompt; other steps "
     "hand control back with a recorded handoff"),
    ("resume", "checked steps are a contiguous prefix, each "
     "with its own checkpoint; resume is the first "
     "unchecked step, recomputed not declared"),
    ("dispatch", "dispatcher diagnoses, classifies and "
     "chains exactly the skills that class needs; it "
     "implements nothing itself and opens no duplicate"),
    ("qagate", "merge only after QA pass, review approval "
     "and validation, in that time order, with the "
     "config labels on the delivery"),
    ("ownership", "install/upgrade/uninstall touch only "
     "owned items; foreign items are skipped unless "
     "forced, local edits survive upgrades unchanged"),
    ("rendered", "the delivery board is really rendered "
     "locally and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
SHIPFLOW_STATUSES = ("completed", "failed")
SHIPFLOW_MAX_ITEMS = 65536
SHIPFLOW_CHAINS = {
    "incomplete": ["continue", "fix", "qa", "merge"],
    "broken": ["fix", "qa", "merge"],
    "needs-qa": ["qa", "merge"],
    "ready": ["merge"],
    "followup": ["followup"]}

_shipflow_num = _gate_num_finite_named
_shipflow_hash = _gate_hash


def shipflow_expected_chain(classification):
    """السلسلة الدقيقة التي يجب أن يرسلها تصنيف ما."""
    return list(SHIPFLOW_CHAINS.get(
        str(classification or ""), []))


def shipflow_resume_point(steps):
    """أول خطوة غير معلّمة (None إن عُلّمت كلها)،
    ومشاكل الاستئناف: معلّمة بعد مفتوحة، أو معلّمة
    بلا نقطة حفظ خاصة بها أو بنقطة مشتركة."""
    problems, resume, seen_open = [], None, False
    checkpoints = set()
    for step in steps or []:
        if not isinstance(step, dict):
            problems.append("bad-step")
            continue
        sid = str(step.get("id") or "")
        if step.get("checked"):
            if seen_open:
                problems.append("checked-after-open:" + sid)
            checkpoint = str(step.get("checkpoint") or "")
            if not checkpoint:
                problems.append("no-checkpoint:" + sid)
            elif checkpoint in checkpoints:
                problems.append("shared-checkpoint:" + sid)
            checkpoints.add(checkpoint)
        else:
            if resume is None:
                resume = sid
            seen_open = True
    return resume, sorted(set(problems))


def _shipflow_config_problems(config, cfg_hash, labels):
    problems = []
    if not cfg_hash:
        problems.append("config-hash-undeclared")
    if not str(config.get("base_branch") or ""):
        problems.append("config-no-base-branch")
    if not [x for x in config.get("validation") or []
            if str(x).strip()]:
        problems.append("config-no-validation")
    if not labels:
        problems.append("config-no-labels")
    return problems


def shipflow_compile(title, config, steps, dispatch=None,
                     merge=None, install=None,
                     width=540, height=960):
    """تجميع تشغيل تسليم واحد: إعداد مشترك وتسمية
    ذاتية ونقطة استئناف وسلسلة إرسال ودمج محروس
    بـQA وتثبيت آمن الملكية. يعيد التجميع المبصوم
    الذي تعيد البوابة اشتقاقه حرفيًا."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(config, dict) or not config:
        raise ValueError("config must be a non-empty dict")
    if not isinstance(steps, list) or not steps:
        raise ValueError("steps must be a non-empty list")
    if len(steps) > SHIPFLOW_MAX_ITEMS:
        raise ValueError("too many steps")
    width = int(_shipflow_num(width, "width"))
    height = int(_shipflow_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")

    cfg_hash = str(config.get("hash") or "")
    labels = [str(x) for x in config.get("labels") or []]
    config_p = _shipflow_config_problems(
        config, cfg_hash, labels)

    rows, autonomy_p = [], []
    for step in steps:
        if not isinstance(step, dict):
            autonomy_p.append("bad-step")
            continue
        sid = str(step.get("id") or "")
        name = str(step.get("name") or "")
        autonomous = bool(step.get("autonomous"))
        if str(step.get("config_hash") or "") != cfg_hash:
            config_p.append("step-config-mismatch:" + sid)
        if name.startswith("auto-") != autonomous:
            autonomy_p.append("autonomy-name-mismatch:" + sid)
        if autonomous and step.get("prompted"):
            autonomy_p.append("auto-step-prompted:" + sid)
        if not autonomous and not str(
                step.get("handoff") or "").strip():
            autonomy_p.append("interactive-no-handoff:" + sid)
        rows.append({
            "id": sid, "name": name,
            "autonomous": autonomous,
            "checked": bool(step.get("checked")),
            "checkpoint": str(step.get("checkpoint") or "")})
    resume, resume_p = shipflow_resume_point(steps)

    disp = dispatch if isinstance(dispatch, dict) else {}
    classification = str(disp.get("classification") or "")
    chain = [str(x) for x in disp.get("chain") or []]
    dispatch_p = []
    if not str(disp.get("diagnosis") or "").strip():
        dispatch_p.append("dispatch-no-diagnosis")
    if classification not in SHIPFLOW_CHAINS:
        dispatch_p.append("dispatch-unknown-class:"
                          + classification)
    elif chain != shipflow_expected_chain(classification):
        dispatch_p.append("dispatch-chain-mismatch")
    if disp.get("creates_pr"):
        dispatch_p.append("dispatcher-creates-duplicate")
    if disp.get("implements"):
        dispatch_p.append("dispatcher-reimplements")
    if disp.get("resume_step") != resume:
        resume_p.append("resume-declared-mismatch")

    mrg = merge if isinstance(merge, dict) else {}
    qa_p = []
    if mrg.get("merged_at") is not None:
        try:
            qa_at = _shipflow_num(mrg.get("qa_at"), "qa_at")
            merged_at = _shipflow_num(
                mrg.get("merged_at"), "merged_at")
        except (ValueError, TypeError):
            qa_at, merged_at = -1.0, -1.0
            qa_p.append("bad-merge-times")
        if not mrg.get("qa_passed"):
            qa_p.append("merged-without-qa-pass")
        if not mrg.get("review_approved"):
            qa_p.append("merged-without-review")
        if not mrg.get("validation_passed"):
            qa_p.append("merged-without-validation")
        if merged_at <= qa_at:
            qa_p.append("merged-before-qa")
        missing = [x for x in labels
                   if x not in (mrg.get("labels") or [])]
        if missing:
            qa_p.append("merge-labels-missing:"
                        + ",".join(missing))
    elif "merge" in chain:
        qa_p.append("chain-merges-but-no-merge-record")

    inst = install if isinstance(install, dict) else {}
    own_p, touched, skipped = [], [], []
    for item in inst.get("items") or []:
        if not isinstance(item, dict):
            own_p.append("bad-install-item")
            continue
        name = str(item.get("name") or "")
        action = str(item.get("action") or "skip")
        if action == "skip":
            skipped.append(name)
            continue
        touched.append(name)
        if not item.get("owned") and not item.get("force"):
            own_p.append("touches-foreign:" + name)
        if action == "remove" and not item.get(
                "symlink_to_owned"):
            own_p.append("removes-not-owned-link:" + name)
        if action == "upgrade" and item.get(
                "locally_edited") and str(
                item.get("hash_before") or "") != str(
                item.get("hash_after") or ""):
            own_p.append("upgrade-clobbers-local-edit:"
                         + name)

    problems = {
        "config": sorted(set(config_p)),
        "autonomy": sorted(set(autonomy_p)),
        "resume": sorted(set(resume_p)),
        "dispatch": sorted(set(dispatch_p)),
        "qagate": sorted(set(qa_p)),
        "ownership": sorted(set(own_p))}
    stats = {"steps": len(rows),
             "checked": sum(1 for r in rows if r["checked"]),
             "resume_step": resume,
             "classification": classification,
             "chain": chain,
             "touched": sorted(touched),
             "skipped": sorted(skipped),
             "problems": problems,
             "ship_ready": not any(problems.values())}
    body = {"kind": "shipflow-compile", "title": str(title),
            "width": width, "height": height,
            "config": {"hash": cfg_hash,
                       "base_branch": str(
                           config.get("base_branch") or ""),
                       "validation": [str(x) for x in
                                      config.get(
                                          "validation")
                                      or []],
                       "labels": labels},
            "steps": rows,
            "dispatch": copy.deepcopy(disp),
            "merge": copy.deepcopy(mrg),
            "install_items": copy.deepcopy(
                inst.get("items") or []),
            "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        shipflow_png_bytes(title, config, steps, dispatch,
                           merge, install, width, height,
                           _compiled=body)).hexdigest()
    body["sha256"] = _shipflow_hash(body)
    return body


def shipflow_png_bytes(title, config, steps, dispatch=None,
                       merge=None, install=None,
                       width=540, height=960, _compiled=None):
    """تصيير لوحة التسليم: قائمة بنقطة الاستئناف
    وسلسلة الإرسال وحالة QA/الدمج. بكسلات حقيقية
    محليًا."""
    from PIL import Image, ImageDraw
    body = _compiled or shipflow_compile(
        title, config, steps, dispatch, merge, install,
        width, height)
    img = Image.new("RGB", (720, 900), (16, 16, 20))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "shipflow %s" % body["title"],
              fill=(255, 255, 255))
    st = body["stats"]
    for i, row in enumerate(body["steps"][:14]):
        y = 48 + i * 44
        is_resume = row["id"] == st["resume_step"]
        fill = (64, 140, 110) if row["checked"] else (
            (170, 120, 40) if is_resume else (70, 70, 90))
        draw.rectangle([20, y, 470, y + 36], fill=fill,
                       outline=(240, 240, 240))
        draw.text((28, y + 4),
                   "%s %s%s" % ("[x]" if row["checked"]
                                else "[ ]", row["name"],
                                "  <- resume" if is_resume
                                else ""),
                   fill=(255, 255, 255))
        draw.text((28, y + 20),
                   "%s | checkpoint %s"
                   % ("auto" if row["autonomous"]
                      else "handoff",
                      row["checkpoint"] or "-"),
                   fill=(220, 240, 220))
    draw.text((20, 700),
              "class %s chain %s"
              % (st["classification"],
                 ">".join(st["chain"])),
              fill=(255, 220, 120))
    draw.text((20, 730),
              "checked %d/%d resume %s"
              % (st["checked"], st["steps"],
                 st["resume_step"]),
              fill=(160, 255, 200))
    draw.text((20, 760),
              "touched %s skipped %s"
              % (",".join(st["touched"]),
                 ",".join(st["skipped"])),
              fill=(200, 220, 255))
    draw.text((20, 790), "ship_ready %s" % st["ship_ready"],
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _shipflow_args(d):
    return (d.get("title"), d.get("config"), d.get("steps"),
            d.get("dispatch"), d.get("merge"),
            d.get("install"), d.get("width", 540),
            d.get("height", 960))


def shipflow_svg_text(title, config, steps, dispatch=None,
                      merge=None, install=None, **kw):
    proof = shipflow_compile(title, config, steps, dispatch,
                             merge, install, **kw)
    bars = []
    for i, row in enumerate(proof["steps"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="%s"/><text x="20" y="%d" '
            'font-size="13">%s %s</text>'
            % (30 + i * 30,
               240 if row["checked"] else 120,
               "#408c6e" if row["checked"] else "#aa7828",
               44 + i * 30,
               "[x]" if row["checked"] else "[ ]",
               row["name"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">chain %s ship %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars),
               ">".join(proof["stats"]["chain"]),
               proof["stats"]["ship_ready"]))


def shipflow_manifest_text(title, config, steps,
                           dispatch=None, merge=None,
                           install=None, **kw):
    proof = shipflow_compile(title, config, steps, dispatch,
                             merge, install, **kw)
    st = proof["stats"]
    lines = ["shipflow %s" % title,
             "checked %d/%d resume %s class %s chain %s"
             % (st["checked"], st["steps"], st["resume_step"],
                st["classification"], ">".join(st["chain"]))]
    for row in proof["steps"]:
        lines.append("step %s %s checked %s checkpoint %s"
                     % (row["id"], row["name"],
                        row["checked"],
                        row["checkpoint"] or "-"))
    lines.append("touched %s skipped %s ship %s render %s "
                 "sha256 %s"
                 % (",".join(st["touched"]),
                    ",".join(st["skipped"]),
                    st["ship_ready"], proof["render_sha256"],
                    proof["sha256"]))
    return "\n".join(lines) + "\n"


def shipflow_export_json_text(title, config, steps,
                              dispatch=None, merge=None,
                              install=None, **kw):
    return json.dumps(shipflow_compile(
        title, config, steps, dispatch, merge, install,
        **kw), indent=2, sort_keys=True) + "\n"


def shipflow_export_csv_text(title, config, steps,
                             dispatch=None, merge=None,
                             install=None, **kw):
    proof = shipflow_compile(title, config, steps, dispatch,
                             merge, install, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["step", "name", "autonomous", "checked",
                     "checkpoint"])
    for row in proof["steps"]:
        writer.writerow([row["id"], row["name"],
                         row["autonomous"], row["checked"],
                         row["checkpoint"]])
    return buf.getvalue()


def _shipflow_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("shipflow-invalid-input", "error",
            "shipflow bundle must be a dict",
            "declare a shipflow bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("shipflow-board-undeclared", "error",
            "shipflow name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("shipflow-licence", "error",
            "licence %r is not contract-only "
            "(open-mercato/skills, MIT; one config, auto- "
            "autonomy contract, resume from first unchecked, "
            "dispatcher chains without re-implementing, "
            "QA-guarded merge, ownership-safe install; house "
            "pattern contract-only, host agents outside, no "
            "code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = shipflow_compile(*_shipflow_args(d))
    except (ValueError, TypeError) as exc:
        add("shipflow-invalid-input", "error", str(exc),
            "declare a run the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"steps": st["steps"],
                 "checked": st["checked"],
                 "resume_step": st["resume_step"],
                 "classification": st["classification"],
                 "chain": st["chain"],
                 "touched": st["touched"],
                 "skipped": st["skipped"],
                 "ship_ready": st["ship_ready"]}
        labels = {
            "config": ("shipflow-config",
                       "one config hash bound by every step"),
            "autonomy": ("shipflow-autonomy",
                         "auto- = autonomous, never prompts; "
                         "others hand back"),
            "resume": ("shipflow-resume",
                       "checked prefix with checkpoints; "
                       "resume at first unchecked"),
            "dispatch": ("shipflow-dispatch",
                         "diagnose, classify, chain exactly; "
                         "never re-implement or duplicate"),
            "qagate": ("shipflow-qagate",
                       "merge only after QA, review and "
                       "validation, labelled"),
            "ownership": ("shipflow-ownership",
                          "touch only owned items; preserve "
                          "local edits")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        if proof["steps"] and all(
                r["autonomous"] for r in proof["steps"]):
            add("shipflow-no-handoff", "warning",
                "all %d steps are autonomous; no human "
                "handoff point" % len(proof["steps"]),
                "keep one handoff step for human control",
                "autonomy")
        if complete:
            if rendered != proof:
                add("shipflow-rendered-mismatch", "error",
                    "rendered shipflow compile differs "
                    "from shipflow_compile output",
                    "ship shipflow_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SHIPFLOW_STATUSES:
        add("shipflow-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("shipflow-output-failed", "error",
            "shipflow marked failed",
            "recompile the run; do not ship")
    return findings, complete, verified, facts


def _shipflow_evaluate(d):
    raw, complete, verified, facts = \
        _shipflow_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "shipflow-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding "
                                     "without a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "shipflow-accept-unknown-code",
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


def _shipflow_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("shipflow bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "config", "steps",
            "dispatch", "merge", "install")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def shipflow_plan(d):
    """تخطّط بوابة shipflow: board/licence/title/config/
    steps/dispatch/merge/install + width/height/rendered/
    status/accepted. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا."""
    return _gate_plan("shipflow", _shipflow_normalise,
                      _shipflow_evaluate, d)


shipflow_check = _gate_check_fn(
    "shipflow", "a", _shipflow_evaluate,
    "shipflow_coverage",
    doc="تتحقق من قاموس :func:`shipflow_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


shipflow_report = _gate_report_fn(
    "shipflow", shipflow_check,
    doc="نتيجة البوابة + عدّات لكل كود لتشغيل تسليم.")


def shipflow_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة shipflow
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = shipflow_check(plan)
    lines = ["shipflow: %d error(s), %d warning(s), "
             "shipflow_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["shipflow_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def shipflow_coverage():
    """ضمانات shipflow التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد حساب
    الإعداد والذاتية والاستئناف والإرسال وQA
    والملكية بنفسها؛ الوكلاء المضيفون واستضافة
    git ونماذجهم (MIT كما دوّنها القلم، عقد فقط)
    يبقون خارجًا."""
    return _gate_coverage(SHIPFLOW_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SHIPFLOW_GUARANTEES])


def _handler(payload):
    """حكم film.shipflow على حزمة معلنة.

    بحمولة فيها title وconfig وsteps بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("shipflow needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("config") is None \
                or bundle.get("steps") is None:
            raise ValueError(
                "shipflow needs rendered, or "
                "title+config+steps")
        bundle["rendered"] = shipflow_compile(
            bundle["title"], bundle["config"],
            bundle["steps"], bundle.get("dispatch"),
            bundle.get("merge"), bundle.get("install"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = shipflow_report(shipflow_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد خط تسليم واحد محليًا: إعداد ملتزم واحد (فرع أساس وأوامر تحقق ووسوم) تقرأه كل خطوة وكل خطوة مربوطة ببصمة الإعداد نفسها، وبادئة auto- هي العقد فالخطوات الذاتية لا تسأل أبدًا وغيرها يعيد التحكم بتسليم مسجل، والخطوات المعلّمة بادئة متصلة لكل منها نقطة حفظها والاستئناف أول خطوة غير معلّمة معاد حسابه لا معلنًا، والمرسِل يشخّص ويصنّف ويسلسل بالضبط المهارات التي يحتاجها الصنف ولا ينفّذ شيئًا بنفسه ولا يفتح مكررًا، والدمج فقط بعد نجاح QA وموافقة مراجعة وتحقق بذلك الترتيب الزمني وبوسوم الإعداد على التسليم، والتثبيت/الترقية/الإزالة تمسّ العناصر المملوكة فقط والأجنبية تُتخطى ما لم تُفرض والتعديلات المحلية تنجو من الترقيات بلا تغيير، ولوحة التسليم مصيّرة محليًا فعلًا مبصومة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (shipflow open-mercato skills config autonomy resume dispatch qagate ownership ship auditable)',
        'board{name}, licence, title, config, steps, dispatch?, merge?, install?, width?, height?, rendered? | title+config+steps, accepted?'),
}
