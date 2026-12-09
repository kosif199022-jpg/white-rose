"""سجل اعتماد وتفويض — مجلس مراجعة (نموذج فقط، بلا تنفيذ إرسال).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
مجلس المراجع في kosif-audit-pro @ 1be540e2
(``lib/reviewer-board.ts``: لوحة ملاحظات استشارية حتمية —
معرّف ودور وخطورة وعنوان ورسالة وأساس رقمي ومراجع وإجراء
مقترح وجولة وقيد؛ استشارية فقط، بلا رأي تدقيق وبلا تعديل
للنتيجة — نموذج فقط، لا نسخ حرفي ولا استيراد):

* السجل ``{id, item, requested_by, approver, status,
  delegated_to, history[]}``؛ الحالة ``pending`` أو
  ``approved`` أو ``rejected``، والمعتمَد/المرفوض نهائي.
* العمليات: ``request`` (طلب جديد) و``approve`` (اعتماد)
  و``reject`` (رفض) و``delegate`` (تفويض)؛ كل عملية تُسجَّل
  في ``history`` بمدخل ``{seq, action, by, note}``.
* فصل المهام: طالب البند لا يعتمد طلبه ولا يرفضه أبدًا،
  ولا يُفوَّض إليه؛ الاعتماد/الرفض بيد المعتمِد الحالي
  فقط (المعتمِد أو من فُوِّض إليه)، والتفويض بيد المعتمِد
  الحالي فقط، ولا تفويض بعد القرار.
* ``approval_board_plan`` يتحقق من البنية فقط؛
  ``approval_board_check`` يتحقق من المعنى (فصل المهام
  وسلامة السجل)، فيُعلَّم مجلسٌ مبنيٌّ يدويًا بمخالفة
  بدل أن يُرفَض صامتًا.

نموذج وسجل فقط: لا شبكة ولا بريد ولا أي تنفيذ إرسال —
لا تُرسَل موافقة ولا يُنفَّذ اعتماد خارج هذا السجل.

المكتبة القياسية فقط. ``seq`` عدّاد حتمي بلا أوقات،
فتبقى المخرجات متطابقة عند كل تشغيل.
"""

import copy

BOARD_KIND = "white-rose-approval-board/1"

STATUSES = ("pending", "approved", "rejected")
ACTIONS = ("request", "approve", "reject", "delegate")

_FINDING_CODES = ("duplicate-id", "empty-item", "empty-requester",
                  "empty-approver", "bad-status", "history-order",
                  "self-approval", "wrong-approver",
                  "delegate-to-requester", "delegate-to-holder",
                  "decided-without-decision", "pending-with-decision",
                  "decision-after-decision", "delegate-after-decision",
                  "requester-is-approver")


def _text(value, field, maximum=120):
    """نص غير فارغ قابل للطباعة؛ وإلا ValueError."""
    if not isinstance(value, str):
        raise ValueError("approval_board: %s must be a string" % field)
    value = value.strip()
    if not 1 <= len(value) <= maximum or not value.isprintable():
        raise ValueError("approval_board: %s must be 1-%d printable "
                         "characters" % (field, maximum))
    return value


def _norm_history(history, record_id):
    """تحقق من سجل العمليات؛ ``seq`` متزايد بدقة."""
    if not isinstance(history, list):
        raise ValueError("approval_board: history of %r must be a "
                         "list" % record_id)
    out = []
    previous_seq = 0
    for entry in history:
        if not isinstance(entry, dict):
            raise ValueError("approval_board: history entry of %r "
                             "must be an object" % record_id)
        seq = entry.get("seq")
        if (not isinstance(seq, int) or isinstance(seq, bool)
                or seq <= previous_seq):
            raise ValueError("approval_board: history seq of %r must "
                             "strictly increase" % record_id)
        previous_seq = seq
        action = entry.get("action")
        if action not in ACTIONS:
            raise ValueError("approval_board: bad history action %r "
                             "in %r" % (action, record_id))
        note = entry.get("note", "")
        if note is None:
            note = ""
        if not isinstance(note, str):
            raise ValueError("approval_board: history note of %r "
                             "must be a string" % record_id)
        out.append({"seq": seq, "action": action,
                    "by": _text(entry.get("by"), "history by"),
                    "note": note.strip(),
                    **({"to": _text(entry.get("to"), "delegate to")}
                       if action == "delegate" else {})})
    return out


