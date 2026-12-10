"""بوابة نموذج الكلام المثبّت (film.rawi).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``rawi`` في القلم الحي (هبطت على main بعد ``37629ab``
حتى ``a71b747``): صوت الدعاء/الكلمات العربي لا يجوز أن
يكون «أحدث نموذج اليوم» — يُثبَّت كل نموذج كلام (TTS/STT)
بمراجعة دقيقة 40-hex + هاش sha256 لملف الأوزان + حجم +
رخصة + لهجة + بيئة تشغيل محلية، وتُجمَّع وظائف TTS/STT
المُعلنة مقابل البيان المثبّت إلى طلبات متوافقة مع واجهة
OpenAI مع مجموعة التنزيل (المستخدم فعليًا فقط) وتقدير مدد
وهاش على البيان+الطلبات. البوابة تعيد اشتقاق كل شيء من
المصدر المُعلن وترفض: نموذجًا غير مثبّت، مسار copyleft
غير معزول في عملية منفصلة، رخصة مقيدة/مجهولة، عدم تطابق
المهمة أو اللهجة، وصوتًا اصطناعيًا بلا إفصاح. الفكرة
والعتبات مدروسة؛ الكود هنا من الصفر بمكتبة قياسية فقط،
بلا استيراد من القلم وبلا نسخ حرفي وبلا أوزان/مسار مدفوع.

الفرق عن القدرات القريبة: ``film.vad_gate`` تجد مقاطع
الكلام، ``film.wordcaps`` تحرّر توقيتات الترجمة،
``film.word_caption`` تجمّعها، و``audio.*`` تقيس/تمزج
الصوت القائم. هذه تضيف طبقة ما قبل التشغيل: أي نموذج
بالضبط، بأي رخصة ولهجة، سيولّد الصوت أو يفرّغه — مثبّتًا
ومبرهنًا قبل تنزيل أي وزن.

- :func:`speech_licence_class` تصنيف الرخصة: permissive /
  copyleft / restricted / unknown، والمجهول لا يُمرَّر صمتًا.
- :func:`speech_model_pin` تثبيت نموذج واحد والتحقق منه؛
  ``main``/``latest`` بدل مراجعة دقيقة يرفع ``ValueError``.
- :func:`speech_runtime_compile` حلّ الوظائف مقابل البيان
  وإصدار الطلبات ومجموعة التنزيل والهاش.
- البوابة ``rawi_plan/check/report/text/coverage`` تحكم
  على الحزمة {film, source, measured, accepted} بست
  ضمانات: إعلان، تثبيت، رخصة، لهجة، إفصاح، ومخرج مكتمل
  بهاش مثبّت. الإعفاءات ``accepted`` بكود دقيق + سبب
  مكتوب؛ التحذير وحده يسحب ``rawi_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي.

حد صريح: تشغيل الأوزان نفسها (تنزيل/استدلال TTS/STT)
يبقى لبيئة التشغيل المحلية المُعلنة؛ هذه البوابة تثبّت
وتجمّع وتحكم فقط، ولا تتحقق من أن الهاش المُعلن يطابق
ملفًا على القرص، ولا من جودة الصوت الناتج.
"""

import hashlib
import json
import re

CAPABILITY = "film.rawi"

RAWI_GUARANTEES = (
    ("declared", "الفيلم وبيئة تشغيل الكلام مُعلنان"),
    ("pinned", "كل نموذج مثبّت بمراجعة+هاش+حجم"),
    ("licence", "الرخص مُخلّصة ومسارات copyleft معزولة"),
    ("dialect", "مهمة الوظيفة ولهجتها تطابقان النموذج المثبّت"),
    ("disclosure", "الصوت الاصطناعي مُفصَح عنه في كل وظيفة TTS"),
    ("output", "الطلبات معاد اشتقاقها والهاش مثبّت"),
)
RAWI_STATUSES = ("completed", "failed")
RAWI_TASKS = ("tts", "stt")
RAWI_DIALECTS = ("msa", "saudi", "egyptian", "iraqi",
                 "moroccan", "multi")
RAWI_RUNTIMES = ("onnx", "ctranslate2", "gguf")
RAWI_PERMISSIVE = ("MIT", "Apache-2.0", "BSD-2-Clause",
                   "BSD-3-Clause", "CC0-1.0", "OFL-1.1",
                   "ISC", "Unlicense")
