"""تقرير إنتاج HTML مستقل: ملف واحد بلا أصول خارجية.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
kosif-tool (المثبّت على 90099c5e — تصيير HTML لتقارير
الإنتاج؛ دراسة النموذج فقط، لا نسخ حرفي ولا استيراد):

المدخل: عنوان تقرير + قائمة لقطات + نتائج فحص جودة +
توقيتات + ملخص. كل لقطة قاموس ``{"name", "description",
"duration_s", "status"}`` (الاسم وحده إجباري)؛ كل نتيجة
فحص قاموس ``{"code", "severity", "message", "hint"}``
والشدة واحدة من ``error`` / ``warning`` / ``info``؛ كل
توقيت قاموس ``{"stage", "seconds"}`` بثوانٍ غير سالبة.

الخرج: ملف HTML واحد مستقل — CSS مضمّن في ``<style>``
فقط، بلا روابط شبكة ولا ``<link>`` ولا ``<script src>``
ولا ``<img>`` ولا أي أصل خارجي — فيه الأقسام: العنوان،
الملخص، جدول اللقطات، نتائج الفحص، التوقيتات. كل نص
يُدرَج يمر عبر ``html.escape`` فلا يكسر بنية الصفحة ولا
يحقن وسمًا؛ الأرقام تُنسَّق حتميًا (ثلاث خانات عشرية
للثواني) فالخرج نفسه للمدخل نفسه دائمًا، بلا طوابع زمنية
ولا عشوائية.

القيود: المكتبة القياسية فقط. التقرير عرضٌ للبيانات
المدخلة فقط — لا يقرأ ملفات ولا يتصل بشبكة ولا يولّد
وسائط ولا يخمّن قيمًا ناقصة: لقطة بلا مدة تظهر بلا مدة،
وقسم فارغ يظهر بصف «لا توجد بيانات» لا بسطر مخمّن.
النص العربي (بما فيه التشكيل) يُحفَظ كما هو.

طريقة القبول: ``python3 -m unittest tests.test_html_report``
— الأقسام كلها موجودة، وهروب نص فيه ``<`` و ``&`` صحيح،
ولا روابط خارجية في المخرج، وتقرير فارغ لا يكسر، وإعادة
التصيير للمدخل نفسه تعطي الهاش نفسه.
"""

import hashlib
import html as _html

HTML_REPORT_KIND = "white-rose-html-report/1"

_SEVERITIES = ("error", "warning", "info")


def _require_str(value, what):
    if not isinstance(value, str):
        raise ValueError("html_report: %s must be a string" % what)
    return value


def _require_number(value, what):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("html_report: %s must be a number" % what)
    return float(value)


def _check_shots(shots):
    if not isinstance(shots, list):
        raise ValueError("html_report: shots must be a list")
    out = []
    for i, shot in enumerate(shots):
        if not isinstance(shot, dict):
            raise ValueError("html_report: shot %d must be a dict" % i)
        name = _require_str(shot.get("name"), "shot %d name" % i)
        if not name:
            raise ValueError("html_report: shot %d needs a name" % i)
        duration = shot.get("duration_s")
        if duration is not None:
            duration = _require_number(duration,
                                       "shot %d duration_s" % i)
            if duration < 0:
                raise ValueError("html_report: shot %d duration_s "
                                 "must not be negative" % i)
        status = shot.get("status")
        if status is not None:
            _require_str(status, "shot %d status" % i)
        description = shot.get("description")
        if description is not None:
            _require_str(description, "shot %d description" % i)
        out.append({"name": name,
                    "description": description or "",
                    "duration_s": duration,
                    "status": status or ""})
    return out


def _check_findings(findings):
    if not isinstance(findings, list):
        raise ValueError("html_report: findings must be a list")
    out = []
    for i, finding in enumerate(findings):
        if not isinstance(finding, dict):
            raise ValueError("html_report: finding %d must be a dict"
                             % i)
        code = _require_str(finding.get("code"),
                            "finding %d code" % i)
        if not code:
            raise ValueError("html_report: finding %d needs a code"
                             % i)
        severity = finding.get("severity")
        if severity not in _SEVERITIES:
            raise ValueError("html_report: finding %d severity must "
                             "be one of error/warning/info" % i)
        message = _require_str(finding.get("message"),
                               "finding %d message" % i)
        hint = finding.get("hint")
        if hint is not None:
            _require_str(hint, "finding %d hint" % i)
        out.append({"code": code, "severity": severity,
                    "message": message, "hint": hint or ""})
    return out