def _norm_record(raw):
    """طبّع سجلًا واحدًا؛ البنية الخاطئة ValueError."""
    if not isinstance(raw, dict):
        raise ValueError("approval_board: each record must be an "
                         "object")
    record_id = _text(raw.get("id"), "id", 40)
    item = _text(raw.get("item"), "item", 200)
    requested_by = _text(raw.get("requested_by"), "requested_by")
    approver = _text(raw.get("approver"), "approver")
    status = raw.get("status", "pending")
    if status not in STATUSES:
        raise ValueError("approval_board: bad status %r in %r"
                         % (status, record_id))
    delegated_to = raw.get("delegated_to")
    if delegated_to is not None:
        delegated_to = _text(delegated_to, "delegated_to")
    history = _norm_history(raw.get("history", []), record_id)
    return {"id": record_id, "item": item,
            "requested_by": requested_by, "approver": approver,
            "status": status, "delegated_to": delegated_to,
            "history": history}


def _counts(records):
    return {"record_count": len(records),
            "pending": sum(1 for r in records
                           if r["status"] == "pending"),
            "approved": sum(1 for r in records
                            if r["status"] == "approved"),
            "rejected": sum(1 for r in records
                            if r["status"] == "rejected"),
            "delegated": sum(1 for r in records
                             if r["delegated_to"] is not None)}


def approval_board_plan(records):
    """ابنِ خطة مجلس من سجلات؛ بنية خاطئة أو معرّف مكرر يرفض.

    الخطة ``{kind, records, record_count, pending, approved,
    rejected, delegated}``؛ السجلات مطبّعة بنسخ جديدة.
    """
    if not isinstance(records, list):
        raise ValueError("approval_board: records must be a list")
    plan_records = [_norm_record(raw) for raw in records]
    seen = set()
    for record in plan_records:
        if record["id"] in seen:
            raise ValueError("approval_board: duplicate id %r"
                             % record["id"])
        seen.add(record["id"])
    plan = {"kind": BOARD_KIND, "records": plan_records}
    plan.update(_counts(plan_records))
    return plan


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != BOARD_KIND
            or "records" not in plan):
        raise ValueError("not an approval_board_plan dict")


def _find(plan, record_id):
    _require_plan(plan)
    for record in plan["records"]:
        if record["id"] == record_id:
            return record
    raise ValueError("approval_board: unknown id %r" % record_id)


def _holder(record):
    """المعتمِد الحالي: المفوَّض إليه إن وُجد، وإلا المعتمِد."""
    return record["delegated_to"] or record["approver"]


def _next_seq(record):
    return len(record["history"]) + 1


def _append(record, action, by, note, to=None):
    """نسخة من السجل بمدخل تاريخ جديد؛ الأصل لا يتغيّر."""
    new = copy.deepcopy(record)
    entry = {"seq": _next_seq(new), "action": action,
             "by": by, "note": (note or "").strip()}
    if to is not None:
        entry["to"] = to
    new["history"].append(entry)
    return new


def _evolve(plan, new_record):
    """خطة جديدة بالسجل المستبدَل؛ الخطة الأصلية لا تتغيّر."""
    _require_plan(plan)
    records = [new_record if r["id"] == new_record["id"] else
               copy.deepcopy(r) for r in plan["records"]]
    new_plan = {"kind": BOARD_KIND, "records": records}
    new_plan.update(_counts(records))
    return new_plan


def request_record(plan, record_id, item, requested_by, approver,
                   note=None):
    """اطلب بندًا جديدًا (معلّق)؛ معرّف مكرر يرفض.

    الطلب نفسه أول مدخل في السجل (``request`` بيد الطالب).
    """
    _require_plan(plan)
    record_id = _text(record_id, "id", 40)
    if any(r["id"] == record_id for r in plan["records"]):
        raise ValueError("approval_board: duplicate id %r" % record_id)
    record = {"id": record_id,
              "item": _text(item, "item", 200),
              "requested_by": _text(requested_by, "requested_by"),
              "approver": _text(approver, "approver"),
              "status": "pending", "delegated_to": None,
              "history": [{"seq": 1, "action": "request",
                           "by": _text(requested_by, "requested_by"),
                           "note": (note or "").strip()}]}
    records = copy.deepcopy(plan["records"]) + [record]
    new_plan = {"kind": BOARD_KIND, "records": records}
    new_plan.update(_counts(records))
    return new_plan


