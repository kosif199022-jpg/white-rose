"""اختبارات سجل الاعتماد والتفويض (white_rose.approval_board)."""
import copy
import unittest

from white_rose import approval_board as ab

BASE = [
    {"id": "AB-001", "item": "اعتماد قائمة جرد تركيبية",
     "requested_by": "أمين المستودع", "approver": "مدير المراجعة"},
    {"id": "AB-002", "item": "اعتماد مصروف نقل تركيبي",
     "requested_by": "محاسب الفرع", "approver": "مدير المراجعة"},
]


def clean_plan():
    return ab.approval_board_plan(copy.deepcopy(BASE))


class PlanTests(unittest.TestCase):
    def test_plan_defaults_and_counts(self):
        plan = clean_plan()
        self.assertEqual(plan["record_count"], 2)
        self.assertEqual(plan["pending"], 2)
        self.assertEqual(plan["approved"], 0)
        self.assertEqual(plan["rejected"], 0)
        self.assertEqual(plan["delegated"], 0)
        rec = plan["records"][0]
        self.assertEqual(rec["status"], "pending")
        self.assertIsNone(rec["delegated_to"])
        self.assertEqual(rec["history"], [])

    def test_plan_rejects_duplicate_id(self):
        bad = copy.deepcopy(BASE)
        bad[1]["id"] = "AB-001"
        with self.assertRaises(ValueError):
            ab.approval_board_plan(bad)

    def test_plan_rejects_bad_status(self):
        bad = copy.deepcopy(BASE)
        bad[0]["status"] = "done"
        with self.assertRaises(ValueError):
            ab.approval_board_plan(bad)

    def test_plan_rejects_empty_item(self):
        bad = copy.deepcopy(BASE)
        bad[0]["item"] = "   "
        with self.assertRaises(ValueError):
            ab.approval_board_plan(bad)

    def test_plan_rejects_non_list(self):
        with self.assertRaises(ValueError):
            ab.approval_board_plan({"id": "AB-001"})

    def test_plan_rejects_bad_history_order(self):
        bad = copy.deepcopy(BASE)
        bad[0]["history"] = [
            {"seq": 2, "action": "request", "by": "أمين المستودع"},
            {"seq": 1, "action": "request", "by": "أمين المستودع"}]
        with self.assertRaises(ValueError):
            ab.approval_board_plan(bad)


class RequestTests(unittest.TestCase):
    def test_request_adds_pending_with_request_entry(self):
        plan = ab.request_record(clean_plan(), "AB-003",
                                 "اعتماد جرد مفاجئ تركيبي",
                                 "أمين المستودع", "مدير المراجعة",
                                 note="جرد نهاية الشهر")
        self.assertEqual(plan["record_count"], 3)
        rec = plan["records"][2]
        self.assertEqual(rec["status"], "pending")
        self.assertEqual(rec["history"],
                         [{"seq": 1, "action": "request",
                           "by": "أمين المستودع",
                           "note": "جرد نهاية الشهر"}])

    def test_request_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):
            ab.request_record(clean_plan(), "AB-001", "بند آخر",
                              "أمين المستودع", "مدير المراجعة")


class ApproveRejectTests(unittest.TestCase):
    def test_approve_by_approver(self):
        plan = ab.approve(clean_plan(), "AB-001", "مدير المراجعة",
                          note="طابقت الأرصدة")
        rec = plan["records"][0]
        self.assertEqual(rec["status"], "approved")
        self.assertEqual(rec["history"][-1]["action"], "approve")
        self.assertEqual(rec["history"][-1]["by"], "مدير المراجعة")
        self.assertEqual(rec["history"][-1]["seq"], 1)
        self.assertEqual(plan["approved"], 1)

    def test_reject_by_approver(self):
        plan = ab.reject(clean_plan(), "AB-002", "مدير المراجعة",
                         note="المستند ناقص")
        self.assertEqual(plan["records"][1]["status"], "rejected")
        self.assertEqual(plan["rejected"], 1)

    def test_requester_may_not_approve_own_item(self):
        with self.assertRaises(ValueError):
            ab.approve(clean_plan(), "AB-001", "أمين المستودع")

    def test_requester_may_not_reject_own_item(self):
        with self.assertRaises(ValueError):
            ab.reject(clean_plan(), "AB-001", "أمين المستودع")

    def test_stranger_may_not_decide(self):
        with self.assertRaises(ValueError):
            ab.approve(clean_plan(), "AB-001", "محاسب الفرع")

    def test_decided_record_is_final(self):
        plan = ab.approve(clean_plan(), "AB-001", "مدير المراجعة")
        with self.assertRaises(ValueError):
            ab.reject(plan, "AB-001", "مدير المراجعة")
        with self.assertRaises(ValueError):
            ab.approve(plan, "AB-001", "مدير المراجعة")

    def test_unknown_id_rejected(self):
        with self.assertRaises(ValueError):
            ab.approve(clean_plan(), "AB-999", "مدير المراجعة")