RAWI_COPYLEFT_PREFIXES = ("GPL", "AGPL", "LGPL", "MPL",
                          "EPL", "EUPL")
RAWI_RESTRICTED_MARKERS = ("OpenRAIL", "RAIL", "NC",
                           "NonCommercial", "research-only",
                           "proprietary")
RAWI_SIZE_WARN_MB = 2048.0
RAWI_TTS_WORDS_PER_S = 2.15
RAWI_ENDPOINTS = {"tts": "/v1/audio/speech",
                  "stt": "/v1/audio/transcriptions"}
_DISCLOSURE_KEYS = ("synthetic", "ai", "اصطناعي", "ذكاء")


def speech_licence_class(licence):
    """صنّف سلسلة رخصة نموذج: ``permissive`` أو
    ``copyleft`` أو ``restricted`` أو ``unknown``. الرخصة
    المركّبة (``MIT OR Apache-2.0``) متساهلة فقط إن كانت
    كل بدائلها كذلك، وجزء copyleft واحد يجعلها copyleft،
    والمقيّدة (OpenRAIL/NC/بحثي/ملكية) تُرفض قبل أي شيء.
    المجهول لا يُخلَّص بصمت أبدًا."""
    text = str(licence or "").strip()
    if not text:
        return "unknown"
    lowered = text.lower()
    if any(marker.lower() in lowered
           for marker in RAWI_RESTRICTED_MARKERS):
        return "restricted"
    parts = [p.strip() for p in re.split(
        r"\s+(?:AND|OR)\s+",
        text.replace("(", " ").replace(")", " "))]
    parts = [p for p in parts if p]
    if parts and all(p in RAWI_PERMISSIVE for p in parts):
        return "permissive"
    if any(p.startswith(RAWI_COPYLEFT_PREFIXES) for p in parts):
        return "copyleft"
    return "unknown"


def _is_hex(text, length):
    return (len(text) == length
            and all(c in "0123456789abcdef" for c in text))


def speech_model_pin(model):
    """تحقق من مدخل نموذج كلام مثبّت وطبّعه.

    المطلوب: ``id``، ``task`` ‏(tts/stt)، ``dialect``،
    ``source`` (مستودع الأوزان)، ``revision`` (مراجعة
    40-hex دقيقة — ``main``/``latest`` يرفعان)، ``sha256``
    ‏(64-hex لملف الأوزان)، ``size_mb`` أكبر من صفر،
    ``licence``، ``runtime`` ‏(onnx/ctranslate2/gguf —
    مسارات CPU المحلية). الاختياري: ``voice`` (اسم صوت
    TTS)، ``isolated`` (True حين يعمل مسار copyleft عمليةً
    منفصلة لا مدمجة أبدًا). يعيد JSON صريحًا."""
    m = model if isinstance(model, dict) else {}
    mid = str(m.get("id", "") or "").strip()
    task = str(m.get("task", "") or "").strip().lower()
    dialect = str(m.get("dialect", "") or "").strip().lower()
    source = str(m.get("source", "") or "").strip()
    revision = str(m.get("revision", "") or "").strip().lower()
    digest = str(m.get("sha256", "") or "").strip().lower()
    licence = str(m.get("licence", "") or "").strip()
    runtime = str(m.get("runtime", "") or "").strip().lower()
    try:
        size_mb = float(m.get("size_mb"))
    except (TypeError, ValueError):
        size_mb = 0.0
    if not mid:
        raise ValueError("speech model needs an id")
    if task not in RAWI_TASKS:
        raise ValueError("model %r task must be tts/stt" % (mid,))
    if dialect not in RAWI_DIALECTS:
        raise ValueError(
            "model %r dialect %r not in %s"
            % (mid, dialect, "/".join(RAWI_DIALECTS)))
    if not source:
        raise ValueError(
            "model %r source repo not declared" % (mid,))
    if not _is_hex(revision, 40):
        raise ValueError(
            "model %r revision must be an exact 40-hex "
            "commit pin, not a branch/latest" % (mid,))
    if not _is_hex(digest, 64):
        raise ValueError(
            "model %r sha256 must be 64 hex chars" % (mid,))
    if size_mb <= 0:
        raise ValueError("model %r size_mb must be > 0" % (mid,))
    if not licence:
        raise ValueError("model %r licence not declared" % (mid,))
    if runtime not in RAWI_RUNTIMES:
        raise ValueError(
            "model %r runtime must be a local CPU route "
            "(onnx/ctranslate2/gguf)" % (mid,))
    return {"id": mid, "task": task, "dialect": dialect,
            "source": source, "revision": revision,
            "sha256": digest, "size_mb": round(size_mb, 3),
            "licence": licence,
            "licence_class": speech_licence_class(licence),
            "runtime": runtime,
            "voice": str(m.get("voice", "") or "").strip(),
            "isolated": bool(m.get("isolated"))}