def _check_timings(timings):
    if not isinstance(timings, list):
        raise ValueError("html_report: timings must be a list")
    out = []
    for i, timing in enumerate(timings):
        if not isinstance(timing, dict):
            raise ValueError("html_report: timing %d must be a dict"
                             % i)
        stage = _require_str(timing.get("stage"),
                             "timing %d stage" % i)
        if not stage:
            raise ValueError("html_report: timing %d needs a stage"
                             % i)
        seconds = _require_number(timing.get("seconds"),
                                  "timing %d seconds" % i)
        if seconds < 0:
            raise ValueError("html_report: timing %d seconds must "
                             "not be negative" % i)
        out.append({"stage": stage, "seconds": seconds})
    return out


def html_report_plan(title, shots=None, findings=None, timings=None,
                     summary=""):
    """ابنِ خطة تقرير من المدخلات الخام (قواميس نظيفة جاهزة).

    العنوان إجباري غير فارغ؛ اللقطات والنتائج والتوقيتات
    قوائم (فارغة إن لم تُعطَ)؛ الملخص نص (فارغ إن لم يُعطَ).
    مدخل بلا عنوان، أو لقطة بلا اسم، أو مدة/توقيت سالب، أو
    شدة فحص غير معروفة: ``ValueError``.
    """
    title = _require_str(title, "title")
    if not title:
        raise ValueError("html_report: title must not be empty")
    if summary is None:
        summary = ""
    summary = _require_str(summary, "summary")
    shots = _check_shots([] if shots is None else shots)
    findings = _check_findings([] if findings is None else findings)
    timings = _check_timings([] if timings is None else timings)
    total = sum(t["seconds"] for t in timings)
    return {"kind": HTML_REPORT_KIND, "title": title,
            "summary": summary, "shots": shots,
            "findings": findings, "timings": timings,
            "shot_count": len(shots),
            "finding_count": len(findings),
            "timing_count": len(timings),
            "total_seconds": round(total, 3)}


def _require_plan(plan):
    if (not isinstance(plan, dict)
            or plan.get("kind") != HTML_REPORT_KIND
            or "title" not in plan or "shots" not in plan
            or "findings" not in plan or "timings" not in plan):
        raise ValueError("not an html_report_plan dict")


