"""حزمة أدلة: بيان ملفات بهاش ومصدر ونطاق إذن، مع تحقق محلي.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذجين
(نموذج فقط، لا نسخ حرفي ولا استيراد):

* kosif199022-jpg/see @ 43ba3a9e — نموذج الدليل في
  ``packages/domain/src/audit-model.ts`` (``Evidence``: معرّف
  ومصدر وموثوقية) و``packages/evidence/src/evidence-finding-graph.ts``
  (عقدة دليل وروابطها بالملاحظات والإجراءات).
* elkosif0-cmd/cloude @ bf48dd26 — سجل الدليل في
  ``app/src/engine/fusion/audit/evidence-engine.ts``
  (``EvidenceRecord``: معرّف واسم وحجم وهاش sha256 وتاريخ
  استلام وحالة RECEIVED|REVIEWED|REJECTED، وهاش يُحسَب من
  المحتوى نفسه).

* البند: ``{path, sha256, size, source, scope}`` — المسار
  (نسبي لمجلد أساس أو مطلق)، الهاش المتوقع (64 خانة ست
  عشرية)، الحجم المتوقع بالبايت، المصدر (وسم منشأ صريح
  مثل ``repo:owner/name@sha`` أو ``local:scan`` — وسم فقط،
  لا يُثبَت هنا اتصالًا بالمصدر ولا يُقرأ منه شيء)، ونطاق
  الإذن (مجلد الأساس المسموح لهذا البند؛ المسار يجب أن
  يقع تحته، وغير ذلك يُرفَض).
* البيان (bundle): يُبنى من قايمة صريحة كما هي، بلا مسح
  قرص وبلا تخمين — ملف غير مذكور في القايمة لا يدخل
  البيان أبدًا.
* التحقق: يقرأ كل ملف مذكور من القرص ويقارن الهاش الفعلي
  (sha256 على دفعات 64 KiB) والحجم الفعلي بالمتوقع،
  ويعيد فحص نطاق الإذن؛ المفقود والمتغير والخارج عن
  النطاق خطأ يمنع التسليم.

القيود: القايمة صريحة فقط؛ الهاش المشوَّه في المدخل
يُرفَض (``ValueError``) قبل بناء البيان؛ المسارات
المكررة (بعد التطبيع) تُرفَض؛ مسار مطلق خارج نطاقه،
أو مسار نسبي يخرج من نطاقه بـ ``..``، يُرفَض في البناء
وفي التحقق معًا. البيان لا يثبت صحة المصدر نفسه ولا
محتوى الملف — يثبت فقط أن الملف الحاضر هو الملف
المذكور (هاش + حجم) وأنه داخل النطاق المسموح.
المكتبة القياسية فقط.

طريقة القبول: بيان سليم يتحقق (``ok``)، ملف متغير
يُكتشَف، ملف مفقود يُكتشَف، مسار خارج النطاق يُرفَض —
كلها اختبارات في ``tests/test_evidence_bundle.py``،
وملف الإثبات ``examples/evidence_bundle_demo.json``
حتمي (إعادة توليده تعطي الهاش نفسه).
"""

import hashlib
import os

EVIDENCE_BUNDLE_KIND = "white-rose-evidence-bundle/1"

_CHUNK = 65536  # قراءة الهاش على دفعات 64 KiB
_MAX_SOURCE_LEN = 200

_FINDING_CODES = ("missing-file", "changed-file", "out-of-scope")


def _norm_path(path):
    """طَبِّع مسارًا للمقارنة: فواصل موحدة وبدون ``./`` زائدة."""
    return os.path.normpath(path.replace("\\", "/"))


def _check_sha256(value, where):
    """تحقق من هاش مدخل: 64 خانة ست عشرية؛ يعيد الصيغة الصغرى."""
    if not isinstance(value, str):
        raise ValueError("evidence_bundle: %s sha256 must be a string"
                         % where)
    lowered = value.lower()
    if (len(lowered) != 64
            or any(c not in "0123456789abcdef" for c in lowered)):
        raise ValueError("evidence_bundle: %s sha256 must be 64 hex "
                         "digits, got %r" % (where, value))
    return lowered


