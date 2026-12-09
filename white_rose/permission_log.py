"""سجل صلاحيات ومراجعة — من منح ماذا ولمن ومتى، ونطاق الإذن.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذجين
(نموذج فقط، لا نسخ حرفي ولا استيراد):

* elkosif0-cmd/cloude @ bf48dd26 — ``ui/core/perm.js``
  (دور ← قدرة ← إجراء) و``ui/core/audit.js`` (سجل مراجعة).
* kosif199022-jpg/see @ 43ba3a9e —
  ``packages/security/src/audit-permission-policy.ts``
  (``AuditPermission``: ‏VIEW‏|‏EDIT‏|‏APPROVE‏، و``canPerform``
  حسب الدور).

* الإذن: ``{id, granter, grantee, permission, scope, granted_at,
  expires_at, status}`` — المانح والممنوح له والإذن
  ونطاقه (مقاطع مفصولة بـ ``/`` مثل ``media/read``) وتاريخ
  المنح وتاريخ الانتهاء (أو ``None`` بلا انتهاء) والحالة
  (``active`` أو ``revoked``).
* العمليات: ``grant`` (منح) و``revoke`` (إلغاء — بيد المانح
  فقط) و``check_permission`` (هل الإذن ساري لنطاق معين في
  وقت معين) و``audit_trail`` (سجل المراجعة) و``export_evidence``
  (تصدير تقرير يطابق بنية ``evidence_bundle``).
* سجل المراجعة append-only: كل مدخل ``{seq, action, by,
  grant_id, note, prev_hash, entry_hash}`` بهاش متسلسل
  (``entry_hash`` = ‏sha256‏ على JSON قانوني للمدخل مع
  هاش المدخل السابق)؛ لا حذف لإدخالات السجل أبدًا —
  الإلغاء مدخل جديد، والعبث بأي مدخل يكشفه
  ``verify_trail``.
* قواعد الفحص: إذن منتهي الصلاحية يُرفَض، وإذن ملغى
  يُرفَض، ونطاق أضيق لا يغطي نطاقًا أوسع (النطاق
  الممنوح يغطي نفسه وما تحته فقط)، وإذن لم يبدأ بعد
  يُرفَض.
* التصدير: كل إذن بند دليل ``{path, sha256, size, source,
  scope}`` — المسار ``<scope>/<id>.json`` تحت النطاق نفسه،
  والهاش ‏sha256‏ للتمثيل القانوني JSON للإذن، والمصدر
  ``permission-log:<granter>-><grantee>`` — فيُبنى البيان
  بـ ``evidence_bundle_plan`` ويُتحقَّق منه بالهاشات نفسها
  (بلا قراءة قرص)، فيطابق تقريره بنية
  ``evidence_bundle_report``.

الخطط غير قابلة للتغيير: كل عملية تعيد خطة جديدة،
والأصل لا يتغيّر. الأوقات نصوص ISO 8601 (بلا نطاق يُفترَض
UTC)؛ ``at`` بلا قيمة يعني الآن (UTC). المكتبة القياسية
فقط، والمخرجات حتمية عند تثبيت الأوقات.
"""

import copy
import hashlib
import json
from datetime import datetime, timezone

from . import evidence_bundle as _eb

PERMISSION_LOG_KIND = "white-rose-permission-log/1"

STATUSES = ("active", "revoked")
ACTIONS = ("grant", "revoke")
_GENESIS_HASH = "0" * 64
_MAX_NAME_LEN = 80
_MAX_SCOPE_LEN = 120

_REASONS = ("allowed", "no-grant", "revoked", "expired",
            "scope-not-covered", "not-yet-effective")


def _text(value, field, maximum=_MAX_NAME_LEN):
    """نص غير فارغ قابل للطباعة؛ وإلا ValueError."""
    if not isinstance(value, str):
        raise ValueError("permission_log: %s must be a string" % field)
    value = value.strip()
    if not 1 <= len(value) <= maximum or not value.isprintable():
        raise ValueError("permission_log: %s must be 1-%d printable "
                         "characters" % (field, maximum))
    return value


