"""جسم تقرير البوابة المشترك للوردة البيضاء.

تدقيق 2026-12-10 (مقابل شريحة القلم الحي
``gate-report audit collapse 79 reports into
_gate_report`` حتى ``57d5f77``): أجسام
``*_report`` المكررة عبر وحدات البوابات — نتيجة
الفحص + عدّ النتائج بالكود + النص — طُويت في
المساعد أدناه. كل تقرير عام يحتفظ باسمه وتوثيقه
ويفوّض هنا، فتوجد أسلاك العدّ/النص مرة واحدة
بالضبط. التقارير ذات الحقول أو الدلالات الخاصة
(حقول إضافية، عدّ بقاعدة، مرجع) تبقى منفصلة في
وحداتها كما في القلم. لا قدرة مسجّلة هنا — بنية
داخلية فقط.

تدقيق run 78 (2026-12-10، مقابل شريحة القلم
``audit run 78 gate-text collapse`` حتى
``edd747d``): أجسام ``*_text`` المُقَولبة (سطر
أخطاء/تحذيرات و``<kind>_ready`` ثم سطر لكل نتيجة)
طُويت في :func:`gate_text` أدناه؛ كل نص عام يحتفظ
باسمه وتوثيقه ويفوّض هنا، فصيغة الملخص توجد مرة
واحدة بالضبط، والنصوص ذات الشكل المختلف تبقى
منفصلة في وحداتها كما في القلم. لا قدرة جديدة —
إعادة تنظيم داخلية بمخرجات مطابقة حرفيًا.

تدقيق gate-check (2026-12-10، مقابل شريحة القلم
``gate check audit collapse`` حتى ``88aa4a1``):
أجسام ``*_check`` المُقَولبة (رفض غير خطة النوع
ثم إعادة اشتقاق النتائج وعدّ أخطاء/تحذيرات وختم
``<kind>_ready``/complete/``<kind>_verified``/
facts/coverage) طُويت في :func:`gate_check`
أدناه؛ كل فحص عام يحتفظ باسمه وتوثيقه ويفوّض
هنا، فأسلاك التحقق توجد مرة واحدة بالضبط،
والفحوص ذات الشكل المختلف تبقى منفصلة في
وحداتها كما في القلم.

تدقيق gate-plan (2026-12-10، مقابل شريحة القلم
``gate-plan audit collapse`` حتى ``845b76e``):
أجسام ``*_plan`` المُقَولبة (تطبيع ثم تقييم ثم
عدّ أخطاء/تحذيرات وختم kind/findings/ok/waived
و``<kind>_ready``/complete/``<kind>_verified``/
facts) طُويت في :func:`gate_plan` أدناه؛ كل خطة
عامة تحتفظ باسمها وتوثيقها وتفوّض هنا، فأسلاك
الخطة توجد مرة واحدة بالضبط، والخطط ذات الشكل
المختلف تبقى منفصلة في وحداتها كما في القلم.
لا قدرة جديدة — إعادة تنظيم داخلية بمخرجات
مطابقة حرفيًا.

تدقيق gate-waiver (2026-12-11، مقابل شريحة
القلم ``gate waiver-filter audit collapse`` حتى
``893b022``): أجسام ``*_apply_accepted``
المُقَولبة (قبول بكود دقيق + سبب، والتنازل
الباطل خطأ ``<prefix>-accept-*`` بذاته) طُويت
في :func:`gate_apply_accepted` أدناه بشكليها
التاريخيين: الافتراضي (38 جسمًا؛ المعفاة
بترتيب القبول وأخطاء التنازل بعد النتائج
الباقية) و``errors_first`` (31 جسمًا؛ المعفاة
مرتّبة وأخطاء التنازل قبل النتائج، بصياغتها
الخاصة). كل مرشّح يحتفظ باسمه ويفوّض هنا،
فأسلاك التنازل توجد مرة واحدة بالضبط. الأجسام
الأربعة ذات الصياغة العربية المختلفة
(``font_qa`` و``gates_cue_cinema`` و
``gates_delivery`` و``gates_sheet_sprite``؛
رسائل/تلميحات عربية وقبول قائمة فقط وبناة
نتائج خاصة) تبقى منفصلة في وحداتها كما في
القلم. لا قدرة جديدة — إعادة تنظيم داخلية
بمخرجات مطابقة حرفيًا.
تدقيق gate-evaluate (2026-12-11، مقابل شريحة
القلم run 102 ``gate evaluate audit collapse``
حتى ``dccd40f``): أجسام ``*_evaluate`` المُقَولبة
(نتائج خام ثم إكراه قائمة ``accepted`` ثم فصل
النهائي عن المعفى) طُويت في :func:`gate_evaluate`
أدناه بشكليها التاريخيين: المباشر (35 جسمًا؛
``d.get("accepted")`` مباشرة) والمحروس بالقاموس
(38 جسمًا؛ غير القاموس يعني بلا إعفاءات). كل
مقيّم يحتفظ باسمه ويفوّض هنا، فأسلاك التقييم
توجد مرة واحدة بالضبط. الأجسام ذات التوبل
المختلف أو الصياغة العربية (``font_qa`` و
``gates_cue_cinema`` و``gates_delivery`` و
``gates_morph`` و``gates_sheet_sprite`` و
``gates_story``) تبقى منفصلة في وحداتها كما في
القلم. لا قدرة جديدة — إعادة تنظيم داخلية
بمخرجات مطابقة حرفيًا.
تدقيق gate-coverage (2026-12-11، مقابل شريحة
القلم run 108 ``gate coverage collapse`` حتى
``c5d8e1c``): أجسام ``*_coverage`` المُقَولبة
(مجموع/منفذ الضمانات وأسماؤها بترتيب الإعلان
ومراحل خط الإنتاج stage/status/note كما
أُعلنت) طُويت في :func:`gate_coverage` أدناه؛
كل بوابة تحتفظ باسمها وتوثيقها وبيانات مراحلها
وتفوّض هنا، فشكل التغطية يوجد مرة واحدة
بالضبط. الأجسام ذات المفاتيح المختلفة
(``gates_story``) أو البنية الخاصة
(``gates_delivery`` بجدول GUARANTEES/_NOT_DONE)
تبقى منفصلة في وحداتها كما في القلم. لا قدرة
جديدة — إعادة تنظيم داخلية بمخرجات مطابقة
حرفيًا.
تدقيق gate-findings/normalise (2026-12-11،
مقابل شريحة القلم run 114 ``gate findings/
normalise audit collapse`` حتى ``be92401``):
إغلاقات ``add`` المُقَولبة داخل دوال نتائج
البوابات (قاموس code/severity/message/hint/
guarantee يُلحق بقائمة النتائج) طُويت في
:func:`gate_finding_adder` بشكليها التاريخيين:
المطلوب الضمان (39 إغلاقًا) و``declared``
الافتراضي (46 إغلاقًا)، وأجسام ``_normalise``
المُقَولبة (رفض غير القاموس ثم مفاتيح معلنة
ثم kwargs البوابة ثم ذيل rendered/status/
accepted) طُويت في :func:`gate_normalise`
(37 جسمًا). كل بوابة تحتفظ باسمها ووسمها
ومفاتيحها وتفوّض هنا، فأسلاك النتائج
والتطبيع توجد مرة واحدة بالضبط. الإغلاقات
ذات البناة الخاصة (الأجسام العربية
``font_qa`` و``gates_cue_cinema`` و
``gates_sheet_sprite`` و``gates_story`` عبر
``_finding``) وأجسام التطبيع ذات الشكل
المختلف تبقى منفصلة في وحداتها كما في القلم.
لا قدرة جديدة — إعادة تنظيم داخلية بمخرجات
مطابقة حرفيًا (لقطة 122 دالة × 5 حالات قبل/
بعد الطيّ متطابقة).

تدقيق gate-accepted (2026-12-11، مقابل شريحة
القلم run 120 ``gate accepted audit collapse``
حتى ``a036fcd``؛ في القلم 65 مفوّضًا: 61 من
الحزمة و4 من قاموس فرعي، تنفيذ واحد): حلقات
تطبيع قائمة ``accepted`` داخل أجسام
``_normalise`` (كل إدخال يُختزل إلى
code/reason وغير القاموس إلى قيمتين فارغتين)
طُويت في :func:`gate_accepted_list` أدناه؛ كل
بوابة تحتفظ بمصدر قائمتها وتفوّض هنا، فشكل
الإعفاء المطبَّع يوجد مرة واحدة بالضبط.
الأجسام ذات الحراسة المختلفة (``keylib``
يقبل القائمة فقط) تحتفظ بحراستها عند موضع
الاستدعاء. لا قدرة جديدة — إعادة تنظيم
داخلية بمخرجات مطابقة حرفيًا (لقطة 42 وحدة ×
حالات accepted قبل/بعد الطيّ متطابقة).
تدقيق gate-bundle (2026-12-12، مقابل شريحة
القلم run 168 ``gate-bundle dispatch collapse``
حتى ``92eb27c``): في القلم طُويت 165 كتلة
إرسال مكررة في ``check_storyboard`` إلى مساعد
واحد وجداول ``(name, bundle, check)``. الوردة
لا مجمّع ستوري بورد فيها أصلًا — كل بوابة وحدة
مستقلة — فنُقلت الدلالة نفسها مساعدًا مشتركًا
:func:`gate_bundle_findings` بشكل نتائج الوردة
القاموسي، فإرسال أي حزم بوابات اختيارية
مستقبلًا سطر جدول واحد لا كتلة منسوخة،
والبوابات ذات الشكل المختلف تبقى منفصلة كما
في القلم (15 كتلة مختلفة عنده). لا قدرة
جديدة — إعادة تنظيم داخلية بمخرجات مطابقة.

تدقيق check_report (2026-12-12، مقابل شريحة
القلم run 174 ``check_report forwarding
collapse`` حتى ``1087a0b``): في القلم كان
``check_report`` يعيد إعلان 210 وسيط بوابة
ويمرّرها يدويًا إلى ``check_storyboard``،
فطُوي إلى ربط ``*args/**kwargs`` ضد قائمة
وسائط الفحص نفسه مع نسخ ``__signature__``
وصياغة TypeError نفسها للمجهول والمكرر
والزائد. الوردة لا مجمّع ستوري بورد ولا
تمرير يدوي فيها أصلًا — كل بوابة وحدة
مستقلة وتقريرها يفوّض هنا — فنُقلت الدلالة
نفسها مساعدًا مشتركًا :func:`gate_forward`
يربط أي تقرير مستقبلي بتوقيع فحصه مرة
واحدة، فتُعلن البوابة الجديدة مرة وتصل
التقرير تلقائيًا. لا قدرة جديدة — إعادة
تنظيم داخلية بمخرجات مطابقة.

تدقيق run 180 (2026-12-12، مقابل شريحة القلم
``audit collapse 77 duplicate _num helpers into
_gate_num_finite_named`` حتى ``84744fd``): أجسام
``_num`` المطابقة (77 جسمًا؛ رقم JSON منتهٍ
كـfloat وbool/str/None/NaN/inf تُرفض برسالة
``%s must be a finite number``) طُويت في
:func:`gate_num_finite_named` أدناه، وكل وحدة
تحتفظ باسمها alias. الأجسام ذات الصياغة أو
الدلالة المختلفة (بادئة بوابة، قيم افتراضية،
حدود) بقيت منفصلة في وحداتها كما في القلم.
لا قدرة جديدة — إعادة تنظيم داخلية بمخرجات
مطابقة حرفيًا.

تدقيق gate-text factory (2026-12-12، مقابل
شريحة القلم run 186 ``gate-text factory
collapse`` حتى ``4bfd0b7``؛ في القلم 172 ربطًا):
أجسام ``*_text`` المفوّضة المتبقية (158 جسمًا؛
تعريف + توثيق + تفويض إلى :func:`gate_text`)
طُويت في المصنع :func:`gate_text_fn` أدناه؛ كل
بوابة تربط نوعها وفحصها مرة واحدة وتحتفظ
باسمها وتوثيقها حرفيًا (إنجليزي/عربي/بلا
توثيق) ووحدتها، فلا يبقى جسم مفوّض منسوخ.
النصوص ذات الشكل المختلف تبقى منفصلة في
وحداتها كما في القلم. لا قدرة جديدة — إعادة
تنظيم داخلية بمخرجات مطابقة حرفيًا (بصمة
158 دالة قبل/بعد الطيّ متطابقة).

تدقيق gate-report factory (2026-12-12، مقابل
شريحة القلم run 192 ``gate report factory``
حتى ``60d3efd``؛ في القلم 185 ربطًا): أجسام
``*_report`` المفوّضة المتبقية (167 جسمًا؛
تعريف + توثيق + تفويض إلى :func:`gate_report`)
طُويت في المصنع :func:`gate_report_fn` أدناه؛
كل بوابة تربط نوعها وفحصها مرة واحدة وتحتفظ
باسمها وتوثيقها حرفيًا (إنجليزي/عربي/بلا
توثيق) ووحدتها، ويُحلّ الفحص والنص بالاسم
وقت الاستدعاء كما كانت الأجسام تحلّهما
(النص يُعرَّف بعد التقرير في كل وحدة)، فلا
يبقى جسم مفوّض منسوخ. التقارير ذات الشكل
المختلف تبقى منفصلة في وحداتها كما في القلم.
لا قدرة جديدة — إعادة تنظيم داخلية بمخرجات
مطابقة حرفيًا (بصمة 167 دالة قبل/بعد الطيّ
متطابقة).

تدقيق gate-check factory (2026-12-12، مقابل
شريحة القلم run 198 ``audit198 gate check
factory`` حتى ``f66ef6c``): أجسام ``*_check``
المفوّضة المتبقية (169 جسمًا عبر وحدات
البوابات) طُويت في مصنع :func:`gate_check_fn`
أدناه؛ كل بوابة تربط نوعها وأداتها ومقيّمها
مرة واحدة وتحتفظ باسم فحصها وتوثيقه ووحدته
حرفيًا، والتغطية تُحلّ بالاسم في وحدة البوابة
وقت الاستدعاء كما حلّتها الأجسام الأصلية
(كل تغطية معرّفة بعد فحصها)، وصياغة
``not a/an <kind>_plan dict`` محفوظة. لا قدرة
جديدة — إعادة تنظيم داخلية بمخرجات مطابقة
حرفيًا (لقطة 169 فحصًا قبل/بعد الطيّ متطابقة).
"""

