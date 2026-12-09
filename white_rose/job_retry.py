"""تشغيل مهام تصيير مع إعادة محاولة ونقاط استئناف.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
``kosif-render-lab`` (kosif199022-jpg/kosif-render-lab @ 1e0b9d9a):
مهمة مكوّنة من خطوات متتابعة، كل خطوة لها حد محاولات
وانتظار بين المحاولات، ونقطة تفتيش تُحفَظ بعد كل خطوة ناجحة
فيستأنف التشغيل التالي من حيث توقف متخطيًا المكتمل. نموذج
فقط — لا نسخ حرفي ولا استيراد من المستودع المدروس، والمنطق
هنا مكتوب من الصفر.

المدخل: قائمة خطوات، كل خطوة قاموس ``{"name", "func",
"max_attempts", "delay_s"}`` — ``name`` اسم فريد، و``func``
دالة قابلة للاستدعاء بلا وسائط تعيد أي قيمة أو ترفع استثناءً
عند الفشل، و``max_attempts`` عدد المحاولات الأقصى (1 على
الأقل، الافتراضي 3)، و``delay_s`` الانتظار بالثواني بين
المحاولات (0 على الأقل، الافتراضي 0) — زائد ملف نقطة تفتيش
JSON اختياري يحمل أسماء الخطوات المكتملة من تشغيل سابق.

الخرج: ``run_job`` يشغّل الخطوات بالترتيب، يعيد المحاولة عند
الفشل حتى الحد، يحفظ نقطة التفتيش بعد كل خطوة ناجحة، ويتخطى
في الاستئناف الخطوات المكتملة. الفشل الدائم يوقف المهمة
بتقرير واضح (اسم الخطوة الفاشلة وعدد محاولاتها ورسالة الخطأ)
ولا يشغّل ما بعدها. التقرير JSON جاهز (``job_retry_report``)
بلا أوقات ولا مسارات ذاكرة، فهو حتمي لنفس المدخل.

القيود: المكتبة القياسية فقط. الخطوات دوال في العملية نفسها
(لا تعبر JSON)؛ فمعالج السجل JSON يخطط ويفحص فقط ولا ينفّذ.
الانتظار نوم حقيقي (``time.sleep``) ما لم يُمرَّر بديل في
``run_job`` — للاختبار مرّر دالة نوم وهمية. نقطة التفتيش
تُكتَب بتبديل ذري (ملف مؤقت ثم ``os.replace``). لا يُخمَّن
نجاح خطوة ولا تُعاد خطوة مكتملة في نفس التشغيل.

القبول: خطوة متذبذبة تنجح في المحاولة الثانية، وفشل دائم
يتوقف بعد الحد دون تشغيل ما بعده، واستئناف يتخطى المكتمل،
ونقطة تفتيش تُكتَب وتُقرأ — كلها في ``tests/test_job_retry.py``.
"""

import json
import os
import time

JOB_RETRY_KIND = "white-rose-job-retry/1"
CHECKPOINT_KIND = "white-rose-job-retry-checkpoint/1"
CAPABILITY = "render.job_retry"

DEFAULT_MAX_ATTEMPTS = 3
DEFAULT_DELAY_S = 0.0

_FINDING_CODES = ("empty-steps", "duplicate-step", "bad-attempts",
                  "bad-delay", "missing-callable", "bad-name",
                  "checkpoint-error")