class DelegateTests(unittest.TestCase):
    def test_delegate_then_delegate_approves(self):
        plan = ab.delegate(clean_plan(), "AB-001", "مراجع أول",
                           "مدير المراجعة", note="إجازة")
        rec = plan["records"][0]
        self.assertEqual(rec["delegated_to"], "مراجع أول")
        self.assertEqual(rec["status"], "pending")
        self.assertEqual(plan["delegated"], 1)
        self.assertEqual(rec["history"][-1],
                         {"seq": 1, "action": "delegate",
                          "by": "مدير المراجعة", "note": "إجازة",
                          "to": "مراجع أول"})
        plan = ab.approve(plan, "AB-001", "مراجع أول")
        self.assertEqual(plan["records"][0]["status"], "approved")

    def test_original_approver_loses_power_after_delegation(self):
        plan = ab.delegate(clean_plan(), "AB-001", "مراجع أول",
                           "مدير المراجعة")
        with self.assertRaises(ValueError):
            ab.approve(plan, "AB-001", "مدير المراجعة")

    def test_delegate_to_requester_rejected(self):
        with self.assertRaises(ValueError):
            ab.delegate(clean_plan(), "AB-001", "أمين المستودع",
                        "مدير المراجعة")

    def test_delegate_to_current_holder_rejected(self):
        with self.assertRaises(ValueError):
            ab.delegate(clean_plan(), "AB-001", "مدير المراجعة",
                        "مدير المراجعة")

    def test_delegate_by_non_holder_rejected(self):
        with self.assertRaises(ValueError):
            ab.delegate(clean_plan(), "AB-001", "مراجع أول",
                        "محاسب الفرع")

    def test_delegate_decided_record_rejected(self):
        plan = ab.approve(clean_plan(), "AB-001", "مدير المراجعة")
        with self.assertRaises(ValueError):
            ab.delegate(plan, "AB-001", "مراجع أول",
                        "مدير المراجعة")


class ImmutabilityTests(unittest.TestCase):
    def test_operations_do_not_mutate_input_plan(self):
        plan = clean_plan()
        snapshot = copy.deepcopy(plan)
        ab.approve(plan, "AB-001", "مدير المراجعة")
        ab.delegate(plan, "AB-002", "مراجع أول", "مدير المراجعة")
        ab.request_record(plan, "AB-003", "بند", "أمين المستودع",
                          "مدير المراجعة")
        self.assertEqual(plan, snapshot)