import hashlib as _hashlib
import json as _json
import math as _math
import sys as _sys


def gate_num_finite_named(value, what):
    """A finite JSON number as float; bool/str/
    None/NaN/inf refuse naming *what*."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    try:
        number = float(value)
    except OverflowError:
        # Huge int (pen bea5ab4): refuse like inf/nan
        # instead of leaking OverflowError.
        raise ValueError(
            "%s must be a finite number" % what)
    if not _math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def gate_sha(value):
    """A 64-hex sha256 string; upper-case hex accepted,
    only from a real str (audit210 fold: the identical
    ``_sha`` copies in barcut/motionstack/toonpose/
    shortpack/flipbook/sourcecarry are aliases now)."""
    return isinstance(value, str) and len(value) == 64 \
        and all(c in "0123456789abcdef"
                for c in value.lower())


def gate_hash(obj):
    """Canonical JSON sha256 with ``default=str`` so
    non-JSON values still hash (audit210 fold: the
    identical ``_hash`` copies in the same six gates
    plus twocut/clipgrid are aliases now; every
    measured hash is unchanged)."""
    return _hashlib.sha256(_json.dumps(
        obj, sort_keys=True, separators=(",", ":"),
        default=str).encode()).hexdigest()


def gate_report(check, text, plan):
    """Shared body of every gate ``*_report``: the
    check result plus per-code finding counts and
    the one-line text."""
    result = check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = text(plan)
    return result


def gate_report_fn(kind, check,
                   doc="Gate result + per-code "
                       "counts for one job."):
    """Factory for the templated gate ``*_report``
    wrappers: each gate binds its kind/check once
    and gets the shared check + per-code counts +
    text report, keeping its own name, docstring
    (``doc``; ``None`` for the gates that had
    none) and module, so no copied delegating
    body remains. Check and text resolve by name
    in the gate module at call time, exactly as
    the wrappers resolved them (every text is
    defined after its report)."""
    def report(plan):
        namespace = _sys.modules[
            check.__module__].__dict__
        try:
            resolved_check = namespace[kind + "_check"]
            resolved_text = namespace[kind + "_text"]
        except KeyError as exc:
            raise NameError(
                "name %r is not defined"
                % (exc.args[0],)) from None
        return gate_report(resolved_check,
                           resolved_text, plan)
    report.__name__ = kind + "_report"
    report.__qualname__ = kind + "_report"
    report.__doc__ = doc
    report.__module__ = check.__module__
    return report


def gate_text(kind, check, plan):
    """Shared body of the templated gate ``*_text``
    summaries: one header line naming errors/warnings
    and ``<kind>_ready``, then one line per finding."""
    result = check(plan)
    lines = ["%s: %d error(s), %d warning(s), "
             "%s_ready=%s — %s"
             % (kind, result["errors"],
                result["warnings"], kind,
                result[kind + "_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s" % (finding["code"],
                                  finding["message"]))
    return "\n".join(lines)


def gate_text_fn(kind, check,
                 doc="One-line summary + one line "
                     "per finding."):
    """Factory for the templated gate ``*_text``
    summaries: each gate binds its kind/check once
    and gets the shared one-line summary +
    per-finding lines, keeping its own name,
    docstring (``doc``; ``None`` for the gates
    that had none) and module, so no copied
    delegating body remains."""
    def text(plan):
        return gate_text(kind, check, plan)
    text.__name__ = kind + "_text"
    text.__qualname__ = kind + "_text"
    text.__doc__ = doc
    text.__module__ = check.__module__
    return text


def gate_plan(kind, normalise, evaluate, d,
              ready_prefix=None):
    """Shared body of the templated gate ``*_plan``
    builders: normalise the declaration, evaluate it,
    count error/warning findings, and stamp
    kind/findings/ok/waived/``<kind>_ready``/complete/
    ``<kind>_verified``/facts onto the normalised
    dict. ``ready_prefix`` defaults to ``kind`` (the
    vad gate's kind is ``vad_gate`` but its ready key
    is ``vad_ready``)."""
    prefix = ready_prefix or kind
    normalised = normalise(d)
    findings, waived, complete, verified, facts = \
        evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": kind, "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        prefix + "_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        prefix + "_verified": verified,
        "facts": facts})
    return normalised


def gate_check(kind, article, evaluate, coverage, plan,
               ready_prefix=None, plan_name=None):
    """Shared body of the templated gate ``*_check``
    validators: refuse a dict that is not a
    ``<kind>_plan`` (the article is passed in so each
    gate's exact ``not a/an <kind>_plan dict`` message
    survives), re-derive findings via the gate's
    evaluate, count error/warning findings, and stamp
    ok/waived/``<kind>_ready``/complete/
    ``<kind>_verified``/facts/coverage.
    ``ready_prefix``/``plan_name`` default to ``kind``
    (the vad gate's kind is ``vad_gate`` but its ready
    key is ``vad_ready`` and its plan is ``vad_plan``)."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != kind:
        raise ValueError("not %s %s_plan dict"
                         % (article, plan_name or kind))
    findings, waived, complete, verified, facts = \
        evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    prefix = ready_prefix or kind
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            prefix + "_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            prefix + "_verified": verified,
            "facts": facts,
            "coverage": coverage()}