def _check_label(value, field, where):
    """وسم نصي غير فارغ قابل للطباعة (مصدر أو نطاق)."""
    if (not isinstance(value, str) or not value.strip()
            or len(value) > _MAX_SOURCE_LEN
            or not value.isprintable()):
        raise ValueError("evidence_bundle: %s %s must be a "
                         "non-empty printable string of at most %d "
                         "characters" % (where, field, _MAX_SOURCE_LEN))
    return value.strip()


def _check_entry(entry, index):
    """تحقق من بند واحد؛ يعيد نسخة مطبَّعة."""
    where = "entry %d" % index
    if not isinstance(entry, dict):
        raise ValueError("evidence_bundle: %s must be a dict" % where)
    path = entry.get("path")
    if (not isinstance(path, str) or not path or "\x00" in path):
        raise ValueError("evidence_bundle: %s path must be a "
                         "non-empty string" % where)
    for field in ("sha256", "size", "source", "scope"):
        if field not in entry:
            raise ValueError("evidence_bundle: %s is missing %s"
                             % (where, field))
    size = entry["size"]
    if isinstance(size, bool) or not isinstance(size, int) or size < 0:
        raise ValueError("evidence_bundle: %s size must be a "
                         "non-negative integer" % where)
    return {"path": path,
            "sha256": _check_sha256(entry["sha256"], where),
            "size": size,
            "source": _check_label(entry["source"], "source", where),
            "scope": _check_label(entry["scope"], "scope", where)}


def _check_base_dir(base_dir):
    if base_dir is not None and (not isinstance(base_dir, str)
                                 or not base_dir):
        raise ValueError("evidence_bundle: base_dir must be a "
                         "non-empty string or None")
    return base_dir


def _abs_under(path, base_dir):
    """مسار مطلق: نسبي يُحل تحت الأساس، ومطلق كما هو."""
    if os.path.isabs(path):
        return os.path.normpath(path)
    if base_dir:
        return os.path.normpath(os.path.join(base_dir, path))
    return os.path.normpath(os.path.abspath(path))


def _inside(path_abs, scope_abs):
    """هل المسار المطلق داخل النطاق المطلق (أو مساوٍ له)؟"""
    try:
        return os.path.commonpath([path_abs, scope_abs]) == scope_abs
    except ValueError:
        return False


def _check_scope(entry, base_dir):
    """افرض نطاق الإذن: المسار المحلول يجب أن يقع تحت نطاقه.

    النطاق النسبي يُحل تحت مجلد الأساس (أو مجلد العمل إن
    غاب)؛ المسار النسبي يُحل تحت الأساس نفسه. خروج بـ ``..``
    أو مسار مطلق خارج النطاق: ``ValueError``.
    """
    disk = _abs_under(entry["path"], base_dir)
    scope = _abs_under(entry["scope"], base_dir)
    if not _inside(disk, scope):
        raise ValueError("evidence_bundle: path %r is outside its "
                         "scope %r" % (entry["path"], entry["scope"]))
    return disk, scope


