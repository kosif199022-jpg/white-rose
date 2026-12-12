"""بوابة طابور رسائل باعتماد بلا إرسال (audit.msgqueue).

مواصفة عامة من جرد whatsapp-personal-bridge
(مرجع طابور وتفويض): مسودات رسائل تُطابَق
بمفتاح عدم تكرار، واعتماد باسم معتمِد معلن قبل
الانتهاء، ورفض بسبب، وانتهاء صلاحية محسوب،
والمستقبِل وسم لا رقم هاتف ولا عنوان، والنص
بصمة وعدد أحرف لا نص مضمّن، و``send_enabled``
ممنوع دائمًا: لا إرسال ولا تحكم عن بُعد يُفعَّل
من هذه البوابة أبدًا.

الفرق عن القريب: ``audit.permission_log`` سجل
منح صلاحيات؛ لا شيء قبله حكم على طابور مسودات
باعتماد وانتهاء وعدم تكرار وحظر إرسال صريح.
"""

import hashlib
import json
import re
from datetime import datetime, timezone

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text_fn as _gate_text_fn
from .gate_report import gate_apply_accepted as _gate_apply_accepted
from .gate_report import gate_evaluate as _gate_evaluate
from .gate_report import gate_coverage as _gate_coverage
from .gate_report import gate_finding_adder_declared as _adder
from .gate_report import gate_normalise as _gate_normalise

CAPABILITY = "audit.msgqueue"
MSGQUEUE_STATUSES = ("draft", "approved", "rejected", "expired")
MSGQUEUE_GATE_STATUSES = ("completed", "failed")
_SHA = re.compile(r"^[0-9a-f]{64}$")
_PHONE = re.compile(r"\+?\d[\d\s-]{6,}\d")
MSGQUEUE_GUARANTEES = (
    ("declared", "board and contract-only licence declared; "
     "approvers named and send_enabled is never true"),
    ("drafts", "messages carry id, idempotency key, recipient "
     "label (never a phone/address) and body hash+chars"),
    ("approval", "approved messages name a declared approver "
     "and an approval time before expiry"),
    ("expiry", "expiry is computed against declared now; "
     "rejected messages carry a reason"),
    ("dedupe", "ids and idempotency keys are unique"),
    ("totals", "status totals measured, probes verify "
     "message state, exports hashed; nothing is sent"),
)