def gate_check_fn(kind, article, evaluate, coverage,
                  doc=None, ready_prefix=None,
                  plan_name=None, name=None):
    """مصنع فحوص ``*_check`` المُقَولبة (تدقيق
    القلم 198): كل بوابة تربط نوعها/أداتها/
    مقيّمها مرة واحدة وتحصل على تحقق النتائج
    المُشتقة من جديد المشترك، محتفظة باسمها
    وتوثيقها ووحدتها. ``coverage`` اسم دالة
    التغطية في وحدة البوابة (أو الدالة نفسها)
    ويُحلّ بالاسم وقت الاستدعاء بالضبط كما
    حلّته الأجسام المفوّضة الأصلية، فترتيب
    التعريف حر. ``ready_prefix``/``plan_name``
    لبوابة vad وحدها."""
    def check(plan):
        cov = coverage
        if isinstance(cov, str):
            namespace = _sys.modules[
                evaluate.__module__].__dict__
            try:
                cov = namespace[cov]
            except KeyError as exc:
                raise NameError(
                    "name %r is not defined"
                    % (exc.args[0],)) from None
        return gate_check(kind, article, evaluate,
                          cov, plan,
                          ready_prefix=ready_prefix,
                          plan_name=plan_name)
    check.__name__ = name or (kind + "_check")
    check.__qualname__ = check.__name__
    check.__doc__ = doc
    check.__module__ = evaluate.__module__
    return check