def evidence_bundle_plan(entries, base_dir=None):
    """ابنِ حزمة أدلة من قايمة بنود صريحة.

    كل بند ``{path, sha256, size, source, scope}``؛
    ``base_dir`` مجلد الأساس للمسارات النسبية والنطاقات
    النسبية (يُحفَظ في الخطة كما ورد أو ``None``). قايمة
    فارغة، أو بند ناقص، أو هاش مشوَّه، أو حجم سالب/غير
    عدد، أو مصدر/نطاق فارغ، أو مسار مكرر، أو مسار خارج
    نطاقه: ``ValueError``. لا يقرأ القرص هنا — البيان
    يُبنى من القايمة فقط، وفرض النطاق حساب مسارات فقط.
    """
    _check_base_dir(base_dir)
    if not isinstance(entries, list) or not entries:
        raise ValueError("evidence_bundle: entries must be a "
                         "non-empty list")
    items = []
    seen = set()
    for index, entry in enumerate(entries):
        checked = _check_entry(entry, index)
        key = _norm_path(checked["path"])
        if key in seen:
            raise ValueError("evidence_bundle: duplicate path %r"
                             % checked["path"])
        seen.add(key)
        _check_scope(checked, base_dir)
        items.append(checked)
    return {"kind": EVIDENCE_BUNDLE_KIND, "items": items,
            "item_count": len(items),
            "total_size": sum(i["size"] for i in items),
            "base_dir": base_dir}


def _require_plan(plan):
    if (not isinstance(plan, dict)
            or plan.get("kind") != EVIDENCE_BUNDLE_KIND
            or "items" not in plan):
        raise ValueError("not an evidence_bundle_plan dict")


def _file_sha256_size(disk_path):
    """اقرأ ملفًا من القرص؛ يعيد (sha256, size) أو None إن لم
    يكن ملفًا عاديًا موجودًا."""
    try:
        if not os.path.isfile(disk_path):
            return None
    except (OSError, ValueError):
        return None
    digest = hashlib.sha256()
    total = 0
    with open(disk_path, "rb") as handle:
        while True:
            chunk = handle.read(_CHUNK)
            if not chunk:
                break
            digest.update(chunk)
            total += len(chunk)
    return digest.hexdigest(), total


def evidence_bundle_verify(plan, base_dir=None):
    """تحقق من حزمة بإعادة حساب هاشات ملفاتها من القرص.

    ``base_dir`` يغلّب أساس الخطة. كل بند: ``ok`` أو
    ``missing`` (غير موجود أو ليس ملفًا عاديًا) أو
    ``changed`` (هاش و/أو حجم مختلفان) أو ``out-of-scope``
    (المسار المحلول خارج نطاقه تحت هذا الأساس). يعيد
    فحص النطاق هنا لأن أساسًا مختلفًا قد يغيّر الحل.
    """
    _require_plan(plan)
    _check_base_dir(base_dir)
    base = base_dir if base_dir is not None else plan.get("base_dir")
    results = []
    missing = []
    changed = []
    out_of_scope = []
    for entry in plan["items"]:
        disk, scope = _abs_under(entry["path"], base), _abs_under(
            entry["scope"], base)
        result = {"path": entry["path"], "source": entry["source"],
                  "scope": entry["scope"],
                  "expected_sha256": entry["sha256"],
                  "actual_sha256": None,
                  "expected_size": entry["size"],
                  "actual_size": None}
        if not _inside(disk, scope):
            result["status"] = "out-of-scope"
            result["detail"] = "outside-scope"
            results.append(result)
            out_of_scope.append(entry["path"])
            continue
        found = _file_sha256_size(disk)
        if found is None:
            result["status"] = "missing"
            result["detail"] = "not-found"
            results.append(result)
            missing.append(entry["path"])
            continue
        actual_hash, actual_size = found
        result["actual_sha256"] = actual_hash
        result["actual_size"] = actual_size
        details = []
        if actual_size != entry["size"]:
            details.append("size-mismatch")
        if actual_hash != entry["sha256"]:
            details.append("hash-mismatch")
        if details:
            result["status"] = "changed"
            result["detail"] = "+".join(details)
            results.append(result)
            changed.append(entry["path"])
        else:
            result["status"] = "ok"
            result["detail"] = "match"
            results.append(result)
    ok_count = sum(1 for r in results if r["status"] == "ok")
    return {"kind": EVIDENCE_BUNDLE_KIND, "checked": len(results),
            "ok_count": ok_count, "missing": missing,
            "changed": changed, "out_of_scope": out_of_scope,
            "results": results,
            "ok": not missing and not changed and not out_of_scope}


