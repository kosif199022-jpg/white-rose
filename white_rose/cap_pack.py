"""باني حزم قدرات: حزمة JSON موقوتة بإصدار تجمع قدرات وبيانها.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
حزمة مهارات في مستودع kosif199022-jpg/100-superskills
(المثبّت على af7a5dc3) — دراسة النموذج فقط، لا نسخ حرفي
ولا استيراد ولا أي كود من المستودع:

* النموذج المدروس: حزمة لها اسم وإصدار ووصف، وتضم قدرات
  كلٌّ منها بهوية ووصف ووحدة وسجل، وبيان (manifest) يثبّت
  كل قدرة بهاش.
* تنفيذ الوردة: لكل قدرة هاش sha256 محسوب من سجلها
  القانوني (JSON مرتب المفاتيح)، وللحزمة كلها هاش sha256
  محسوب من البيان كله؛ فأي تغيير في قدرة أو حذفها أو
  عدم اتساق إصدار يُكتشَف بإعادة الحساب عند التحقق.

المدخل: اسم حزمة + إصدار ``X.Y.Z`` + وصف الحزمة + قائمة
قدرات، كل قدرة ``{"id", "description", "module",
"record_hash"}`` حيث ``record_hash`` هو sha256 (‏64 حرفًا
سداسيًا عشريًا) لسجل القدرة الأصلي خارج الحزمة.

الخرج: حزمة JSON جاهزة — ``{"kind", "name", "version",
"description", "created_at", "capabilities", "manifest",
"pack_hash"}`` — حيث ``capabilities`` تحمل كل قدرة مع
هاشها المحسوب، و``manifest`` يربط كل ``id`` بهاشه وإصدار
الحزمة، و``pack_hash`` يثبّت البيان كله.

القيود:
* المكتبة القياسية فقط (hashlib, json, re, datetime).
* حزمة فارغة مرفوضة، ومعرّف قدرة مكرر مرفوض، وإصدار
  ليس ``X.Y.Z`` مرفوض، وهاش سجل ليس sha256 مرفوض.
* لا يُخمَّن أي هاش ولا يُستعاد سجل مفقود: القدرة
  المفقودة عند التحقق خطأ صريح، لا تُبنى من البيان.
* ``created_at`` إن لم يُعطَ يُؤخذ من الساعة الحالية
  (UTC)؛ للحتمية مرّر قيمة ثابتة صريحة.

طريقة القبول: ``python3 -m unittest tests.test_cap_pack``
— بناء حزمة سليمة تتحقق، وتغيير هاش قدرة يُكتشف،
وقدرة مفقودة تُكتشف، وإصدار غير متسق يُرفض، وحزمة
فارغة تُرفض؛ وملف ``examples/cap_pack_demo.json`` يُبنى
مرتين بهاش ملف ثابت.
"""

import hashlib
import json
import re
from datetime import datetime, timezone

CAP_PACK_KIND = "white-rose-cap-pack/1"

_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_CAP_ID_RE = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$")
_MODULE_RE = re.compile(r"^[a-z_][a-z0-9_]*$")

_FINDING_CODES = ("empty-pack", "duplicate-capability",
                  "bad-version", "bad-record-hash",
                  "missing-field", "hash-mismatch",
                  "pack-hash-mismatch", "version-mismatch",
                  "capability-missing", "record-hash-changed",
                  "capability-extra", "bad-pack")