def speech_runtime_compile(models, jobs):
    """حلّ وظائف كلام مُعلنة مقابل نماذج مثبّتة.

    ``models`` مداخل :func:`speech_model_pin`؛ ``jobs``
    عناصر ``{"id", "task", "dialect", "model_id",
    "text" (tts) أو "audio"+"duration_s" (stt),
    "disclosure" (tts)}``. يصدر البيان المثبّت، وطلبًا
    متوافقًا مع واجهة OpenAI لكل وظيفة (نقطة نهاية، تثبيت
    النموذج، لهجة، مدة مقدّرة: TTS عند
    ``RAWI_TTS_WORDS_PER_S`` وSTT كما أُعلنت)، ومجموعة
    التنزيل (النماذج المستخدمة فقط بمجموع MB)، والنماذج
    غير المستخدمة، وهاش sha256 على البيان+الطلبات — الحزمة
    الدقيقة التي ستسحبها بيئة محلية وتشغّلها."""
    manifest, by_id = [], {}
    for model in models or []:
        pin = speech_model_pin(model)
        if pin["id"] in by_id:
            raise ValueError(
                "duplicate speech model id %r" % (pin["id"],))
        by_id[pin["id"]] = pin
        manifest.append(pin)
    if not manifest:
        raise ValueError("speech manifest needs >=1 model")
    requests, seen_jobs = [], set()
    for job in jobs or []:
        j = job if isinstance(job, dict) else {}
        jid = str(j.get("id", "") or "").strip()
        task = str(j.get("task", "") or "").strip().lower()
        dialect = str(j.get("dialect", "") or "").strip().lower()
        model_id = str(j.get("model_id", "") or "").strip()
        if not jid or jid in seen_jobs:
            raise ValueError(
                "speech job ids must be unique/non-empty")
        seen_jobs.add(jid)
        if task not in RAWI_TASKS:
            raise ValueError("job %r task must be tts/stt" % (jid,))
        if dialect not in RAWI_DIALECTS:
            raise ValueError(
                "job %r dialect %r unknown" % (jid, dialect))
        if model_id not in by_id:
            raise ValueError(
                "job %r names unknown model %r" % (jid, model_id))
        pin = by_id[model_id]
        if task == "tts":
            text = str(j.get("text", "") or "").strip()
            if not text:
                raise ValueError("tts job %r needs text" % (jid,))
            words = len(text.split())
            duration = round(words / RAWI_TTS_WORDS_PER_S, 3)
            payload = {"model": model_id, "input": text,
                       "voice": pin["voice"] or "default",
                       "response_format": "wav"}
            disclosure = str(j.get("disclosure", "") or "").strip()
        else:
            audio = str(j.get("audio", "") or "").strip()
            try:
                duration = round(float(j.get("duration_s")), 3)
            except (TypeError, ValueError):
                duration = 0.0
            if not audio or duration <= 0:
                raise ValueError(
                    "stt job %r needs audio + duration_s" % (jid,))
            words = None
            payload = {"model": model_id, "file": audio,
                       "language": "ar",
                       "response_format": "verbose_json"}
            disclosure = ""
        requests.append({
            "id": jid, "task": task, "dialect": dialect,
            "model_id": model_id,
            "model_revision": pin["revision"],
            "endpoint": RAWI_ENDPOINTS[task],
            "payload": payload, "word_count": words,
            "estimated_duration_s": duration,
            "disclosure": disclosure})
    if not requests:
        raise ValueError("speech runtime needs >=1 job")
    used = sorted({r["model_id"] for r in requests})
    unused = sorted(set(by_id) - set(used))
    download_mb = round(sum(by_id[m]["size_mb"] for m in used), 3)
    canonical = json.dumps(
        {"manifest": manifest, "requests": requests},
        ensure_ascii=False, sort_keys=True)
    return {"status": "completed", "manifest": manifest,
            "requests": requests, "used_models": used,
            "unused_models": unused,
            "download_mb": download_mb,
            "model_count": len(manifest),
            "job_count": len(requests),
            "sha256": hashlib.sha256(
                canonical.encode("utf-8")).hexdigest()}


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    facts = {"model_count": measured.get("model_count"),
             "job_count": measured.get("job_count"),
             "download_mb": measured.get("download_mb"),
             "used_models": measured.get("used_models"),
             "unused_models": measured.get("unused_models"),
             "sha256": measured.get("sha256")}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("rawi-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("runtime", "") or "").strip():
        add("rawi-runtime-undeclared", "error",
            "speech runtime not declared",
            "declare source.runtime", "declared")
        complete = False
    expected = None
    try:
        expected = speech_runtime_compile(
            source.get("models") or [], source.get("jobs") or [])
    except (ValueError, TypeError, KeyError) as exc:
        add("rawi-manifest-bad", "error",
            "declared models/jobs do not compile: %s" % (exc,),
            "pin every model, declare valid jobs", "pinned")
        complete = False
    if expected is not None:
        if (measured.get("manifest") != expected["manifest"]
                or measured.get("requests")
                != expected["requests"]):
            add("rawi-output-bad", "error",
                "shipped manifest/requests are not the "
                "declared pins+jobs compiled",
                "ship speech_runtime_compile(...) verbatim",
                "output")
        for pin in expected["manifest"]:
            cls = pin["licence_class"]
            if cls in ("restricted", "unknown"):
                add("rawi-licence-uncleared", "error",
                    "model %s licence %r is %s, not cleared"
                    % (pin["id"], pin["licence"], cls),
                    "use a permissive-licence model or "
                    "verify the licence first", "licence")
            elif cls == "copyleft" and not pin["isolated"]:
                add("rawi-copyleft-not-isolated", "error",
                    "model %s route is %s and not isolated"
                    % (pin["id"], pin["licence"]),
                    "run copyleft routes as a separate "
                    "process, never embedded", "licence")
            elif cls == "copyleft":
                add("rawi-copyleft-isolated", "warning",
                    "model %s runs an isolated %s route"
                    % (pin["id"], pin["licence"]),
                    "keep the isolation boundary", "licence")
        by_id = {p["id"]: p for p in expected["manifest"]}
        for req in expected["requests"]:
            pin = by_id[req["model_id"]]
            if req["task"] != pin["task"]:
                add("rawi-task-mismatch", "error",
                    "job %s is %s but model %s is %s"
                    % (req["id"], req["task"], pin["id"],
                       pin["task"]),
                    "match job task to the model", "dialect")
            if (pin["dialect"] != "multi"
                    and req["dialect"] != pin["dialect"]):
                add("rawi-dialect-mismatch", "error",
                    "job %s dialect %s but model %s is %s"
                    % (req["id"], req["dialect"], pin["id"],
                       pin["dialect"]),
                    "pick a model for the job dialect", "dialect")
            if req["task"] == "tts":
                disc = req["disclosure"].lower()
                if not any(k in disc for k in _DISCLOSURE_KEYS):
                    add("rawi-disclosure-missing", "error",
                        "tts job %s has no synthetic-voice "
                        "disclosure" % (req["id"],),
                        "disclose the synthetic voice in "
                        "the caption/credits", "disclosure")
        for mid in expected["unused_models"]:
            add("rawi-model-unused", "warning",
                "model %s pinned but no job uses it" % (mid,),
                "drop it from the download set or use it",
                "pinned")
        if expected["download_mb"] > RAWI_SIZE_WARN_MB:
            add("rawi-download-large", "warning",
                "download set is %.0f MB (warn > %.0f)"
                % (expected["download_mb"], RAWI_SIZE_WARN_MB),
                "prefer smaller CPU models", "pinned")
        if measured.get("sha256") != expected["sha256"]:
            add("rawi-sha-mismatch", "error",
                "sha256 does not pin manifest+requests",
                "pin the exact shipped bundle", "output")
            complete = False
    status = measured.get("status")
    if status not in RAWI_STATUSES:
        add("rawi-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("rawi-output-failed", "error",
            "the speech runtime compile failed",
            "fix the compile before shipping", "output")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "rawi-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "rawi-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("rawi bundle must be a dict")
    film = bundle.get("film") if isinstance(
        bundle.get("film"), dict) else {}
    source = bundle.get("source") if isinstance(
        bundle.get("source"), dict) else {}
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": {"runtime": source.get("runtime"),
                       "models": source.get("models"),
                       "jobs": source.get("jobs")},
            "measured": dict(bundle.get("measured") or {}),
            "accepted": accepted}