def _step_descriptor(step):
    """تحقق من قاموس خطوة واحدة وأعده موحّدًا.

    ``func`` تُحفَظ في الخطة تحت مفتاح داخلي لا يدخل التقرير
    (الدوال لا تعبر JSON).
    """
    if not isinstance(step, dict):
        raise ValueError("job_retry: each step must be a dict, "
                         "got %r" % type(step).__name__)
    name = step.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("job_retry: step needs a non-empty "
                         "string 'name'")
    func = step.get("func")
    if func is not None and not callable(func):
        raise ValueError("job_retry: step %r 'func' is not callable"
                         % name)
    max_attempts = step.get("max_attempts", DEFAULT_MAX_ATTEMPTS)
    if (not isinstance(max_attempts, int)
            or isinstance(max_attempts, bool)
            or max_attempts < 1):
        raise ValueError("job_retry: step %r 'max_attempts' must be "
                         "an int >= 1" % name)
    delay_s = step.get("delay_s", DEFAULT_DELAY_S)
    if (not isinstance(delay_s, (int, float))
            or isinstance(delay_s, bool) or delay_s < 0):
        raise ValueError("job_retry: step %r 'delay_s' must be a "
                         "number >= 0" % name)
    return {"name": name, "max_attempts": max_attempts,
            "delay_s": float(delay_s), "func": func}


def _load_checkpoint(path, known_names):
    """اقرأ نقطة تفتيش؛ ملف غائب يعني بداية جديدة.

    أسماء مكتملة ليست في الخطة الحالية خطأ صريح (لا تُتخطَّى
    بصمت)؛ وملف تالف خطأ صريح كذلك.
    """
    if path is None:
        return []
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        raise ValueError("job_retry: cannot read checkpoint %r: %s"
                         % (path, exc))
    if (not isinstance(data, dict)
            or data.get("kind") != CHECKPOINT_KIND
            or not isinstance(data.get("completed"), list)):
        raise ValueError("job_retry: checkpoint %r is not a %s file"
                         % (path, CHECKPOINT_KIND))
    completed = data["completed"]
    unknown = [n for n in completed if n not in known_names]
    if unknown:
        raise ValueError("job_retry: checkpoint %r lists completed "
                         "steps not in this job: %s"
                         % (path, ", ".join(sorted(unknown))))
    if len(set(completed)) != len(completed):
        raise ValueError("job_retry: checkpoint %r repeats a "
                         "completed step" % path)
    return list(completed)


def _write_checkpoint(path, completed, attempts):
    """اكتب نقطة التفتيش بتبديل ذري (مؤقت ثم استبدال)."""
    data = {"kind": CHECKPOINT_KIND, "completed": list(completed),
            "attempts": dict(attempts)}
    tmp = "%s.tmp" % path
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, sort_keys=True,
                  indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def job_retry_plan(steps, checkpoint_path=None):
    """ابنِ خطة مهمة من قائمة خطوات ونقطة تفتيش اختيارية.

    الخطة قاموس ``{kind, steps, checkpoint_path, completed,
    funcs}``؛ ``steps`` أوصاف بلا دوال (JSON جاهزة)، و``funcs``
    خريطة الاسم ← الدالة للتنفيذ داخل العملية.
    """
    if checkpoint_path is not None and not isinstance(
            checkpoint_path, str):
        raise ValueError("job_retry: checkpoint_path must be a "
                         "string path or None")
    if not isinstance(steps, (list, tuple)):
        raise ValueError("job_retry: steps must be a list")
    descriptors = [_step_descriptor(s) for s in steps]
    if not descriptors:
        raise ValueError("job_retry: the job has no steps")
    names = [d["name"] for d in descriptors]
    if len(set(names)) != len(names):
        raise ValueError("job_retry: step names must be unique")
    completed = _load_checkpoint(checkpoint_path, set(names))
    return {"kind": JOB_RETRY_KIND,
            "steps": [{"name": d["name"],
                       "max_attempts": d["max_attempts"],
                       "delay_s": d["delay_s"]} for d in descriptors],
            "checkpoint_path": checkpoint_path,
            "completed": completed,
            "funcs": {d["name"]: d["func"] for d in descriptors}}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != JOB_RETRY_KIND
            or "steps" not in plan or "completed" not in plan
            or "funcs" not in plan):
        raise ValueError("not a job_retry_plan dict")