def _canonical(obj):
    """JSON قانوني: مفاتيح مرتبة، بلا فراغات، UTF-8."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")


def _sha256(obj):
    """هاش sha256 السداسي العشري لتمثيل JSON القانوني."""
    return hashlib.sha256(_canonical(obj)).hexdigest()


def _capability_record(capability):
    """سجل القدرة القانوني الذي يُحسب منه هاشها.

    الحقول الأربعة فقط، وبترتيب قانوني ثابت؛ أي تغيير
    في أي حقل يغيّر الهاش.
    """
    return {"id": capability["id"],
            "description": capability["description"],
            "module": capability["module"],
            "record_hash": capability["record_hash"]}


def _capability_hash(capability):
    return _sha256(_capability_record(capability))


def _manifest_hash(manifest):
    return _sha256(manifest)


def _now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _validate_capability(capability, findings, where):
    """افحص قدرة واحدة؛ أخطاؤها تُضاف إلى ``findings``."""
    def add(code, message, hint):
        findings.append({"code": code, "severity": "error",
                         "message": message, "hint": hint,
                         "capability": where})
    if not isinstance(capability, dict):
        add("missing-field", "capability %s is not an object" % where,
            "give each capability as {id, description, module, "
            "record_hash}")
        return False
    ok = True
    for field in ("id", "description", "module", "record_hash"):
        if field not in capability:
            add("missing-field",
                "capability %s is missing field %r" % (where, field),
                "give every capability all four fields")
            ok = False
    if not ok:
        return False
    if (not isinstance(capability["id"], str)
            or not _CAP_ID_RE.match(capability["id"])):
        add("missing-field",
            "capability id %r is not a dotted lowercase id"
            % (capability["id"],),
            "use ids like think.cap_pack")
        ok = False
    if (not isinstance(capability["description"], str)
            or not capability["description"].strip()):
        add("missing-field",
            "capability %r has an empty description"
            % (capability.get("id"),),
            "give every capability a non-empty description")
        ok = False
    if (not isinstance(capability["module"], str)
            or not _MODULE_RE.match(capability["module"])):
        add("missing-field",
            "capability %r has a bad module name %r"
            % (capability.get("id"), capability.get("module")),
            "use a lowercase python module name")
        ok = False
    if (not isinstance(capability["record_hash"], str)
            or not _SHA256_RE.match(capability["record_hash"])):
        add("bad-record-hash",
            "capability %r has a record_hash that is not sha256 "
            "hex (%r)" % (capability.get("id"),
                          capability.get("record_hash")),
            "record_hash must be 64 lowercase hex chars")
        ok = False
    return ok


def cap_pack_plan(name, version, description, capabilities,
                  created_at=None):
    """ابنِ خطة حزمة قدرات من المدخل.

    الحزمة الفارغة أو المدخل الفاسد لا يرفع هنا — يُبنى
    كما هو وتكشف ``cap_pack_check`` أخطاءه؛ أما
    ``build_cap_pack`` فيرفع ``ValueError`` على أي خطأ.
    """
    if not isinstance(capabilities, list):
        raise ValueError("cap_pack: capabilities must be a list")
    caps = []
    manifest_entries = {}
    for cap in capabilities:
        if isinstance(cap, dict) and all(
                k in cap for k in
                ("id", "description", "module", "record_hash")):
            hashed = dict(cap)
            hashed["hash"] = _capability_hash(cap)
            caps.append(hashed)
            manifest_entries[cap["id"]] = hashed["hash"]
        else:
            caps.append(cap)
    manifest = {"version": version, "capabilities": manifest_entries}
    plan = {"kind": CAP_PACK_KIND,
            "name": name, "version": version,
            "description": description,
            "created_at": created_at or _now_iso(),
            "capabilities": caps, "manifest": manifest,
            "pack_hash": _manifest_hash(manifest),
            "capability_count": len(caps)}
    return plan


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != CAP_PACK_KIND
            or "capabilities" not in plan or "manifest" not in plan
            or "pack_hash" not in plan):
        raise ValueError("not a cap_pack_plan dict")


def cap_pack_check(plan):
    """افحص خطة حزمة قدرات؛ الأخطاء تمنع التسليم.

    حزمة فارغة خطأ، ومعرّف مكرر خطأ، وإصدار ليس
    ``X.Y.Z`` خطأ، وهاش سجل فاسد خطأ، وحقل ناقص خطأ،
    وهاش قدرة أو هاش حزمة لا يطابق إعادة الحساب خطأ،
    وإصدار البيان غير المتسق مع إصدار الحزمة خطأ.
    """
    _require_plan(plan)
    findings = []

    def add(code, message, hint, capability=None):
        findings.append({"code": code, "severity": "error",
                         "message": message, "hint": hint,
                         "capability": capability})

    if (not isinstance(plan.get("name"), str)
            or not plan["name"].strip()):
        add("missing-field", "pack has no name",
            "give the pack a non-empty name")
    if (not isinstance(plan.get("description"), str)
            or not plan["description"].strip()):
        add("missing-field", "pack has no description",
            "give the pack a non-empty description")
    if (not isinstance(plan.get("version"), str)
            or not _VERSION_RE.match(plan["version"])):
        add("bad-version",
            "pack version %r is not X.Y.Z"
            % (plan.get("version"),),
            "use a version like 0.1.0")
    caps = plan["capabilities"]
    if not caps:
        add("empty-pack", "pack has no capabilities",
            "a capability pack needs at least one capability")
    seen = set()
    for cap in caps:
        where = (cap.get("id") if isinstance(cap, dict) else "?")
        _validate_capability(cap, findings, where)
        if isinstance(cap, dict) and "id" in cap:
            if cap["id"] in seen:
                add("duplicate-capability",
                    "capability id %r appears twice" % cap["id"],
                    "give every capability a unique id", cap["id"])
            seen.add(cap["id"])
    manifest = plan["manifest"]
    if manifest.get("version") != plan.get("version"):
        add("version-mismatch",
            "manifest version %r does not match pack version %r"
            % (manifest.get("version"), plan.get("version")),
            "build the manifest from the same version as the pack")
    for cap in caps:
        if not isinstance(cap, dict):
            continue
        if not all(k in cap for k in
                   ("id", "description", "module", "record_hash",
                    "hash")):
            continue
        expected = _capability_hash(cap)
        if cap["hash"] != expected:
            add("hash-mismatch",
                "capability %r hash %s does not match its record "
                "(expected %s)" % (cap["id"], cap["hash"], expected),
                "rebuild the pack — a capability record changed "
                "after the pack was built", cap["id"])
        if manifest.get("capabilities", {}).get(cap["id"]) != cap["hash"]:
            add("hash-mismatch",
                "manifest hash for %r does not match the capability "
                "hash" % cap["id"],
                "rebuild the pack so the manifest matches",
                cap["id"])
    if plan.get("pack_hash") != _manifest_hash(manifest):
        add("pack-hash-mismatch",
            "pack_hash %s does not match the manifest "
            "(expected %s)" % (plan.get("pack_hash"),
                               _manifest_hash(manifest)),
            "rebuild the pack — the manifest changed after the "
            "pack was built")
    errors = len(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": 0, "findings": findings}


def cap_pack_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + الحزمة، جاهز لـ JSON."""
    _require_plan(plan)
    check = cap_pack_check(plan)
    result = {"capability": "think.cap_pack",
              "kind": CAP_PACK_KIND,
              "name": plan["name"], "version": plan["version"],
              "description": plan["description"],
              "created_at": plan["created_at"],
              "capability_count": plan["capability_count"],
              "pack_hash": plan["pack_hash"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "pack": {"kind": plan["kind"],
                       "name": plan["name"],
                       "version": plan["version"],
                       "description": plan["description"],
                       "created_at": plan["created_at"],
                       "capabilities": plan["capabilities"],
                       "manifest": plan["manifest"],
                       "pack_hash": plan["pack_hash"]}}
    result["text"] = cap_pack_text(plan)
    return result


def cap_pack_text(plan):
    """سطور ملخصة: سطر للحزمة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = cap_pack_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["حزمة %s %s: %d قدرة، هاش %s، %s"
             % (plan["name"], plan["version"],
                plan["capability_count"], plan["pack_hash"][:12],
                status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def build_cap_pack(name, version, description, capabilities,
                   created_at=None):
    """ابنِ حزمة قدرات جاهزة لـ JSON؛ مدخل فاسد يرفع ValueError.

    يعيد قاموس الحزمة نفسه (kind, name, version,
    description, created_at, capabilities, manifest,
    pack_hash) — بلا غلاف تقرير.
    """
    plan = cap_pack_plan(name, version, description, capabilities,
                         created_at=created_at)
    check = cap_pack_check(plan)
    if not check["ok"]:
        raise ValueError("cap_pack: invalid pack: %s"
                         % "; ".join(f["message"]
                                     for f in check["findings"]))
    return {"kind": plan["kind"], "name": plan["name"],
            "version": plan["version"],
            "description": plan["description"],
            "created_at": plan["created_at"],
            "capabilities": plan["capabilities"],
            "manifest": plan["manifest"],
            "pack_hash": plan["pack_hash"]}


def verify_cap_pack(pack, capabilities=None):
    """تحقق من حزمة قدرات بإعادة حساب الهاشات.

    بلا قائمة قدرات خارجية: يعيد حساب هاش كل قدرة من
    سجلها ويقارنه بهاشها وبهاش البيان، ويعيد حساب هاش
    الحزمة، ويفحص اتساق الإصدار بين الحزمة وبيانها.
    مع قائمة قدرات: يكشف أيضًا أي قدرة متوقَّعة مفقودة
    من الحزمة، وأي هاش سجل متغيّر عن المتوقَّع، وأي قدرة
    زائدة في الحزمة (تحذير).
    """
    if (not isinstance(pack, dict)
            or pack.get("kind") != CAP_PACK_KIND
            or "capabilities" not in pack
            or "manifest" not in pack
            or "pack_hash" not in pack):
        return {"ok": False, "errors": 1, "warnings": 0,
                "findings": [{"code": "bad-pack", "severity": "error",
                              "message": "not a cap_pack pack dict",
                              "hint": "verify a pack built by "
                              "build_cap_pack",
                              "capability": None}]}
    plan = {"kind": pack["kind"], "name": pack.get("name"),
            "version": pack.get("version"),
            "description": pack.get("description"),
            "created_at": pack.get("created_at"),
            "capabilities": pack["capabilities"],
            "manifest": pack["manifest"],
            "pack_hash": pack["pack_hash"],
            "capability_count": len(pack["capabilities"])}
    result = cap_pack_check(plan)
    if capabilities is not None:
        if not isinstance(capabilities, list):
            raise ValueError("verify_cap_pack: capabilities must be "
                             "a list")
        by_id = {}
        for cap in pack["capabilities"]:
            if isinstance(cap, dict) and "id" in cap:
                by_id[cap["id"]] = cap
        expected_ids = set()
        for cap in capabilities:
            if not isinstance(cap, dict) or "id" not in cap:
                continue
            expected_ids.add(cap["id"])
            stored = by_id.get(cap["id"])
            if stored is None:
                result["findings"].append(
                    {"code": "capability-missing", "severity": "error",
                     "message": "capability %r is missing from the "
                     "pack" % cap["id"],
                     "hint": "rebuild the pack with this capability "
                     "included",
                     "capability": cap["id"]})
                result["errors"] += 1
            elif ("record_hash" in cap
                    and stored.get("record_hash") != cap["record_hash"]):
                result["findings"].append(
                    {"code": "record-hash-changed",
                     "severity": "error",
                     "message": "capability %r record_hash changed "
                     "(pack %s, expected %s)"
                     % (cap["id"], stored.get("record_hash"),
                        cap["record_hash"]),
                     "hint": "the capability record changed after "
                     "the pack was built — rebuild the pack",
                     "capability": cap["id"]})
                result["errors"] += 1
        for stored_id in by_id:
            if stored_id not in expected_ids:
                result["findings"].append(
                    {"code": "capability-extra", "severity": "warning",
                     "message": "capability %r is in the pack but "
                     "not in the expected list" % stored_id,
                     "hint": "drop it from the pack or add it to the "
                     "expected list",
                     "capability": stored_id})
                result["warnings"] += 1
    result["ok"] = result["errors"] == 0
    return result


# ---------------------------------------------------------- ربط السجل

def _cap_pack_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("cap_pack needs a payload dict")
    for field in ("name", "version", "description", "capabilities"):
        if field not in payload:
            raise ValueError("cap_pack needs field %r" % field)
    plan = cap_pack_plan(payload["name"], payload["version"],
                         payload["description"],
                         payload["capabilities"],
                         created_at=payload.get("created_at"))
    return cap_pack_report(plan)


HANDLERS = {"think.cap_pack": _cap_pack_handler}
INFO = {
    "think.cap_pack": ("ابنِ حزمة قدرات موقوتة بإصدار ببيان هاشات "
                       "وتحقق منها", "name, version, description, "
                       "capabilities"),
}