class CheckTests(unittest.TestCase):
    def test_clean_board_ships(self):
        plan = ab.approve(clean_plan(), "AB-001", "مدير المراجعة")
        check = ab.approval_board_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)

    def test_handbuilt_self_approval_flagged(self):
        bad = copy.deepcopy(BASE)
        bad[0]["status"] = "approved"
        bad[0]["history"] = [
            {"seq": 1, "action": "request", "by": "أمين المستودع"},
            {"seq": 2, "action": "approve", "by": "أمين المستودع"}]
        check = ab.approval_board_check(ab.approval_board_plan(bad))
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "self-approval"
                            for f in check["findings"]))

    def test_handbuilt_delegate_to_requester_flagged(self):
        bad = copy.deepcopy(BASE)
        bad[0]["delegated_to"] = "أمين المستودع"
        check = ab.approval_board_check(ab.approval_board_plan(bad))
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "delegate-to-requester"
                            for f in check["findings"]))

    def test_handbuilt_wrong_approver_flagged(self):
        bad = copy.deepcopy(BASE)
        bad[0]["status"] = "approved"
        bad[0]["history"] = [
            {"seq": 1, "action": "request", "by": "أمين المستودع"},
            {"seq": 2, "action": "approve", "by": "محاسب الفرع"}]
        check = ab.approval_board_check(ab.approval_board_plan(bad))
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "wrong-approver"
                            for f in check["findings"]))

    def test_approved_without_decision_entry_flagged(self):
        bad = copy.deepcopy(BASE)
        bad[0]["status"] = "approved"
        check = ab.approval_board_check(ab.approval_board_plan(bad))
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "decided-without-decision"
                            for f in check["findings"]))

    def test_pending_with_decision_entry_flagged(self):
        bad = copy.deepcopy(BASE)
        bad[0]["history"] = [
            {"seq": 1, "action": "request", "by": "أمين المستودع"},
            {"seq": 2, "action": "approve", "by": "مدير المراجعة"}]
        check = ab.approval_board_check(ab.approval_board_plan(bad))
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "pending-with-decision"
                            for f in check["findings"]))

    def test_decision_after_decision_flagged(self):
        bad = copy.deepcopy(BASE)
        bad[0]["status"] = "rejected"
        bad[0]["history"] = [
            {"seq": 1, "action": "request", "by": "أمين المستودع"},
            {"seq": 2, "action": "approve", "by": "مدير المراجعة"},
            {"seq": 3, "action": "reject", "by": "مدير المراجعة"}]
        check = ab.approval_board_check(ab.approval_board_plan(bad))
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "decision-after-decision"
                            for f in check["findings"]))

    def test_requester_is_approver_warns_but_ships(self):
        same = [{"id": "AB-009", "item": "بند تركيبي",
                 "requested_by": "مدير المراجعة",
                 "approver": "مدير المراجعة"}]
        check = ab.approval_board_check(ab.approval_board_plan(same))
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "requester-is-approver"
                            for f in check["findings"]))


class ReportHandlerTests(unittest.TestCase):
    def test_report_counts_and_text(self):
        plan = ab.approve(clean_plan(), "AB-001", "مدير المراجعة")
        report = ab.approval_board_report(plan)
        self.assertEqual(report["capability"], "audit.approval_board")
        self.assertEqual(report["record_count"], 2)
        self.assertEqual(report["approved"], 1)
        self.assertEqual(report["pending"], 1)
        self.assertTrue(report["ok"])
        self.assertIn("2 سجل", report["text"])
        self.assertIn("1 معتمَد", report["text"])

    def test_handler_registered_and_runs(self):
        result = ab.HANDLERS["audit.approval_board"](
            {"records": copy.deepcopy(BASE)})
        self.assertEqual(result["capability"], "audit.approval_board")
        self.assertTrue(result["ok"])
        self.assertEqual(result["record_count"], 2)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            ab.HANDLERS["audit.approval_board"]({})
        with self.assertRaises(ValueError):
            ab.HANDLERS["audit.approval_board"]({"records": "x"})

    def test_info_names_capability(self):
        self.assertIn("audit.approval_board", ab.INFO)
        purpose, inputs = ab.INFO["audit.approval_board"]
        self.assertIn("اعتماد", purpose)
        self.assertEqual(inputs, "records")

    def test_deterministic_output(self):
        def build():
            plan = clean_plan()
            plan = ab.approve(plan, "AB-001", "مدير المراجعة",
                              note="طابقت")
            plan = ab.delegate(plan, "AB-002", "مراجع أول",
                               "مدير المراجعة")
            import json
            return json.dumps(ab.approval_board_report(plan),
                              ensure_ascii=False, sort_keys=True)
        self.assertEqual(build(), build())


if __name__ == "__main__":
    unittest.main()