def job_retry_check(plan, require_callables=True):
    """افحص خطة مهمة؛ الأخطاء تمنع التشغيل والتحذيرات تُسجَّل.

    خطوة بلا دالة قابلة للاستدعاء خطأ (الخطة وحدها لا تُشغَّل)؛
    وخطوة مكتملة أصلًا في نقطة التفتيش تُسجَّل تحذيرًا لا خطأ.
    ``require_callables=False`` للتخطيط من JSON فقط (الدوال لا
    تعبر JSON) فيفحص المواصفات دون مطالبة بدوال.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    if not plan["steps"]:
        add("empty-steps", "error", "the job has no steps",
            "give at least one step")
    seen = set()
    for step in plan["steps"]:
        name = step.get("name")
        if name in seen:
            add("duplicate-step", "error",
                "step name %r is repeated" % name,
                "step names must be unique")
        seen.add(name)
        if (not isinstance(name, str) or not name.strip()):
            add("bad-name", "error", "a step has no usable name",
                "every step needs a non-empty string 'name'")
        if (not isinstance(step.get("max_attempts"), int)
                or step.get("max_attempts", 0) < 1):
            add("bad-attempts", "error",
                "step %r max_attempts must be an int >= 1" % name,
                "set max_attempts to 1 or more")
        if (not isinstance(step.get("delay_s"), (int, float))
                or step.get("delay_s", -1) < 0):
            add("bad-delay", "error",
                "step %r delay_s must be a number >= 0" % name,
                "set delay_s to 0 or more seconds")
        if require_callables and not callable(plan["funcs"].get(name)):
            add("missing-callable", "error",
                "step %r has no callable 'func'" % name,
                "pass a callable func to run the step in-process")
    done = set(plan["completed"])
    for step in plan["steps"]:
        if step.get("name") in done:
            add("checkpoint-error", "warning",
                "step %r is already complete in the checkpoint and "
                "will be skipped" % step["name"],
                "delete the checkpoint file to run the job from "
                "scratch")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def run_job(plan, sleep=None):
    """شغّل خطة مهمة: خطوات بالترتيب مع إعادة محاولة واستئناف.

    يتخطى الخطوات المكتملة في نقطة التفتيش، ويعيد المحاولة عند
    الفشل حتى الحد مع انتظار ``delay_s`` بين المحاولات (``sleep``
    بديل قابل للحقن، الافتراضي ``time.sleep``)، ويحفظ نقطة
    التفتيش بعد كل خطوة ناجحة. الفشل الدائم يوقف المهمة فورًا
    ويعيد تقرير تشغيل ``ok=False`` مع اسم الخطوة وعدد محاولاتها
    ورسالة الخطأ؛ ولا استثناء يُرفَع من هنا — الفشل يُروى في
    التقرير لا في الانهيار.
    """
    _require_plan(plan)
    check = job_retry_check(plan)
    if not check["ok"]:
        raise ValueError("job_retry: plan does not check out: %s"
                         % "; ".join(f["message"] for f in check["findings"]
                                     if f["severity"] == "error"))
    sleeper = time.sleep if sleep is None else sleep
    completed = list(plan["completed"])
    attempts = {}
    log = []
    for step in plan["steps"]:
        name = step["name"]
        if name in completed:
            log.append({"step": name, "status": "skipped",
                        "attempts": 0})
            attempts[name] = 0
            continue
        func = plan["funcs"][name]
        last_error = None
        tried = 0
        while tried < step["max_attempts"]:
            tried += 1
            try:
                func()
            except Exception as exc:  # noqa: BLE001 - الفشل يُسجَّل
                last_error = "%s: %s" % (type(exc).__name__, exc)
                if tried < step["max_attempts"] and step["delay_s"]:
                    sleeper(step["delay_s"])
                continue
            last_error = None
            break
        attempts[name] = tried
        if last_error is not None:
            log.append({"step": name, "status": "failed",
                        "attempts": tried, "error": last_error})
            return {"ok": False, "completed": completed,
                    "failed_step": name, "attempts": attempts,
                    "error": last_error, "log": log}
        completed.append(name)
        plan["completed"] = list(completed)
        log.append({"step": name, "status": "done",
                    "attempts": tried})
        if plan["checkpoint_path"] is not None:
            _write_checkpoint(plan["checkpoint_path"], completed,
                              attempts)
    return {"ok": True, "completed": completed,
            "failed_step": None, "attempts": attempts,
            "error": None, "log": log}


def job_retry_report(plan, run=None, require_callables=True):
    """تقرير الخطة (ومعه تقرير تشغيل إن وُجد)، جاهز لـ JSON."""
    _require_plan(plan)
    check = job_retry_check(plan, require_callables=require_callables)
    status = "planned"
    if run is not None:
        status = "ok" if run["ok"] else "failed"
    result = {"capability": CAPABILITY, "kind": JOB_RETRY_KIND,
              "status": status,
              "steps": plan["steps"],
              "checkpoint_path": plan["checkpoint_path"],
              "completed": list(plan["completed"]),
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"] and (run is None or run["ok"]),
              "findings": check["findings"]}
    if run is not None:
        result["attempts"] = run["attempts"]
        result["failed_step"] = run["failed_step"]
        result["error"] = run["error"]
        result["log"] = run["log"]
    result["text"] = job_retry_text(plan, run,
                                    require_callables=require_callables)
    return result


def job_retry_text(plan, run=None, require_callables=True):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة ولكل خطوة مشغَّلة."""
    _require_plan(plan)
    check = job_retry_check(plan, require_callables=require_callables)
    names = [s["name"] for s in plan["steps"]]
    if run is None:
        status = ("تُخطَّط" if check["ok"]
                  else "%d خطأ — ممنوعة التشغيل" % check["errors"])
        lines = ["مهمة تصيير (%s): %d خطوة، %d مكتملة، %s"
                 % (", ".join(names) if names else "بلا خطوات",
                    len(names), len(plan["completed"]), status)]
    else:
        if run["ok"]:
            status = "اكتملت"
        else:
            status = ("فشلت عند %r بعد %d محاولة"
                      % (run["failed_step"],
                         run["attempts"][run["failed_step"]]))
        lines = ["مهمة تصيير: %d خطوة، %d مكتملة، %s"
                 % (len(names), len(run["completed"]), status)]
        for entry in run["log"]:
            if entry["status"] == "done":
                lines.append("✓ %s: نجحت في المحاولة %d"
                             % (entry["step"], entry["attempts"]))
            elif entry["status"] == "skipped":
                lines.append("— %s: متخطاة (مكتملة من قبل)"
                             % entry["step"])
            else:
                lines.append("✗ %s: فشلت بعد %d محاولة — %s"
                             % (entry["step"], entry["attempts"],
                                entry["error"]))
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _job_retry_handler(payload):
    """معالج JSON: يخطط ويفحص فقط — التنفيذ يحتاج دوالًا في
    العملية نفسها فلا يعبر JSON. يقبل ``{"steps": [{name,
    max_attempts?, delay_s?}], "checkpoint_path"?}``.
    """
    if not isinstance(payload, dict) or "steps" not in payload:
        raise ValueError("job_retry needs {'steps': [...]}")
    steps = payload["steps"]
    if not isinstance(steps, list):
        raise ValueError("steps must be a list")
    for s in steps:
        if not isinstance(s, dict):
            raise ValueError("each step must be a dict")
    spec = [{"name": s.get("name"),
             "max_attempts": s.get("max_attempts",
                                   DEFAULT_MAX_ATTEMPTS),
             "delay_s": s.get("delay_s", DEFAULT_DELAY_S),
             "func": None} for s in steps]
    plan = job_retry_plan(spec,
                          checkpoint_path=payload.get(
                              "checkpoint_path"))
    return job_retry_report(plan, require_callables=False)


HANDLERS = {CAPABILITY: _job_retry_handler}
INFO = {
    CAPABILITY: ("شغّل مهمة تصيير بخطوات متتابعة مع إعادة محاولة "
                 "ونقطة تفتيش للاستئناف", "steps"),
}