def _time(v):
    if not isinstance(v, str) or not v:
        return None
    try:
        dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def msgqueue_compile(messages, approvers=None, now=None,
                     probes=None):
    if not isinstance(messages, list) or not messages:
        raise ValueError("msgqueue messages must be a non-empty list")
    if len(messages) > 65536:
        raise ValueError("msgqueue messages too many")
    approver_set = {str(a) for a in approvers or []}
    now_dt = _time(now) if now else None
    if now and now_dt is None:
        raise ValueError("msgqueue now must be ISO time")
    rows, bad, dup_id, dup_key = [], [], [], []
    seen_id, seen_key = set(), set()
    approval_bad, expiry_bad, pii_bad = [], [], []
    for m in messages:
        if not isinstance(m, dict):
            raise ValueError("msgqueue message must be a dict")
        mid = str(m.get("id") or "")
        key = str(m.get("idempotency_key") or "")
        status = str(m.get("status") or "draft")
        label = str(m.get("recipient_label") or "")
        row = {"id": mid, "idempotency_key": key,
               "channel": str(m.get("channel") or ""),
               "recipient_label": label,
               "body_sha256": str(m.get("body_sha256") or ""),
               "body_chars": m.get("body_chars"),
               "created_at": m.get("created_at"),
               "expires_at": m.get("expires_at"),
               "status": status,
               "approved_by": str(m.get("approved_by") or ""),
               "approved_at": m.get("approved_at"),
               "reason": str(m.get("reason") or ""),
               "send_enabled": m.get("send_enabled") is True}
        rows.append(row)
        if mid in seen_id:
            dup_id.append(mid)
        if key in seen_key:
            dup_key.append(key)
        seen_id.add(mid)
        seen_key.add(key)
        if not mid or not key or not row["channel"] or not label \
                or status not in MSGQUEUE_STATUSES \
                or not _SHA.match(row["body_sha256"]) \
                or not isinstance(row["body_chars"], int) \
                or isinstance(row["body_chars"], bool) \
                or row["body_chars"] <= 0 \
                or _time(row["created_at"]) is None \
                or _time(row["expires_at"]) is None \
                or _time(row["expires_at"]) <= _time(row["created_at"]):
            bad.append(mid or "?")
        if _PHONE.search(label) or "@" in label:
            pii_bad.append(mid)
        if status == "approved":
            at = _time(row["approved_at"])
            if row["approved_by"] not in approver_set or at is None \
                    or at > _time(row["expires_at"]) \
                    or at < _time(row["created_at"]):
                approval_bad.append(mid)
        if status == "rejected" and not row["reason"]:
            approval_bad.append(mid)
        if now_dt is not None and status in ("draft", "approved") \
                and _time(row["expires_at"]) is not None \
                and _time(row["expires_at"]) <= now_dt:
            expiry_bad.append(mid)
        if status == "expired" and now_dt is not None \
                and _time(row["expires_at"]) is not None \
                and _time(row["expires_at"]) > now_dt:
            expiry_bad.append(mid)
    send_bad = [r["id"] for r in rows if r["send_enabled"]]
    by_id = {r["id"]: r for r in rows}
    probe_rows, probe_bad = [], []
    for p in probes or []:
        if not isinstance(p, dict):
            raise ValueError("msgqueue probe must be a dict")
        mid = str(p.get("message") or "")
        expect = p.get("expect_status")
        got = by_id.get(mid, {}).get("status")
        passed = got is not None and (expect is None or expect == got)
        if not passed:
            probe_bad.append([mid, expect, got])
        probe_rows.append({"message": mid, "expect_status": expect,
                           "status": got, "passed": passed})
    counts = {s: sum(1 for r in rows if r["status"] == s)
              for s in MSGQUEUE_STATUSES}
    stats = {"messages": len(rows), "counts": counts,
             "approvers": sorted(approver_set),
             "bad_messages": bad, "duplicate_ids": dup_id,
             "duplicate_keys": dup_key, "approval_bad": approval_bad,
             "expiry_bad": expiry_bad, "pii_bad": pii_bad,
             "send_enabled_bad": send_bad,
             "no_approvers": not approver_set,
             "probe_mismatches": probe_bad}
    stats["ship_ready"] = not any(
        stats[k] for k in ("bad_messages", "duplicate_ids",
                           "duplicate_keys", "approval_bad",
                           "expiry_bad", "pii_bad",
                           "send_enabled_bad", "no_approvers",
                           "probe_mismatches"))
    req = {"messages": rows, "approvers": sorted(approver_set),
           "now": now, "probes": probe_rows, "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode()).hexdigest()
    return req


def msgqueue_export_json_text(messages, **kw):
    return json.dumps(msgqueue_compile(messages, **kw), indent=2,
                      sort_keys=True, ensure_ascii=False) + "\n"


def msgqueue_export_csv_text(messages, **kw):
    req = msgqueue_compile(messages, **kw)
    lines = ["id,channel,recipient_label,status,expires_at"]
    for r in req["messages"]:
        lines.append("%s,%s,%s,%s,%s" % (
            r["id"], r["channel"], r["recipient_label"],
            r["status"], r["expires_at"]))
    return "\n".join(lines) + "\n"


def msgqueue_manifest_text(messages, **kw):
    req = msgqueue_compile(messages, **kw)
    return ("msgqueue manifest: %d messages %s send_enabled=false\n"
            "sha256: %s\n" % (req["stats"]["messages"],
                               req["stats"]["counts"], req["sha256"]))


def msgqueue_svg_text(messages, **kw):
    req = msgqueue_compile(messages, **kw)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" '
           'height="200"><rect width="900" height="200" '
           'fill="#181820"/>']
    for i, (s, n) in enumerate(req["stats"]["counts"].items()):
        out.append('<text x="30" y="%d" fill="#f0f0f5" '
                   'font-size="13">%s %d</text>' % (40 + i * 26, s, n))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _kwargs(d):
    return {"approvers": d.get("approvers"), "now": d.get("now"),
            "probes": d.get("probes")}


