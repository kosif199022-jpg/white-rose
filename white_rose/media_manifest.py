"""بيان وسائط نسخ الإنتاج مع تحقق بالهاش والحجم.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
kosif-tool (kosif199022-jpg/kosif-tool @ 90099c5e — فحص وسائط
نسخ الإنتاج: بيان ملفات بهاش sha256 وتحقق منه؛ نموذج فقط،
لا نسخ حرفي ولا استيراد):

* المدخل: قايمة صريحة من الملفات، كل ملف ``{path, role,
  sha256, size}`` — المسار (نسبي لمجلد أساس أو مطلق)، الدور
  (مثل ``video`` أو ``audio`` أو ``caption``)، الهاش المتوقع
  (64 خانة ست عشرية)، والحجم المتوقع بالبايت.
* البيان (manifest): يُبنى من القايمة كما هي، بلا مسح قرص
  وبلا تخمين — ملف غير مذكور في القايمة لا يدخل البيان أبدًا.
* التحقق: يقرأ كل ملف مذكور من القرص ويقارن الهاش الفعلي
  (sha256 على دفعات 64 KiB) والحجم الفعلي بالمتوقع؛ المفقود
  والمتغير خطأ يمنع التسليم، والزائد (ملف حاضر في قايمة
  ``present`` الصريحة وليس في البيان) تحذير للمراجعة.

القيود: القايمة صريحة فقط — لا مسح لمجلد كامل ولا بحث
تلقائي عن ملفات؛ ``present`` إن وُجدت قايمة يسلّمها المتصل
صريحة، لا نتيجة مسح. الهاش المشوَّه في المدخل يُرفَض
(``ValueError``) قبل بناء البيان؛ الهاش السليم الصيغة
المختلف عن الملف يُكتشَف في التحقق كملف متغير. المسارات
المكررة (بعد التطبيع) تُرفَض. المكتبة القياسية فقط.

طريقة القبول: بيان سليم يتحقق (``ok``)، ملف متغير يُكتشَف،
ملف مفقود يُكتشَف، هاش خاطئ في المدخل يُرفَض — كلها
اختبارات في ``tests/test_media_manifest.py``، وملف الإثبات
``examples/media_manifest_demo.json`` حتمي (إعادة توليده
تعطي الهاش نفسه).
"""

import hashlib
import os

MANIFEST_KIND = "white-rose-media-manifest/1"

_CHUNK = 65536  # قراءة الهاش على دفعات 64 KiB

_FINDING_CODES = ("missing-file", "changed-file", "extra-file")


def _norm_path(path):
    """طَبِّع مسارًا للمقارنة: فواصل موحدة وبدون ``./`` زائدة."""
    return os.path.normpath(path.replace("\\", "/"))


def _check_sha256(value, where):
    """تحقق من هاش مدخل: 64 خانة ست عشرية؛ يعيد الصيغة الصغرى."""
    if not isinstance(value, str):
        raise ValueError("media_manifest: %s sha256 must be a string"
                         % where)
    lowered = value.lower()
    if (len(lowered) != 64
            or any(c not in "0123456789abcdef" for c in lowered)):
        raise ValueError("media_manifest: %s sha256 must be 64 hex "
                         "digits, got %r" % (where, value))
    return lowered


def _check_entry(entry, index):
    """تحقق من مدخل واحد؛ يعيد نسخة مطبَّعة ``{path, role,
    sha256, size}``."""
    where = "entry %d" % index
    if not isinstance(entry, dict):
        raise ValueError("media_manifest: %s must be a dict" % where)
    path = entry.get("path")
    if not isinstance(path, str) or not path or "\x00" in path:
        raise ValueError("media_manifest: %s path must be a "
                         "non-empty string" % where)
    role = entry.get("role")
    if not isinstance(role, str) or not role.strip():
        raise ValueError("media_manifest: %s role must be a "
                         "non-empty string" % where)
    if "sha256" not in entry:
        raise ValueError("media_manifest: %s is missing sha256"
                         % where)
    if "size" not in entry:
        raise ValueError("media_manifest: %s is missing size" % where)
    size = entry["size"]
    if isinstance(size, bool) or not isinstance(size, int) or size < 0:
        raise ValueError("media_manifest: %s size must be a "
                         "non-negative integer" % where)
    return {"path": path, "role": role,
            "sha256": _check_sha256(entry["sha256"], where),
            "size": size}