def html_report_check(plan):
    """افحص خطة التقرير؛ الأخطاء تمنع التسليم.

    كل نتيجة فحص بشدة ``error`` خطأ يمنع التسليم؛ التحذيرات
    تُعَدّ ولا تمنع؛ خطة بلا لقطات تحذير ``empty-shots`` لأن
    التقرير بلا لقطات تقرير فارغ لا إنتاج موثّق.
    """
    _require_plan(plan)
    findings = list(plan["findings"])
    if not plan["shots"]:
        findings.append({"code": "empty-shots",
                         "severity": "warning",
                         "message": "no shots in this report",
                         "hint": "add at least one shot or confirm "
                                 "the report is intentionally empty"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def _esc(text):
    return _html.escape(text, quote=True)


def _fmt_seconds(seconds):
    return "%.3f" % seconds


def render_html(plan):
    """صيّر خطة التقرير إلى HTML واحد مستقل وحتمي.

    كل نص يُهرَب؛ لا روابط ولا أصول خارجية؛ الأقسام
    بالترتيب: العنوان، الملخص، جدول اللقطات، نتائج الفحص،
    التوقيتات. قسم فارغ يظهر بصف «لا توجد بيانات».
    """
    _require_plan(plan)
    check = html_report_check(plan)
    status = ("يُسلَّم" if check["ok"]
              else "%d خطأ — ممنوع التسليم" % check["errors"])
    parts = []
    parts.append("<!DOCTYPE html>")
    parts.append('<html lang="ar" dir="rtl">')
    parts.append("<head>")
    parts.append('<meta charset="utf-8">')
    parts.append("<title>%s</title>" % _esc(plan["title"]))
    parts.append("<style>")
    parts.append("body{font-family:sans-serif;margin:2em;"
                 "line-height:1.6;color:#111}")
    parts.append("h1{font-size:1.6em}h2{font-size:1.2em;"
                 "margin-top:1.5em;border-bottom:1px solid #999}")
    parts.append("table{border-collapse:collapse;width:100%}")
    parts.append("th,td{border:1px solid #999;padding:.4em;"
                 "text-align:right}")
    parts.append("th{background:#eee}")
    parts.append(".error{color:#a00}.warning{color:#a60}")
    parts.append(".info{color:#060}")
    parts.append("</style>")
    parts.append("</head>")
    parts.append("<body>")
    parts.append("<section id=\"title\">")
    parts.append("<h1>%s</h1>" % _esc(plan["title"]))
    parts.append("<p>الحالة: %s</p>" % _esc(status))
    parts.append("</section>")
    parts.append("<section id=\"summary\">")
    parts.append("<h2>الملخص</h2>")
    if plan["summary"]:
        parts.append("<p>%s</p>" % _esc(plan["summary"]))
    else:
        parts.append("<p>لا توجد بيانات</p>")
    parts.append("</section>")
    parts.append("<section id=\"shots\">")
    parts.append("<h2>جدول اللقطات</h2>")
    if plan["shots"]:
        parts.append("<table>")
        parts.append("<thead><tr><th>اللقطة</th><th>الوصف</th>"
                     "<th>المدة (ث)</th><th>الحالة</th></tr></thead>")
        parts.append("<tbody>")
        for shot in plan["shots"]:
            duration = (_fmt_seconds(shot["duration_s"])
                        if shot["duration_s"] is not None else "—")
            parts.append("<tr><td>%s</td><td>%s</td><td>%s</td>"
                         "<td>%s</td></tr>"
                         % (_esc(shot["name"]),
                            _esc(shot["description"]), duration,
                            _esc(shot["status"])))
        parts.append("</tbody></table>")
    else:
        parts.append("<p>لا توجد بيانات</p>")
    parts.append("</section>")
    parts.append("<section id=\"findings\">")
    parts.append("<h2>نتائج الفحص</h2>")
    if check["findings"]:
        parts.append("<table>")
        parts.append("<thead><tr><th>الرمز</th><th>الشدة</th>"
                     "<th>النتيجة</th><th>التلميح</th></tr></thead>")
        parts.append("<tbody>")
        for finding in check["findings"]:
            parts.append("<tr><td>%s</td>"
                         "<td class=\"%s\">%s</td><td>%s</td><td>%s</td>"
                         "</tr>"
                         % (_esc(finding["code"]),
                            _esc(finding["severity"]),
                            _esc(finding["severity"]),
                            _esc(finding["message"]),
                            _esc(finding["hint"])))
        parts.append("</tbody></table>")
    else:
        parts.append("<p>لا توجد بيانات</p>")
    parts.append("</section>")
    parts.append("<section id=\"timings\">")
    parts.append("<h2>التوقيتات</h2>")
    if plan["timings"]:
        parts.append("<table>")
        parts.append("<thead><tr><th>المرحلة</th>"
                     "<th>الثواني</th></tr></thead>")
        parts.append("<tbody>")
        for timing in plan["timings"]:
            parts.append("<tr><td>%s</td><td>%s</td></tr>"
                         % (_esc(timing["stage"]),
                            _fmt_seconds(timing["seconds"])))
        parts.append("<tr><td>الإجمالي</td><td>%s</td></tr>"
                     % _fmt_seconds(plan["total_seconds"]))
        parts.append("</tbody></table>")
    else:
        parts.append("<p>لا توجد بيانات</p>")
    parts.append("</section>")
    parts.append("</body>")
    parts.append("</html>")
    return "\n".join(parts) + "\n"


def html_report_report(plan):
    """تقرير الخطة: أعداد + فحص + HTML + هاشه، جاهز لـ JSON."""
    _require_plan(plan)
    check = html_report_check(plan)
    rendered = render_html(plan)
    return {"capability": "edit.html_report",
            "kind": HTML_REPORT_KIND,
            "title": plan["title"],
            "summary": plan["summary"],
            "shot_count": plan["shot_count"],
            "finding_count": len(check["findings"]),
            "timing_count": plan["timing_count"],
            "total_seconds": plan["total_seconds"],
            "errors": check["errors"],
            "warnings": check["warnings"],
            "ok": check["ok"], "findings": check["findings"],
            "html": rendered,
            "html_sha256": hashlib.sha256(
                rendered.encode("utf-8")).hexdigest(),
            "html_chars": len(rendered),
            "text": html_report_text(plan)}


def html_report_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = html_report_check(plan)
    status = ("يُسلَّم" if check["ok"]
              else "%d خطأ — ممنوع التسليم" % check["errors"])
    lines = ["تقرير HTML «%s»: %d لقطة، %d نتيجة فحص "
             "(%d خطأ، %d تحذير)، %d توقيت، إجمالي %s ث — %s"
             % (plan["title"], plan["shot_count"],
                len(check["findings"]), check["errors"],
                check["warnings"], plan["timing_count"],
                _fmt_seconds(plan["total_seconds"]), status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _html_report_handler(payload):
    if not isinstance(payload, dict) or "title" not in payload:
        raise ValueError("html_report needs {'title': ..., "
                         "'shots': [...], 'findings': [...], "
                         "'timings': [...], 'summary': ...}")
    plan = html_report_plan(
        payload["title"], shots=payload.get("shots"),
        findings=payload.get("findings"),
        timings=payload.get("timings"),
        summary=payload.get("summary", ""))
    return html_report_report(plan)


HANDLERS = {"edit.html_report": _html_report_handler}
INFO = {
    "edit.html_report": ("ولّد تقرير إنتاج HTML مستقلًا بلا أصول "
                         "خارجية — عنوان وملخص ولقطات وفحص "
                         "وتوقيتات", "title"),
}