def _check_scope(scope):
    """نطاق: مقاطع مفصولة بـ ``/``، بلا مقطع فارغ ولا ``..``."""
    scope = _text(scope, "scope", _MAX_SCOPE_LEN)
    if (scope.startswith("/") or scope.endswith("/")
            or "//" in scope or "\\" in scope):
        raise ValueError("permission_log: bad scope %r" % scope)
    for segment in scope.split("/"):
        if not segment or segment in (".", ".."):
            raise ValueError("permission_log: bad scope %r" % scope)
    return scope


def _scope_covers(granted, requested):
    """هل النطاق الممنوح يغطي المطلوب (نفسه أو ما تحته)؟"""
    return (requested == granted
            or requested.startswith(granted + "/"))


def _parse_time(value, field):
    """حلّل وقت ISO 8601؛ بلا نطاق يُفترَض UTC."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("permission_log: %s must be an ISO 8601 "
                         "timestamp string" % field)
    try:
        parsed = datetime.fromisoformat(value.strip())
    except ValueError:
        raise ValueError("permission_log: %s is not a valid ISO 8601 "
                         "timestamp: %r" % (field, value))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _canonical(data):
    """JSON قانوني حتمي: مفاتيح مرتبة، بلا مسافات زائدة."""
    return json.dumps(data, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _entry_hash(seq, action, by, grant_id, note, prev_hash):
    """هاش مدخل سجل: sha256 على تمثيله القانوني مع سابقه."""
    payload = {"seq": seq, "action": action, "by": by,
               "grant_id": grant_id, "note": note,
               "prev_hash": prev_hash}
    return hashlib.sha256(_canonical(payload)).hexdigest()


def _norm_grant(raw, index):
    """طبّع إذنًا واحدًا؛ البنية الخاطئة ValueError."""
    where = "grant %d" % index
    if not isinstance(raw, dict):
        raise ValueError("permission_log: %s must be an object" % where)
    grant_id = raw.get("id")
    if grant_id is not None:
        grant_id = _text(grant_id, "id", 40)
    granted_at = _parse_time(raw.get("granted_at"), "granted_at")
    expires_at = raw.get("expires_at")
    if expires_at is not None:
        expires_at = _parse_time(expires_at, "expires_at")
        if expires_at <= granted_at:
            raise ValueError("permission_log: %s expires_at must be "
                             "after granted_at" % where)
    status = raw.get("status", "active")
    if status not in STATUSES:
        raise ValueError("permission_log: %s bad status %r"
                         % (where, status))
    return {"id": grant_id,
            "granter": _text(raw.get("granter"), "granter"),
            "grantee": _text(raw.get("grantee"), "grantee"),
            "permission": _text(raw.get("permission"), "permission"),
            "scope": _check_scope(raw.get("scope")),
            "granted_at": raw["granted_at"].strip()
            if isinstance(raw.get("granted_at"), str) else
            raw.get("granted_at"),
            "expires_at": (raw["expires_at"].strip()
                           if isinstance(raw.get("expires_at"), str)
                           else None),
            "status": status}


def _build_trail(grants):
    """سجل مراجعة من الإذونات: مدخل منح لكل إذن، بهاش متسلسل."""
    trail = []
    prev_hash = _GENESIS_HASH
    for index, grant in enumerate(grants):
        seq = index + 1
        entry_hash = _entry_hash(seq, "grant", grant["granter"],
                                 grant["id"], "", prev_hash)
        trail.append({"seq": seq, "action": "grant",
                      "by": grant["granter"], "grant_id": grant["id"],
                      "note": "", "prev_hash": prev_hash,
                      "entry_hash": entry_hash})
        prev_hash = entry_hash
    return trail


def _counts(grants):
    return {"grant_count": len(grants),
            "active": sum(1 for g in grants if g["status"] == "active"),
            "revoked": sum(1 for g in grants
                           if g["status"] == "revoked")}


def permission_log_plan(grants=None):
    """ابنِ خطة سجل صلاحيات من إذونات صريحة (أو فارغة).

    الخطة ``{kind, grants, trail, grant_count, active,
    revoked}``؛ معرّف مكرر أو إذن ناقص أو وقت مشوَّه أو
    نطاق سيئ يرفض. معرّف غائب يُسنَد ``perm-001`` وهكذا.
    السجل يُبنى من الإذونات (مدخل منح لكل إذن).
    """
    raw = [] if grants is None else grants
    if not isinstance(raw, list):
        raise ValueError("permission_log: grants must be a list")
    plan_grants = [_norm_grant(item, index)
                   for index, item in enumerate(raw)]
    seen = set()
    for index, grant in enumerate(plan_grants):
        if grant["id"] is None:
            grant["id"] = "perm-%03d" % (index + 1)
        if grant["id"] in seen:
            raise ValueError("permission_log: duplicate id %r"
                             % grant["id"])
        seen.add(grant["id"])
    plan = {"kind": PERMISSION_LOG_KIND, "grants": plan_grants,
            "trail": _build_trail(plan_grants)}
    plan.update(_counts(plan_grants))
    return plan


def _require_plan(plan):
    if (not isinstance(plan, dict)
            or plan.get("kind") != PERMISSION_LOG_KIND
            or "grants" not in plan or "trail" not in plan):
        raise ValueError("not a permission_log_plan dict")


def _find(plan, grant_id):
    _require_plan(plan)
    grant_id = _text(grant_id, "id", 40)
    for grant in plan["grants"]:
        if grant["id"] == grant_id:
            return grant
    raise ValueError("permission_log: unknown id %r" % grant_id)


def _next_id(plan):
    used = {g["id"] for g in plan["grants"]}
    number = len(plan["grants"]) + 1
    while "perm-%03d" % number in used:
        number += 1
    return "perm-%03d" % number


def _append_trail(plan, action, by, grant_id, note):
    """خطة جديدة بمدخل سجل إضافي؛ الأصل لا يتغيّر."""
    new = copy.deepcopy(plan)
    prev_hash = (new["trail"][-1]["entry_hash"] if new["trail"]
                 else _GENESIS_HASH)
    seq = len(new["trail"]) + 1
    entry_hash = _entry_hash(seq, action, by, grant_id,
                             (note or "").strip(), prev_hash)
    new["trail"].append({"seq": seq, "action": action, "by": by,
                         "grant_id": grant_id,
                         "note": (note or "").strip(),
                         "prev_hash": prev_hash,
                         "entry_hash": entry_hash})
    return new


def grant(plan, granter, grantee, permission, scope, granted_at,
          expires_at=None, note=None):
    """امنح إذنًا جديدًا؛ يعيد خطة جديدة بمدخل منح في السجل."""
    _require_plan(plan)
    granted = _parse_time(granted_at, "granted_at")
    if expires_at is not None:
        expires = _parse_time(expires_at, "expires_at")
        if expires <= granted:
            raise ValueError("permission_log: expires_at must be "
                             "after granted_at")
    new = copy.deepcopy(plan)
    record = {"id": _next_id(new),
              "granter": _text(granter, "granter"),
              "grantee": _text(grantee, "grantee"),
              "permission": _text(permission, "permission"),
              "scope": _check_scope(scope),
              "granted_at": granted_at.strip(),
              "expires_at": (expires_at.strip()
                             if isinstance(expires_at, str) else None),
              "status": "active"}
    new["grants"].append(record)
    new = _append_trail(new, "grant", record["granter"], record["id"],
                        note)
    new.update(_counts(new["grants"]))
    return new


def revoke(plan, grant_id, by, note=None):
    """ألغِ إذنًا؛ بيد المانح فقط، ومدخل إلغاء جديد في السجل.

    الإذن الملغى يبقى في الخطة بحالة ``revoked`` — لا حذف
    أبدًا. إذن ملغى أصلًا أو غير موجود يرفض.
    """
    record = _find(plan, grant_id)
    by = _text(by, "by")
    if record["status"] == "revoked":
        raise ValueError("permission_log: %r is already revoked"
                         % grant_id)
    if by != record["granter"]:
        raise ValueError("permission_log: only the granter %r may "
                         "revoke %r" % (record["granter"], grant_id))
    new = copy.deepcopy(plan)
    for grant in new["grants"]:
        if grant["id"] == grant_id:
            grant["status"] = "revoked"
    new = _append_trail(new, "revoke", by, grant_id, note)
    new.update(_counts(new["grants"]))
    return new


def check_permission(plan, grantee, permission, scope, at=None):
    """هل الإذن ساري لهذا الممنوح والإذن والنطاق في هذا الوقت؟

    يعيد ``{allowed, reason, grant_id, grantee, permission,
    scope, at}``؛ السبب واحد من: ``allowed`` أو ``no-grant``
    أو ``revoked`` أو ``expired`` أو ``scope-not-covered``
    أو ``not-yet-effective``.
    """
    _require_plan(plan)
    grantee = _text(grantee, "grantee")
    permission = _text(permission, "permission")
    scope = _check_scope(scope)
    moment = _parse_time(at, "at") if at is not None else \
        datetime.now(timezone.utc)
    at_text = at.strip() if isinstance(at, str) else _now_iso()
    base = {"allowed": False, "reason": "no-grant", "grant_id": None,
            "grantee": grantee, "permission": permission,
            "scope": scope, "at": at_text}
    matching = [g for g in plan["grants"]
                if g["grantee"] == grantee
                and g["permission"] == permission]
    if not matching:
        return base
    for grant in matching:
        if grant["status"] != "active":
            continue
        if not _scope_covers(grant["scope"], scope):
            continue
        if _parse_time(grant["granted_at"], "granted_at") > moment:
            continue
        if (grant["expires_at"] is not None
                and _parse_time(grant["expires_at"], "expires_at")
                <= moment):
            continue
        base.update({"allowed": True, "reason": "allowed",
                     "grant_id": grant["id"]})
        return base
    covering = [g for g in matching if _scope_covers(g["scope"], scope)]
    if any(g["status"] == "revoked" for g in covering):
        base["reason"] = "revoked"
        base["grant_id"] = next(g["id"] for g in covering
                                if g["status"] == "revoked")
        return base
    if any(g["status"] == "active"
           and _parse_time(g["granted_at"], "granted_at") <= moment
           and g["expires_at"] is not None
           and _parse_time(g["expires_at"], "expires_at") <= moment
           for g in covering):
        base["reason"] = "expired"
        base["grant_id"] = next(
            g["id"] for g in covering
            if g["status"] == "active"
            and _parse_time(g["granted_at"], "granted_at") <= moment
            and g["expires_at"] is not None
            and _parse_time(g["expires_at"], "expires_at") <= moment)
        return base
    if any(g["status"] == "active"
           and _parse_time(g["granted_at"], "granted_at") > moment
           for g in covering):
        base["reason"] = "not-yet-effective"
        base["grant_id"] = next(
            g["id"] for g in covering
            if g["status"] == "active"
            and _parse_time(g["granted_at"], "granted_at") > moment)
        return base
    base["reason"] = "scope-not-covered"
    base["grant_id"] = matching[0]["id"]
    return base


def audit_trail(plan):
    """سجل المراجعة كاملًا (نسخة)؛ مدخلات append-only بهاش متسلسل."""
    _require_plan(plan)
    return copy.deepcopy(plan["trail"])


def verify_trail(plan):
    """أعِد حساب الهاش المتسلسل؛ العبث بأي مدخل يُكتشَف.

    يعيد ``{ok, entries, bad}``؛ ``bad`` قايمة ``seq`` المدخلات
    التي فشل هاشها أو رابطها السابق.
    """
    _require_plan(plan)
    bad = []
    prev_hash = _GENESIS_HASH
    for index, entry in enumerate(plan["trail"]):
        expected = _entry_hash(entry["seq"], entry["action"],
                               entry["by"], entry["grant_id"],
                               entry["note"], entry["prev_hash"])
        if (entry["seq"] != index + 1
                or entry["prev_hash"] != prev_hash
                or entry["entry_hash"] != expected):
            bad.append(entry["seq"])
        prev_hash = entry.get("entry_hash", prev_hash)
    return {"ok": not bad, "entries": len(plan["trail"]), "bad": bad}


def permission_log_check(plan, at=None):
    """افحص خطة سجل؛ العبث بالسجل خطأ، والمنتهي تحذير.

    تحذير ``grant-expired`` لإذن ما زال ``active`` وقد تجاوز
    ``expires_at`` في وقت ``at`` (حالته المخزنة لم تُحدَّث —
    الانتهاء يُحسَم في ``check_permission`` لا بالحذف).
    """
    _require_plan(plan)
    moment = _parse_time(at, "at") if at is not None else \
        datetime.now(timezone.utc)
    findings = []

    def add(code, severity, message, hint, grant=None):
        findings.append({"grant": grant, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    seen = set()
    for grant in plan["grants"]:
        if grant["id"] in seen:
            add("duplicate-id", "error",
                "duplicate id %r" % grant["id"],
                "give every grant a unique id", grant["id"])
        seen.add(grant["id"])
        if grant["status"] == "active" \
                and grant["expires_at"] is not None \
                and _parse_time(grant["expires_at"], "expires_at") \
                <= moment:
            add("grant-expired", "warning",
                "grant %r (%s -> %s, %s) expired at %s"
                % (grant["id"], grant["granter"], grant["grantee"],
                   grant["permission"], grant["expires_at"]),
                "it is refused by check_permission; revoke it "
                "explicitly or renew it with a new grant",
                grant["id"])
    trail = verify_trail(plan)
    if not trail["ok"]:
        add("trail-tampered", "error",
            "audit trail hash chain is broken at seq %s"
            % (trail["bad"],),
            "the trail is append-only; rebuild it from the "
            "original grants, do not edit entries in place")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def _evidence_items(plan):
    """حوّل كل إذن إلى بند دليل: مسار تحت نطاقه وهاش محتواه."""
    items = []
    for grant in plan["grants"]:
        canonical = _canonical(grant)
        items.append({"path": "%s/%s.json" % (grant["scope"],
                                              grant["id"]),
                      "sha256": hashlib.sha256(canonical).hexdigest(),
                      "size": len(canonical),
                      "source": "permission-log:%s->%s"
                      % (grant["granter"], grant["grantee"]),
                      "scope": grant["scope"]})
    return items, {g["id"]: _canonical(g) for g in plan["grants"]}


def export_evidence(plan, at=None):
    """صدّر السجل تقريرًا يطابق بنية ``evidence_bundle``.

    البيان يُبنى بـ ``evidence_bundle_plan`` (فُرض النطاق
    والهاش والحجم)، والتحقق بإعادة حساب هاش كل إذن من
    تمثيله القانوني (بلا قراءة قرص)؛ النتيجة تقرير
    بمفاتيح ``evidence_bundle_report`` نفسها، زائد
    ``grants`` و``trail_ok`` و``trail_entries``. سلامة
    السلسلة شرط للتسليم: سجل معبث يعطي ``ok`` كاذبًا.
    """
    _require_plan(plan)
    items, canonicals = _evidence_items(plan)
    bundle_plan = _eb.evidence_bundle_plan(items)
    results = []
    for item in bundle_plan["items"]:
        grant_id = item["path"].rsplit("/", 1)[-1][:-len(".json")]
        canonical = canonicals[grant_id]
        actual_hash = hashlib.sha256(canonical).hexdigest()
        match = (actual_hash == item["sha256"]
                 and len(canonical) == item["size"])
        results.append({"path": item["path"],
                        "source": item["source"],
                        "scope": item["scope"],
                        "expected_sha256": item["sha256"],
                        "actual_sha256": actual_hash,
                        "expected_size": item["size"],
                        "actual_size": len(canonical),
                        "status": "ok" if match else "changed",
                        "detail": "match" if match else "hash-mismatch"})
    verification = {"kind": _eb.EVIDENCE_BUNDLE_KIND,
                    "checked": len(results),
                    "ok_count": sum(1 for r in results
                                    if r["status"] == "ok"),
                    "missing": [],
                    "changed": [r["path"] for r in results
                                if r["status"] != "ok"],
                    "out_of_scope": [],
                    "results": results,
                    "ok": all(r["status"] == "ok" for r in results)}
    bundle_check = _eb.evidence_bundle_check(bundle_plan, verification)
    trail = verify_trail(plan)
    findings = list(bundle_check["findings"])
    if not trail["ok"]:
        findings.append({"path": None, "code": "trail-tampered",
                         "severity": "error",
                         "message": "audit trail hash chain is broken "
                         "at seq %s" % (trail["bad"],),
                         "hint": "the trail is append-only; rebuild "
                         "it from the original grants"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    result = {"capability": "audit.permission_log",
              "kind": PERMISSION_LOG_KIND,
              "item_count": bundle_plan["item_count"],
              "total_size": bundle_plan["total_size"],
              "items": bundle_plan["items"],
              "checked": verification["checked"],
              "ok_count": verification["ok_count"],
              "missing": [], "changed": verification["changed"],
              "out_of_scope": [],
              "results": verification["results"],
              "errors": errors, "warnings": warnings,
              "ok": errors == 0 and verification["ok"],
              "findings": findings,
              "grants": copy.deepcopy(plan["grants"]),
              "trail_ok": trail["ok"],
              "trail_entries": trail["entries"],
              "at": at.strip() if isinstance(at, str) else None}
    result["text"] = permission_log_text(plan, at=at)
    return result


def permission_log_report(plan, at=None):
    """تقرير الخطة: أعداد + فحص + إذونات، جاهز لـ JSON."""
    _require_plan(plan)
    check = permission_log_check(plan, at=at)
    counts = _counts(plan["grants"])
    moment = _parse_time(at, "at") if at is not None else \
        datetime.now(timezone.utc)
    expired = sum(
        1 for g in plan["grants"]
        if g["status"] == "active" and g["expires_at"] is not None
        and _parse_time(g["expires_at"], "expires_at") <= moment)
    result = {"capability": "audit.permission_log",
              "kind": PERMISSION_LOG_KIND,
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "grants": copy.deepcopy(plan["grants"]),
              "trail": copy.deepcopy(plan["trail"]),
              "trail_ok": verify_trail(plan)["ok"],
              "expired": expired,
              "at": at.strip() if isinstance(at, str) else None}
    result.update(counts)
    result["text"] = permission_log_text(plan, at=at)
    return result


def permission_log_text(plan, at=None):
    """سطور ملخصة: سطر للسجل وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = permission_log_check(plan, at=at)
    status = ("يُسلَّم" if check["ok"]
              else "%d خطأ — ممنوع التسليم" % check["errors"])
    counts = _counts(plan["grants"])
    lines = ["سجل صلاحيات: %d إذن، %d ساري، %d ملغى، %d مدخل "
             "مراجعة — %s"
             % (counts["grant_count"], counts["active"],
                counts["revoked"], len(plan["trail"]), status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _permission_log_handler(payload):
    if not isinstance(payload, dict) or "grants" not in payload:
        raise ValueError("permission_log needs {'grants': [...]}")
    plan = permission_log_plan(payload["grants"])
    return permission_log_report(plan, at=payload.get("at"))


HANDLERS = {"audit.permission_log": _permission_log_handler}
INFO = {
    "audit.permission_log": ("سجل صلاحيات ومراجعة: من منح ماذا "
                             "ولمن ومتى ونطاق الإذن، مع فحص السريان "
                             "وسجل مراجعة append-only بهاش متسلسل "
                             "وتصدير evidence",
                             "grants, at?"),
}