def gate_apply_accepted(prefix, raw, accepted,
                        errors_first=False, wording=None):
    """Shared body of the templated gate
    ``*_apply_accepted`` waiver filters: a finding
    is waived only by its exact code plus a written
    reason, waived findings leave the final list,
    and a bad waiver is itself a
    ``<prefix>-accept-*`` error. The two historical
    shapes are kept exactly: the default keeps
    waived codes in accepted order and appends
    waiver errors after the remaining findings,
    while ``errors_first=True`` sorts the waived
    codes and puts waiver errors before the
    remaining findings, each with its own
    message/hint wording. ``wording`` (a 4-tuple of
    no-reason message/hint and unknown-code
    message/hint templates, each message taking the
    code via ``%r``) selects a legacy gate group's
    exact historical Arabic wording and its
    list-guard on ``accepted``; every legacy body
    delegates here so the waiver filter exists
    exactly once."""
    known = {f["code"] for f in raw}
    waived, extra = [], []
    if wording is not None:
        entries = accepted \
            if isinstance(accepted, list) else []
        for entry in entries:
            entry = entry if isinstance(entry, dict) \
                else {}
            code = entry.get("code")
            reason = str(entry.get("reason")
                         or "").strip()
            if not reason:
                extra.append({
                    "code": prefix
                    + "-accept-no-reason",
                    "severity": "error",
                    "message": wording[0] % (code,),
                    "hint": wording[1],
                    "guarantee": "accepted"})
            elif code not in known:
                extra.append({
                    "code": prefix
                    + "-accept-unknown-code",
                    "severity": "error",
                    "message": wording[2] % (code,),
                    "hint": wording[3],
                    "guarantee": "accepted"})
            elif code not in waived:
                waived.append(code)
        remaining = [f for f in raw
                     if f["code"] not in waived]
        return remaining + extra, waived
    for entry in accepted or []:
        if errors_first:
            if not isinstance(entry, dict) \
                    or not str(entry.get("reason")
                               or "").strip():
                extra.append({
                    "code": prefix + "-accept-no-reason",
                    "severity": "error",
                    "message": "accepted finding "
                               "without a reason",
                    "hint": "give a reason for every "
                            "waiver",
                    "guarantee": "accepted"})
                continue
            code = entry.get("code")
            if code not in known:
                extra.append({
                    "code": prefix
                    + "-accept-unknown-code",
                    "severity": "error",
                    "message": "accepted unknown "
                               "code %r" % (code,),
                    "hint": "waive only findings "
                            "that exist",
                    "guarantee": "accepted"})
                continue
            if code not in waived:
                waived.append(code)
            continue
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "")
                     or "").strip()
        if not reason:
            extra.append({
                "code": prefix + "-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted "
                           "with no reason" % (code,),
                "hint": "accept only with exact "
                        "code + reason",
                "guarantee": "accepted"})
        elif code not in known:
            extra.append({
                "code": prefix + "-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches "
                           "no finding" % (code,),
                "hint": "accept only a finding "
                        "actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    remaining = [f for f in raw
                 if f["code"] not in waived]
    if errors_first:
        return extra + remaining, sorted(waived)
    return remaining + extra, waived


def gate_evaluate(raw_findings, apply_accepted, d,
                  guard_dict=False):
    """Shared body of the templated gate
    ``*_evaluate`` functions: raw findings,
    complete/verified flags and facts come from
    the gate's own raw-findings function, the
    ``accepted`` waiver list is coerced to a list
    (anything else becomes no waivers), and the
    gate's own apply-accepted splits final from
    waived. Two historical shapes survive exactly:
    the default reads ``d.get("accepted")``
    directly, while ``guard_dict=True`` first
    coerces a non-dict ``d`` to no waivers. Each
    gate keeps its own name and delegates here, so
    callers passing the evaluate function object
    keep working; gates whose evaluate returns a
    different tuple keep their own bodies."""
    raw, complete, verified, facts = raw_findings(d)
    if guard_dict:
        accepted = d.get("accepted") \
            if isinstance(d, dict) else []
    else:
        accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def gate_coverage(guarantees, stages):
    """Shared body of the templated gate
    ``*_coverage`` functions: guarantees
    total/enforced with the guarantee names in
    declared order, plus the pipeline stages
    (stage/status/note) exactly as declared.
    Each gate keeps its own name, docstring and
    stage data and delegates here, so the
    coverage shape exists exactly once."""
    return {"total": len(guarantees),
            "enforced": len(guarantees),
            "guarantees": [g[0] for g in guarantees],
            "pipeline": [{"stage": stage,
                          "status": status,
                          "note": note}
                         for stage, status, note
                         in stages]}


def gate_finding_adder(findings):
    """Shared ``add`` closure of the gate findings
    functions: appends one finding dict
    (code/severity/message/hint/guarantee) to
    *findings*. This flavour requires the guarantee
    argument, exactly as the copied closures it
    replaces did."""
    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})
    return add