def _decide(plan, record_id, by, action, status, note):
    record = _find(plan, record_id)
    by = _text(by, "by")
    if record["status"] != "pending":
        raise ValueError("approval_board: %r is already %s; decided "
                         "records are final"
                         % (record_id, record["status"]))
    if by == record["requested_by"]:
        raise ValueError("approval_board: the requester may not %s "
                         "their own item %r (segregation of duties)"
                         % (action, record_id))
    if by != _holder(record):
        raise ValueError("approval_board: only the current approver "
                         "%r may %s %r"
                         % (_holder(record), action, record_id))
    new = _append(record, action, by, note)
    new["status"] = status
    return _evolve(plan, new)


def approve(plan, record_id, by, note=None):
    """اعتمد بندًا معلّقًا؛ الطالب أو غير المعتمِد يُرفَض."""
    return _decide(plan, record_id, by, "approve", "approved", note)


def reject(plan, record_id, by, note=None):
    """ارفض بندًا معلّقًا؛ الطالب أو غير المعتمِد يُرفَض."""
    return _decide(plan, record_id, by, "reject", "rejected", note)


def delegate(plan, record_id, to, by, note=None):
    """فوّض بندًا معلّقًا إلى شخص آخر؛ بيد المعتمِد الحالي فقط.

    لا تفويض إلى الطالب (يكسر فصل المهام)، ولا إلى المعتمِد
    الحالي نفسه، ولا بعد القرار.
    """
    record = _find(plan, record_id)
    to = _text(to, "delegated_to")
    by = _text(by, "by")
    if record["status"] != "pending":
        raise ValueError("approval_board: %r is already %s; cannot "
                         "delegate a decided record"
                         % (record_id, record["status"]))
    if by != _holder(record):
        raise ValueError("approval_board: only the current approver "
                         "%r may delegate %r"
                         % (_holder(record), record_id))
    if to == record["requested_by"]:
        raise ValueError("approval_board: cannot delegate %r to its "
                         "requester (segregation of duties)"
                         % record_id)
    if to == _holder(record):
        raise ValueError("approval_board: cannot delegate %r to its "
                         "current approver" % record_id)
    new = _append(record, "delegate", by, note, to=to)
    new["delegated_to"] = to
    return _evolve(plan, new)