def _check_base_dir(base_dir):
    if base_dir is not None and (not isinstance(base_dir, str)
                                 or not base_dir):
        raise ValueError("media_manifest: base_dir must be a "
                         "non-empty string or None")
    return base_dir


def _resolve(plan, path, base_dir):
    """المسار الفعلي على القرص: مطلق كما هو، ونسبي تحت الأساس."""
    base = base_dir if base_dir is not None else plan.get("base_dir")
    if os.path.isabs(path):
        return path
    if base:
        return os.path.join(base, path)
    return path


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


def media_manifest_plan(entries, base_dir=None):
    """ابنِ بيانًا من قايمة ملفات صريحة.

    ``entries`` قائمة ``{path, role, sha256, size}``؛ ``base_dir``
    مجلد الأساس للمسارات النسبية (يُحفَظ في الخطة كما ورد أو
    ``None``). قايمة فارغة، أو مدخل ناقص، أو هاش مشوَّه، أو
    حجم سالب/غير عدد، أو مسار مكرر: ``ValueError``. لا يقرأ
    القرص هنا — البيان يُبنى من القايمة فقط.
    """
    _check_base_dir(base_dir)
    if not isinstance(entries, list) or not entries:
        raise ValueError("media_manifest: entries must be a "
                         "non-empty list")
    files = []
    seen = set()
    for index, entry in enumerate(entries):
        checked = _check_entry(entry, index)
        key = _norm_path(checked["path"])
        if key in seen:
            raise ValueError("media_manifest: duplicate path %r"
                             % checked["path"])
        seen.add(key)
        files.append(checked)
    return {"kind": MANIFEST_KIND, "files": files,
            "file_count": len(files),
            "total_size": sum(f["size"] for f in files),
            "base_dir": base_dir}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != MANIFEST_KIND
            or "files" not in plan):
        raise ValueError("not a media_manifest_plan dict")


def media_manifest_verify(plan, base_dir=None, present=None):
    """تحقق من بيان بقراءة ملفاته من القرص ومقارنة الهاش والحجم.

    ``base_dir`` يغلّب أساس الخطة؛ ``present`` قايمة صريحة
    بمسارات حاضرة فعلًا (يسلّمها المتصل — لا مسح قرص هنا).
    كل ملف: ``ok`` أو ``missing`` (غير موجود أو ليس ملفًا
    عاديًا) أو ``changed`` (هاش و/أو حجم مختلفان). ``extra``:
    مسارات في ``present`` ليست في البيان. بلا ``present``
    تكون ``extra`` فارغة — لا يُخمَّن الزائد.
    """
    _require_plan(plan)
    _check_base_dir(base_dir)
    if present is not None and (not isinstance(present, list)
                                or any(not isinstance(p, str)
                                       or not p for p in present)):
        raise ValueError("media_manifest: present must be a list of "
                         "non-empty path strings or None")
    known = {_norm_path(f["path"]) for f in plan["files"]}
    results = []
    missing = []
    changed = []
    for entry in plan["files"]:
        disk = _resolve(plan, entry["path"], base_dir)
        found = _file_sha256_size(disk)
        if found is None:
            results.append({"path": entry["path"], "role": entry["role"],
                            "expected_sha256": entry["sha256"],
                            "actual_sha256": None,
                            "expected_size": entry["size"],
                            "actual_size": None,
                            "status": "missing", "detail": "not-found"})
            missing.append(entry["path"])
            continue
        actual_hash, actual_size = found
        details = []
        if actual_size != entry["size"]:
            details.append("size-mismatch")
        if actual_hash != entry["sha256"]:
            details.append("hash-mismatch")
        if details:
            results.append({"path": entry["path"],
                            "role": entry["role"],
                            "expected_sha256": entry["sha256"],
                            "actual_sha256": actual_hash,
                            "expected_size": entry["size"],
                            "actual_size": actual_size,
                            "status": "changed",
                            "detail": "+".join(details)})
            changed.append(entry["path"])
        else:
            results.append({"path": entry["path"],
                            "role": entry["role"],
                            "expected_sha256": entry["sha256"],
                            "actual_sha256": actual_hash,
                            "expected_size": entry["size"],
                            "actual_size": actual_size,
                            "status": "ok", "detail": "match"})
    extra = []
    if present is not None:
        for path in present:
            if _norm_path(path) not in known:
                extra.append(path)
    ok_count = sum(1 for r in results if r["status"] == "ok")
    return {"kind": MANIFEST_KIND, "checked": len(results),
            "ok_count": ok_count, "missing": missing,
            "changed": changed, "extra": extra, "results": results,
            "ok": not missing and not changed}