def rawi_plan(bundle):
    """خطّط بوابة rawi. ``bundle`` هو ``{"film": {"name"},
    "source": {"runtime", "models", "jobs"}, "measured":
    <مخرج speech_runtime_compile>, "accepted": [...]}``.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا (بيان/
    طلبات/هاش معاد اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "rawi", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "rawi_ready": errors == 0 and complete and verified,
        "complete": complete, "rawi_verified": verified,
        "facts": facts})
    return normalised


def rawi_check(plan):
    """تحقق من قاموس :func:`rawi_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) or plan.get("kind") != "rawi":
        raise ValueError("not a rawi_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "rawi_ready": errors == 0 and complete and verified,
            "complete": complete, "rawi_verified": verified,
            "facts": facts, "coverage": rawi_coverage()}


def rawi_report(plan):
    """نتيجة البوابة + عدّ لكل كود لمجموعة وظائف كلام واحدة."""
    result = rawi_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = rawi_text(plan)
    return result


def rawi_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = rawi_check(plan)
    lines = ["rawi: %d error(s), %d warning(s), "
             "rawi_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["rawi_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def rawi_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    speech_model_pin تثبّت النموذج، speech_runtime_compile
    تحلّ الوظائف إلى طلبات، وهذه البوابة تحكم على الرخصة/
    اللهجة/الإفصاح؛ تشغيل الأوزان يبقى لبيئة التشغيل."""
    pipeline = [
        ("declared", "covered", "الفيلم وبيئة التشغيل مُعلنان"),
        ("pinned", "covered", "مراجعة+هاش+حجم لكل نموذج"),
        ("licence", "covered",
         "copyleft معزول والمقيّد مرفوض"),
        ("dialect", "covered", "مهمة+لهجة متطابقتان لكل وظيفة"),
        ("disclosure", "covered", "الصوت الاصطناعي مُفصَح عنه"),
        ("output", "covered", "طلبات معاد اشتقاقها وهاش مثبّت"),
        ("runtime", "new", "تشغيل الأوزان يبقى لبيئة التشغيل"),
    ]
    return {"total": len(RAWI_GUARANTEES),
            "enforced": len(RAWI_GUARANTEES),
            "guarantees": [g[0] for g in RAWI_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {models[], jobs[], film, source} فيُثبَّت
    البيان وتُجمَّع الطلبات هنا (mode: "compile")؛ بلا قياس
    وبلا نماذج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("rawi needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        models = bundle.get("models")
        jobs = bundle.get("jobs")
        source = dict(bundle.get("source") or {})
        if models is None:
            models = source.get("models")
        if jobs is None:
            jobs = source.get("jobs")
        if not isinstance(models, list) or not models \
                or not isinstance(jobs, list) or not jobs:
            raise ValueError("rawi needs measured, or models+jobs")
        source.setdefault("models", models)
        source.setdefault("jobs", jobs)
        bundle["source"] = source
        bundle["measured"] = speech_runtime_compile(models, jobs)
        mode = "compile"
    report = rawi_report(rawi_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "compile":
        report["manifest"] = bundle["measured"]["manifest"]
        report["requests"] = bundle["measured"]["requests"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة نموذج الكلام المثبّت: ثبّت كل نموذج TTS/STT عربي "
        "بمراجعة 40-hex وهاش أوزان وحجم ورخصة ولهجة وبيئة محلية، "
        "وجمّع الوظائف إلى طلبات متوافقة مع OpenAI ومجموعة تنزيل "
        "المستخدم فعليًا بهاش مثبّت — copyleft غير المعزول والرخصة "
        "المقيّدة/المجهولة وعدم تطابق اللهجة والصوت الاصطناعي بلا "
        "إفصاح كلها تُرفض قبل تنزيل أي وزن",
        "film{name}, source{runtime, models, jobs}, measured? | "
        "models[] + jobs[], accepted?"),
}