def _raw(d):
    findings = []
    add = _adder(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("msgqueue-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    if str(d.get("licence") or "").strip().lower() != "contract-only":
        add("msgqueue-licence", "error",
            "licence %r is not contract-only (queue contract; "
            "no sending or remote control)"
            % (d.get("licence"),), "declare contract-only")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified, facts = False, {}
    try:
        proof = msgqueue_compile(d.get("messages"), **_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("msgqueue-invalid-input", "error", str(exc),
            "declare messages the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"messages": st["messages"], "counts": st["counts"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["send_enabled_bad"] or st["no_approvers"],
             "msgqueue-send",
             "send_enabled claimed %s or no approvers declared %s"
             % (st["send_enabled_bad"], st["no_approvers"]),
             "send_enabled stays false; name approvers", "declared"),
            (st["bad_messages"] or st["pii_bad"], "msgqueue-drafts",
             "bad message %s or recipient looks like phone/"
             "address %s" % (st["bad_messages"], st["pii_bad"]),
             "label only, body hash+chars, sane times", "drafts"),
            (st["approval_bad"], "msgqueue-approval",
             "approval/rejection problem: %s" % (st["approval_bad"],),
             "declared approver before expiry; reason to reject",
             "approval"),
            (st["expiry_bad"], "msgqueue-expiry",
             "expiry state inconsistent with now: %s"
             % (st["expiry_bad"],), "expire stale drafts", "expiry"),
            (st["duplicate_ids"] or st["duplicate_keys"],
             "msgqueue-dedupe",
             "duplicate id %s or idempotency key %s"
             % (st["duplicate_ids"], st["duplicate_keys"]),
             "unique ids and keys", "dedupe"),
            (st["probe_mismatches"], "msgqueue-probe-mismatch",
             "probe differs: %s" % (st["probe_mismatches"],),
             "fix messages or probe", "totals"),
        ]
        for hit, code, msg, fix, stage in checks:
            if hit:
                add(code, "error", msg, fix, stage)
        if complete:
            if rendered != proof:
                add("msgqueue-rendered-mismatch", "error",
                    "rendered compile differs from "
                    "msgqueue_compile output",
                    "ship msgqueue_compile(...) verbatim", "totals")
            else:
                verified = True
    status = d.get("status", "completed") if isinstance(d, dict) \
        else "completed"
    if status not in MSGQUEUE_GATE_STATUSES:
        add("msgqueue-status-unknown", "error",
            "unknown status %r" % (status,), "completed or failed")
    elif status == "failed":
        add("msgqueue-output-failed", "error",
            "msgqueue marked failed", "recompile; do not ship")
    return findings, complete, verified, facts


def _evaluate(d):
    return _gate_evaluate(
        _raw, lambda raw, acc: _gate_apply_accepted(
            "msgqueue", raw, acc, errors_first=True), d)


def _normalise(d):
    return _gate_normalise(d, "msgqueue",
                           ("board", "licence", "messages"), _kwargs)


def msgqueue_plan(d):
    return _gate_plan("msgqueue", _normalise, _evaluate, d)


def msgqueue_check(plan):
    return _gate_check("msgqueue", "a", _evaluate,
                       msgqueue_coverage, plan)


def msgqueue_report(plan):
    return _gate_report(msgqueue_check, msgqueue_text, plan)


msgqueue_text = _gate_text_fn(
    "msgqueue", msgqueue_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def msgqueue_coverage():
    return _gate_coverage(
        MSGQUEUE_GUARANTEES,
        [(g[0], "covered", g[1]) for g in MSGQUEUE_GUARANTEES])


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("msgqueue needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if bundle.get("messages") is None:
            raise ValueError("msgqueue needs rendered or messages")
        bundle["rendered"] = msgqueue_compile(
            bundle["messages"], **_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = msgqueue_report(msgqueue_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {CAPABILITY: (
    "بوابة طابور رسائل باعتماد بلا إرسال: مسودات بمفتاح "
    "عدم تكرار ووسم مستقبِل لا رقم وبصمة نص واعتماد "
    "معتمِد معلن قبل الانتهاء ورفض بسبب وانتهاء محسوب "
    "وsend_enabled محظور دائمًا قبل الشحن (msgqueue "
    "message queue approval idempotency expiry no send "
    "whatsapp bridge contract)",
    "board{name}, licence, messages, approvers, now?, "
    "probes?, rendered? | messages, accepted?")}