def evidence_bundle_check(plan, verification=None):
    """افحص حزمة وتحققًا؛ المفقود والمتغير والخارج عن
    النطاق خطأ يمنع التسليم.

    بلا ``verification`` يفحص الخطة نفسها فقط (سليمة
    البنية بحكم ``evidence_bundle_plan`` فتعطي ``ok`` بلا
    ملاحظات).
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint, path=None):
        findings.append({"path": path, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    if verification is not None:
        if (not isinstance(verification, dict)
                or verification.get("kind") != EVIDENCE_BUNDLE_KIND
                or "results" not in verification):
            raise ValueError("not an evidence_bundle_verify dict")
        for result in verification["results"]:
            if result["status"] == "missing":
                add("missing-file", "error",
                    "file %r (source %s) is missing from disk"
                    % (result["path"], result["source"]),
                    "restore the file or rebuild the bundle from "
                    "the evidence copy", result["path"])
            elif result["status"] == "changed":
                add("changed-file", "error",
                    "file %r (source %s) changed: %s (expected "
                    "size %d, found %s)"
                    % (result["path"], result["source"],
                       result["detail"], result["expected_size"],
                       result["actual_size"]),
                    "replace it with the evidence copy or rebuild "
                    "the bundle if the change is approved",
                    result["path"])
            elif result["status"] == "out-of-scope":
                add("out-of-scope", "error",
                    "file %r is outside its permitted scope %r"
                    % (result["path"], result["scope"]),
                    "move the file under its scope or widen the "
                    "scope explicitly and rebuild the bundle",
                    result["path"])
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def evidence_bundle_report(plan, verification=None, base_dir=None):
    """تقرير الحزمة: أعداد + نتائج تحقق + ملاحظات، جاهز لـ JSON.

    بلا ``verification`` يُشغَّل التحقق من القرص هنا (بأساس
    الخطة أو ``base_dir`` الممرَّر).
    """
    _require_plan(plan)
    if verification is None:
        verification = evidence_bundle_verify(plan, base_dir=base_dir)
    check = evidence_bundle_check(plan, verification)
    result = {"capability": "audit.evidence_bundle",
              "kind": EVIDENCE_BUNDLE_KIND,
              "item_count": plan["item_count"],
              "total_size": plan["total_size"],
              "items": plan["items"],
              "checked": verification["checked"],
              "ok_count": verification["ok_count"],
              "missing": verification["missing"],
              "changed": verification["changed"],
              "out_of_scope": verification["out_of_scope"],
              "results": verification["results"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"]}
    result["text"] = evidence_bundle_text(plan, verification)
    return result


def evidence_bundle_text(plan, verification=None):
    """سطور ملخصة: سطر للحزمة وسطر لكل ملاحظة."""
    _require_plan(plan)
    if verification is None:
        verification = evidence_bundle_verify(plan)
    check = evidence_bundle_check(plan, verification)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["حزمة أدلة: %d بند (%d بايت)، %d سليم، %d مفقود، "
             "%d متغير، %d خارج النطاق — %s"
             % (plan["item_count"], plan["total_size"],
                verification["ok_count"], len(verification["missing"]),
                len(verification["changed"]),
                len(verification["out_of_scope"]), status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _evidence_bundle_handler(payload):
    if not isinstance(payload, dict) or "entries" not in payload:
        raise ValueError("evidence_bundle needs {'entries': [...]}")
    plan = evidence_bundle_plan(payload["entries"],
                                base_dir=payload.get("base_dir"))
    return evidence_bundle_report(plan,
                                  base_dir=payload.get("base_dir"))


HANDLERS = {"audit.evidence_bundle": _evidence_bundle_handler}
INFO = {
    "audit.evidence_bundle": ("حزمة أدلة: بيان ملفات بهاش sha256 "
                              "ومصدر ونطاق إذن، مع تحقق بإعادة "
                              "الحساب وفرض النطاق",
                              "entries, base_dir?"),
}