def approval_board_check(plan):
    """افحص خطة مجلس؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل.

    فصل المهام وسلامة السجل: اعتماد/رفض بيد الطالب خطأ،
    واعتماد/رفض بيد غير المعتمِد ولا أي مفوَّض خطأ، وتفويض
    إلى الطالب خطأ، وقرار بلا مدخل قرار خطأ، ومعلّق بمدخل
    قرار خطأ، وقرار بعد قرار خطأ، وتفويض بعد قرار خطأ.
    الطالب هو المعتمِد نفسه تحذير (لا يمكن اعتماده أبدًا).
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint, record=None):
        findings.append({"record": record, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    seen = set()
    for record in plan["records"]:
        rid = record.get("id")
        if rid in seen:
            add("duplicate-id", "error",
                "duplicate id %r" % rid,
                "give every record a unique id", rid)
        seen.add(rid)
        if not record.get("item"):
            add("empty-item", "error",
                "record %r has no item" % rid,
                "name the item under review", rid)
        if not record.get("requested_by"):
            add("empty-requester", "error",
                "record %r has no requester" % rid,
                "name who requested the item", rid)
        if not record.get("approver"):
            add("empty-approver", "error",
                "record %r has no approver" % rid,
                "name who must approve the item", rid)
        if record.get("status") not in STATUSES:
            add("bad-status", "error",
                "record %r has bad status %r"
                % (rid, record.get("status")),
                "status must be pending, approved or rejected", rid)
            continue
        if (record.get("requested_by")
                and record["requested_by"] == record.get("approver")):
            add("requester-is-approver", "warning",
                "record %r: the requester is also the approver, so "
                "it can never be approved under segregation of "
                "duties" % rid,
                "assign a different approver", rid)
        delegated_to = record.get("delegated_to")
        if delegated_to is not None:
            if delegated_to == record.get("requested_by"):
                add("delegate-to-requester", "error",
                    "record %r is delegated to its requester"
                    % rid,
                    "delegate to someone other than the requester",
                    rid)
            if delegated_to == record.get("approver"):
                add("delegate-to-holder", "warning",
                    "record %r is delegated to its own approver"
                    % rid,
                    "delegation to the current approver changes "
                    "nothing", rid)
        history = record.get("history", [])
        previous_seq = 0
        decisions = 0
        delegates = set()
        for entry in history:
            if not isinstance(entry, dict):
                continue
            seq = entry.get("seq")
            if (not isinstance(seq, int) or isinstance(seq, bool)
                    or seq <= previous_seq):
                add("history-order", "error",
                    "record %r: history seq %r does not increase"
                    % (rid, seq),
                    "number history entries 1, 2, 3, ... in order",
                    rid)
            if isinstance(seq, int) and not isinstance(seq, bool):
                previous_seq = max(previous_seq, seq)
            action = entry.get("action")
            by = entry.get("by")
            if action in ("approve", "reject"):
                decisions += 1
                if decisions > 1:
                    add("decision-after-decision", "error",
                        "record %r: a decision follows an earlier "
                        "decision" % rid,
                        "decided records are final; record one "
                        "decision only", rid)
                if by == record.get("requested_by"):
                    add("self-approval", "error",
                        "record %r: the requester %s it themselves"
                        % (rid, "approved" if action == "approve"
                           else "rejected"),
                        "only the approver may decide; the requester "
                        "never decides their own item", rid)
                elif (by != record.get("approver")
                        and by not in delegates):
                    add("wrong-approver", "error",
                        "record %r: %r decided it but is neither "
                        "the approver nor a delegate" % (rid, by),
                        "only the approver or the current delegate "
                        "may decide", rid)
            elif action == "delegate":
                if decisions:
                    add("delegate-after-decision", "error",
                        "record %r: delegated after a decision"
                        % rid,
                        "decided records are final", rid)
                if entry.get("to"):
                    delegates.add(entry["to"])
            elif action == "request":
                if decisions:
                    add("decision-after-decision", "error",
                        "record %r: a request follows a decision"
                        % rid,
                        "decided records are final", rid)
        if record["status"] == "approved" and not any(
                e.get("action") == "approve" for e in history
                if isinstance(e, dict)):
            add("decided-without-decision", "error",
                "record %r is approved but has no approve entry"
                % rid,
                "approve it through approve() so the decision is "
                "recorded", rid)
        if record["status"] == "rejected" and not any(
                e.get("action") == "reject" for e in history
                if isinstance(e, dict)):
            add("decided-without-decision", "error",
                "record %r is rejected but has no reject entry"
                % rid,
                "reject it through reject() so the decision is "
                "recorded", rid)
        if record["status"] == "pending" and any(
                e.get("action") in ("approve", "reject")
                for e in history if isinstance(e, dict)):
            add("pending-with-decision", "error",
                "record %r is pending but has a decision entry"
                % rid,
                "set the status to the decision, or drop the "
                "decision entry", rid)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def approval_board_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + سجلات، جاهز لـ JSON."""
    _require_plan(plan)
    check = approval_board_check(plan)
    counts = _counts(plan["records"])
    result = {"capability": "audit.approval_board",
              "kind": BOARD_KIND,
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "records": copy.deepcopy(plan["records"])}
    result.update(counts)
    result["text"] = approval_board_text(plan)
    return result


def approval_board_text(plan):
    """سطور ملخصة: سطر للمجلس وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = approval_board_check(plan)
    status = ("يُسلَّم" if check["ok"]
              else "%d خطأ — ممنوع التسليم" % check["errors"])
    counts = _counts(plan["records"])
    lines = ["مجلس الاعتماد: %d سجل، %d معلّق، %d معتمَد، %d "
             "مرفوض، %d مفوَّض — %s"
             % (counts["record_count"], counts["pending"],
                counts["approved"], counts["rejected"],
                counts["delegated"], status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _approval_board_handler(payload):
    if not isinstance(payload, dict) or "records" not in payload:
        raise ValueError("approval_board needs {'records': [...]}")
    if not isinstance(payload["records"], list):
        raise ValueError("records must be a list")
    return approval_board_report(
        approval_board_plan(payload["records"]))


HANDLERS = {"audit.approval_board": _approval_board_handler}
INFO = {
    "audit.approval_board": ("سجل اعتماد وتفويض لبنود المراجعة — "
                             "طلب واعتماد ورفض وتفويض مع فصل مهام، "
                             "نموذج فقط بلا إرسال", "records"),
}