def media_manifest_check(plan, verification=None):
    """افحص بيانًا وتحققًا؛ المفقود والمتغير خطأ يمنع التسليم،
    والزائد تحذير للمراجعة.

    بلا ``verification`` يفحص الخطة نفسها فقط (سليمة البنية
    بحكم ``media_manifest_plan`` فتعطي ``ok`` بلا ملاحظات).
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint, path=None):
        findings.append({"path": path, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    if verification is not None:
        if (not isinstance(verification, dict)
                or verification.get("kind") != MANIFEST_KIND
                or "results" not in verification):
            raise ValueError("not a media_manifest_verify dict")
        for result in verification["results"]:
            if result["status"] == "missing":
                add("missing-file", "error",
                    "file %r (%s) is missing from disk"
                    % (result["path"], result["role"]),
                    "restore the file or rebuild the manifest from "
                    "the production copy", result["path"])
            elif result["status"] == "changed":
                add("changed-file", "error",
                    "file %r (%s) changed: %s (expected size %d, "
                    "found %s)"
                    % (result["path"], result["role"],
                       result["detail"], result["expected_size"],
                       result["actual_size"]),
                    "replace it with the production copy or rebuild "
                    "the manifest if the change is approved",
                    result["path"])
        for path in verification.get("extra", []):
            add("extra-file", "warning",
                "file %r is present but not in the manifest"
                % path,
                "add it to the manifest if it belongs to the "
                "production copy, or remove it", path)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def media_manifest_report(plan, verification=None, base_dir=None,
                          present=None):
    """تقرير البيان: أعداد + نتائج تحقق + ملاحظات، جاهز لـ JSON.

    بلا ``verification`` يُشغَّل التحقق من القرص هنا (بأساس
    الخطة أو ``base_dir`` الممرَّر، وقايمة ``present`` إن وُجدت).
    """
    _require_plan(plan)
    if verification is None:
        verification = media_manifest_verify(plan, base_dir=base_dir,
                                             present=present)
    check = media_manifest_check(plan, verification)
    result = {"capability": "edit.media_manifest",
              "kind": MANIFEST_KIND,
              "file_count": plan["file_count"],
              "total_size": plan["total_size"],
              "files": plan["files"],
              "checked": verification["checked"],
              "ok_count": verification["ok_count"],
              "missing": verification["missing"],
              "changed": verification["changed"],
              "extra": verification["extra"],
              "results": verification["results"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"]}
    result["text"] = media_manifest_text(plan, verification)
    return result


def media_manifest_text(plan, verification=None):
    """سطور ملخصة: سطر للبيان وسطر لكل ملاحظة."""
    _require_plan(plan)
    if verification is None:
        verification = media_manifest_verify(plan)
    check = media_manifest_check(plan, verification)
    status = ("يُسلَّم" if check["ok"]
              else "%d خطأ — ممنوع التسليم" % check["errors"])
    lines = ["بيان وسائط: %d ملف (%d بايت)، %d سليم، %d مفقود، "
             "%d متغير، %d زائد — %s"
             % (plan["file_count"], plan["total_size"],
                verification["ok_count"], len(verification["missing"]),
                len(verification["changed"]),
                len(verification["extra"]), status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _media_manifest_handler(payload):
    if not isinstance(payload, dict) or "entries" not in payload:
        raise ValueError("media_manifest needs {'entries': [...]}")
    plan = media_manifest_plan(payload["entries"],
                               base_dir=payload.get("base_dir"))
    return media_manifest_report(plan,
                                 base_dir=payload.get("base_dir"),
                                 present=payload.get("present"))


HANDLERS = {"edit.media_manifest": _media_manifest_handler}
INFO = {
    "edit.media_manifest": ("بيان وسائط نسخ الإنتاج والتحقق منها "
                            "بالهاش والحجم من قايمة ملفات صريحة",
                            "entries, base_dir?, present?"),
}