def gate_finding_adder_declared(findings):
    """gate_finding_adder with guarantee defaulting
    to "declared" — the other historical flavour
    of the copied ``add`` closures. The two
    flavours are not interchangeable: each findings
    function keeps the one it had."""
    base = gate_finding_adder(findings)

    def add(code, severity, message, hint,
            guarantee="declared"):
        base(code, severity, message, hint, guarantee)
    return add


def gate_normalise(d, label, keys, kwargs_fn):
    """Shared body of the templated gate
    ``_normalise`` functions: *d* must be a dict
    (else ValueError naming the bundle), the
    declared *keys* are picked verbatim, the
    gate's own kwargs dict is merged over them,
    and the rendered/status/accepted tail is
    appended last. Each gate keeps its name,
    label, keys and kwargs function."""
    if not isinstance(d, dict):
        raise ValueError(
            "%s bundle must be a dict" % label)
    out = {key: d.get(key) for key in keys}
    out.update(kwargs_fn(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def gate_accepted_list(raw):
    """Shared accepted-list normalisation of the
    gate ``_normalise`` bodies: every entry is
    reduced to its exact ``code``/``reason`` pair
    (a non-dict entry becomes two Nones, extra
    keys are dropped), preserving order and the
    historical iteration over any truthy raw
    value. Each gate keeps its own source
    expression (bundle or subdict) and delegates
    here, so the normalised waiver shape exists
    exactly once."""
    out = []
    for entry in raw or []:
        entry = entry if isinstance(entry, dict) else {}
        out.append({"code": entry.get("code"),
                    "reason": entry.get("reason")})
    return out


def gate_bundle_findings(findings, bundles):
    """Append findings from uniform opt-in gate
    bundles: *bundles* is a sequence of
    ``(name, bundle, check)`` triples in declared
    order, ``None`` bundles are skipped, and a
    present bundle must be a dict carrying a
    ``plan`` (else ValueError naming the gate).
    Each check finding becomes one storyboard
    finding dict verbatim in White Rose shape:
    ``rule`` is the gate name, ``message`` is
    ``"[code]: message"``, severity and hint pass
    through, and the time/node fields are the
    neutral 0.0/0.0/"" of a bundle-level finding.
    Returns *findings* (appended in place), so a
    new uniform gate is one table line."""
    for name, bundle, check in bundles:
        if bundle is None:
            continue
        if not isinstance(bundle, dict) \
                or "plan" not in bundle:
            raise ValueError(
                "%s must be a dict with a plan" % name)
        for finding in check(bundle["plan"])["findings"]:
            findings.append({
                "rule": name,
                "code": finding["code"],
                "severity": finding["severity"],
                "start_s": 0.0, "end_s": 0.0,
                "node": "",
                "message": "[%s]: %s"
                           % (finding["code"],
                              finding["message"]),
                "hint": finding["hint"]})
    return findings


def gate_forward(check, target, name=None):
    """Report wrapper bound to *check*'s own
    parameter list: the returned callable takes
    ``*args/**kwargs``, binds them against
    ``inspect.signature(check)`` (same names,
    defaults and positional order), and calls
    *target* with the bound arguments, so a new
    gate kwarg is declared once on the check and
    reaches the report automatically instead of
    being re-declared and forwarded by hand.
    ``__signature__`` is copied from *check*, and
    unknown, duplicate, missing or too-many
    arguments raise TypeError worded exactly as
    calling *check* itself would word them
    (*name* overrides the name in that wording
    when the public report name differs)."""
    import functools
    import inspect
    signature = inspect.signature(check)

    @functools.wraps(target)
    def forward(*args, **kwargs):
        try:
            bound = signature.bind(*args, **kwargs)
        except TypeError as exc:
            message = str(exc)
            if message.startswith("multiple values"):
                message = "got " + message
            if message.startswith("too many positional"):
                positional = [param for param in
                              signature.parameters.values()
                              if param.kind in (
                                  param.POSITIONAL_ONLY,
                                  param.POSITIONAL_OR_KEYWORD)]
                required = [param for param in positional
                            if param.default is param.empty]
                if len(required) < len(positional):
                    takes = "from %d to %d" % (
                        len(required), len(positional))
                else:
                    takes = "%d" % len(positional)
                message = (
                    "takes %s positional argument%s "
                    "but %d %s given"
                    % (takes,
                       "" if len(positional) == 1 else "s",
                       len(args),
                       "was" if len(args) == 1 else "were"))
            if message.startswith(
                    "missing a required"):
                # inspect words this differently from
                # a native call; reword to match one.
                supplied = set(kwargs)
                positional = [param for param in
                              signature.parameters.values()
                              if param.kind in (
                                  param.POSITIONAL_ONLY,
                                  param.POSITIONAL_OR_KEYWORD)]
                supplied.update(
                    param.name
                    for param in positional[:len(args)])
                missing = [param for param in
                           signature.parameters.values()
                           if param.default is param.empty
                           and param.kind in (
                               param.POSITIONAL_ONLY,
                               param.POSITIONAL_OR_KEYWORD,
                               param.KEYWORD_ONLY)
                           and param.name not in supplied]
                keyword_only = [param for param in missing
                                if param.kind
                                is param.KEYWORD_ONLY]
                chosen = [param for param in missing
                          if param.kind
                          is not param.KEYWORD_ONLY] \
                    or keyword_only
                names = ["'%s'" % param.name
                         for param in chosen]
                if len(names) > 1:
                    listed = ", ".join(names[:-1]) \
                        + " and " + names[-1]
                else:
                    listed = names[0]
                message = (
                    "missing %d required %s argument%s: %s"
                    % (len(chosen),
                       "keyword-only"
                       if chosen is keyword_only
                       else "positional",
                       "s" if len(chosen) > 1 else "",
                       listed))
            raise TypeError(
                "%s() %s"
                % (name or check.__qualname__, message)) \
                from None
        bound.apply_defaults()
        return target(*bound.args, **bound.kwargs)

    forward.__signature__ = signature
    return forward
