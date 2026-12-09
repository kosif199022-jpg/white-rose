"""اختبارات سجل الصلاحيات والمراجعة (white_rose.permission_log).

مدخلات تركيبية فقط؛ لا تعتمد على أي ملف خارجي إلا في اختبار
هاش ملف الإثبات، الذي يقرأ examples/permission_log_demo.json
ويعيد حساب demo_sha256 منه.
"""
import copy
import hashlib
import json
import os
import unittest

from white_rose import permission_log as pl

T0 = "2026-12-01T00:00:00+00:00"
T1 = "2026-12-09T12:00:00+00:00"
T2 = "2026-12-31T23:59:59+00:00"
PAST = "2026-12-05T00:00:00+00:00"


def _grant(granter="mina", grantee="sara", permission="media/read",
           scope="media/read", granted_at=T0, expires_at=T2,
           status="active", grant_id=None):
    record = {"granter": granter, "grantee": grantee,
              "permission": permission, "scope": scope,
              "granted_at": granted_at, "expires_at": expires_at,
              "status": status}
    if grant_id is not None:
        record["id"] = grant_id
    return record


class PlanGrantTests(unittest.TestCase):
    def test_empty_plan(self):
        plan = pl.permission_log_plan()
        self.assertEqual(plan["kind"], "white-rose-permission-log/1")
        self.assertEqual(plan["grants"], [])
        self.assertEqual(plan["trail"], [])
        self.assertEqual(plan["grant_count"], 0)

    def test_plan_assigns_ids_and_builds_trail(self):
        plan = pl.permission_log_plan([_grant(), _grant(grantee="omar")])
        self.assertEqual([g["id"] for g in plan["grants"]],
                         ["perm-001", "perm-002"])
        self.assertEqual(len(plan["trail"]), 2)
        self.assertEqual(plan["trail"][0]["action"], "grant")
        self.assertEqual(plan["trail"][0]["seq"], 1)
        self.assertEqual(plan["grant_count"], 2)
        self.assertEqual(plan["active"], 2)

    def test_grant_appends_and_returns_new_plan(self):
        plan = pl.permission_log_plan()
        new = pl.grant(plan, "mina", "sara", "media/read", "media/read",
                       T0, T2)
        self.assertEqual(len(plan["grants"]), 0)
        self.assertEqual(len(new["grants"]), 1)
        self.assertEqual(new["grants"][0]["id"], "perm-001")
        self.assertEqual(new["grants"][0]["status"], "active")
        self.assertEqual(len(new["trail"]), 1)
        self.assertEqual(new["trail"][0]["by"], "mina")

    def test_grant_without_expiry(self):
        plan = pl.grant(pl.permission_log_plan(), "mina", "sara",
                        "media/read", "media/read", T0)
        self.assertIsNone(plan["grants"][0]["expires_at"])
        self.assertTrue(pl.check_permission(
            plan, "sara", "media/read", "media/read",
            at="2027-06-01T00:00:00+00:00")["allowed"])

    def test_plan_rejects_duplicate_id(self):
        with self.assertRaises(ValueError):
            pl.permission_log_plan([_grant(grant_id="g1"),
                                    _grant(grant_id="g1")])

    def test_plan_rejects_bad_grant_fields(self):
        for bad in (_grant(granter=""), _grant(grantee="  "),
                    _grant(permission=None), _grant(scope=""),
                    _grant(scope="media//read"),
                    _grant(scope="/media/read"),
                    _grant(scope="media/read/"),
                    _grant(scope="../media"),
                    _grant(granted_at="not-a-time"),
                    _grant(granted_at=T2, expires_at=T0),
                    _grant(status="pending")):
            with self.assertRaises(ValueError, msg=repr(bad)):
                pl.permission_log_plan([bad])

    def test_plan_rejects_non_list(self):
        with self.assertRaises(ValueError):
            pl.permission_log_plan({"granter": "mina"})


class CheckTests(unittest.TestCase):
    def _plan(self):
        return pl.permission_log_plan([_grant()])

    def test_check_allows_active_grant_exact_scope(self):
        result = pl.check_permission(self._plan(), "sara", "media/read",
                                     "media/read", at=T1)
        self.assertTrue(result["allowed"])
        self.assertEqual(result["reason"], "allowed")
        self.assertEqual(result["grant_id"], "perm-001")

    def test_check_allows_narrower_requested_scope(self):
        result = pl.check_permission(self._plan(), "sara", "media/read",
                                     "media/read/clips", at=T1)
        self.assertTrue(result["allowed"])
        self.assertEqual(result["reason"], "allowed")

    def test_check_rejects_expired_grant(self):
        plan = pl.permission_log_plan(
            [_grant(expires_at="2026-12-05T00:00:00+00:00")])
        result = pl.check_permission(plan, "sara", "media/read",
                                     "media/read", at=T1)
        self.assertFalse(result["allowed"])
        self.assertEqual(result["reason"], "expired")

    def test_check_rejects_revoked_grant(self):
        plan = pl.revoke(self._plan(), "perm-001", "mina")
        result = pl.check_permission(plan, "sara", "media/read",
                                     "media/read", at=T1)
        self.assertFalse(result["allowed"])
        self.assertEqual(result["reason"], "revoked")

    def test_check_rejects_narrower_grant_for_wider_request(self):
        plan = pl.permission_log_plan(
            [_grant(scope="media/read/clips")])
        result = pl.check_permission(plan, "sara", "media/read",
                                     "media/read", at=T1)
        self.assertFalse(result["allowed"])
        self.assertEqual(result["reason"], "scope-not-covered")

    def test_check_rejects_wrong_grantee_or_permission(self):
        plan = self._plan()
        for grantee, permission in (("omar", "media/read"),
                                    ("sara", "media/write"),
                                    ("omar", "media/write")):
            result = pl.check_permission(plan, grantee, permission,
                                         "media/read", at=T1)
            self.assertFalse(result["allowed"], msg=grantee)
            self.assertEqual(result["reason"], "no-grant")

    def test_check_rejects_not_yet_effective_grant(self):
        plan = pl.permission_log_plan(
            [_grant(granted_at="2026-12-10T00:00:00+00:00")])
        result = pl.check_permission(plan, "sara", "media/read",
                                     "media/read", at=T1)
        self.assertFalse(result["allowed"])
        self.assertEqual(result["reason"], "not-yet-effective")

    def test_check_at_expiry_boundary_is_expired(self):
        plan = pl.permission_log_plan(
            [_grant(expires_at="2026-12-09T12:00:00+00:00")])
        result = pl.check_permission(plan, "sara", "media/read",
                                     "media/read", at=T1)
        self.assertFalse(result["allowed"])
        self.assertEqual(result["reason"], "expired")


class RevokeTests(unittest.TestCase):
    def test_revoke_keeps_grant_as_revoked_entry(self):
        plan = pl.permission_log_plan([_grant(), _grant(grantee="omar")])
        new = pl.revoke(plan, "perm-001", "mina", note="no longer needed")
        self.assertEqual(len(new["grants"]), 2)
        self.assertEqual(new["grants"][0]["status"], "revoked")
        self.assertEqual(new["grants"][1]["status"], "active")
        self.assertEqual(new["revoked"], 1)
        self.assertEqual(new["active"], 1)
        self.assertEqual(len(new["trail"]), 3)
        self.assertEqual(new["trail"][-1]["action"], "revoke")
        self.assertEqual(new["trail"][-1]["by"], "mina")
        self.assertEqual(new["trail"][-1]["note"], "no longer needed")
        self.assertEqual(plan["grants"][0]["status"], "active")

    def test_revoke_by_non_granter_rejected(self):
        plan = pl.permission_log_plan([_grant()])
        with self.assertRaises(ValueError):
            pl.revoke(plan, "perm-001", "sara")

    def test_revoke_unknown_or_already_revoked_rejected(self):
        plan = pl.permission_log_plan([_grant()])
        with self.assertRaises(ValueError):
            pl.revoke(plan, "perm-999", "mina")
        revoked = pl.revoke(plan, "perm-001", "mina")
        with self.assertRaises(ValueError):
            pl.revoke(revoked, "perm-001", "mina")


class TrailTests(unittest.TestCase):
    def _plan(self):
        plan = pl.permission_log_plan([_grant(), _grant(grantee="omar")])
        return pl.revoke(plan, "perm-001", "mina")

    def test_trail_verifies_ok(self):
        plan = self._plan()
        check = pl.verify_trail(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["entries"], 3)
        self.assertEqual(check["bad"], [])
        self.assertEqual([e["seq"] for e in pl.audit_trail(plan)],
                         [1, 2, 3])
        self.assertEqual(pl.audit_trail(plan)[0]["prev_hash"], "0" * 64)

    def test_trail_detects_tampered_note(self):
        plan = self._plan()
        tampered = copy.deepcopy(plan)
        tampered["trail"][1]["note"] = "forged note"
        check = pl.verify_trail(tampered)
        self.assertFalse(check["ok"])
        self.assertIn(2, check["bad"])

    def test_trail_detects_tampered_hash_link(self):
        plan = self._plan()
        tampered = copy.deepcopy(plan)
        tampered["trail"][1]["prev_hash"] = "f" * 64
        check = pl.verify_trail(tampered)
        self.assertFalse(check["ok"])
        self.assertIn(2, check["bad"])

    def test_trail_detects_reordered_entries(self):
        plan = self._plan()
        tampered = copy.deepcopy(plan)
        tampered["trail"] = [tampered["trail"][1], tampered["trail"][0],
                             tampered["trail"][2]]
        self.assertFalse(pl.verify_trail(tampered)["ok"])

    def test_append_only_no_delete_path(self):
        plan = self._plan()
        self.assertFalse(hasattr(pl, "delete_grant"))
        self.assertFalse(hasattr(pl, "remove_grant"))
        self.assertFalse(hasattr(pl, "delete_entry"))
        self.assertEqual(len(plan["grants"]), 2)
        self.assertEqual(len(plan["trail"]), 3)

    def test_check_flags_tampered_trail_as_error(self):
        plan = self._plan()
        tampered = copy.deepcopy(plan)
        tampered["trail"][0]["by"] = "mallory"
        check = pl.permission_log_check(tampered, at=T1)
        self.assertFalse(check["ok"])
        self.assertEqual(check["findings"][0]["code"], "trail-tampered")

    def test_check_warns_on_expired_but_still_active(self):
        plan = pl.permission_log_plan(
            [_grant(expires_at="2026-12-05T00:00:00+00:00")])
        check = pl.permission_log_check(plan, at=T1)
        self.assertTrue(check["ok"])
        self.assertEqual(check["warnings"], 1)
        self.assertEqual(check["findings"][0]["code"], "grant-expired")


class ExportTests(unittest.TestCase):
    def _plan(self):
        plan = pl.permission_log_plan([_grant(), _grant(grantee="omar")])
        return pl.revoke(plan, "perm-001", "mina")

    def test_export_matches_evidence_bundle_structure(self):
        from white_rose import evidence_bundle as eb
        export = pl.export_evidence(self._plan(), at=T1)
        bundle_keys = {"capability", "kind", "item_count", "total_size",
                       "items", "checked", "ok_count", "missing",
                       "changed", "out_of_scope", "results", "errors",
                       "warnings", "ok", "findings", "text"}
        self.assertTrue(bundle_keys.issubset(export.keys()))
        self.assertEqual(export["capability"], "audit.permission_log")
        self.assertEqual(export["item_count"], 2)
        self.assertEqual(export["checked"], 2)
        self.assertEqual(export["ok_count"], 2)
        self.assertEqual(export["missing"], [])
        self.assertEqual(export["changed"], [])
        self.assertEqual(export["out_of_scope"], [])
        self.assertTrue(export["ok"])
        self.assertTrue(export["trail_ok"])
        self.assertEqual(export["trail_entries"], 3)
        item = export["items"][0]
        self.assertEqual(set(item.keys()),
                         {"path", "sha256", "size", "source", "scope"})
        self.assertEqual(item["path"], "media/read/perm-001.json")
        self.assertEqual(item["scope"], "media/read")
        self.assertEqual(item["source"], "permission-log:mina->sara")
        self.assertEqual(item["size"],
                         len(pl._canonical(export["grants"][0])))
        self.assertEqual(item["sha256"], hashlib.sha256(
            pl._canonical(export["grants"][0])).hexdigest())
        # البيان نفسه سليم كبنية evidence_bundle.
        eb.evidence_bundle_plan(export["items"])
        self.assertEqual(export["results"][0]["status"], "ok")
        self.assertIn("سجل صلاحيات", export["text"])

    def test_export_hash_matches_grant_content(self):
        plan = self._plan()
        export = pl.export_evidence(plan, at=T1)
        for item, grant in zip(export["items"], export["grants"]):
            self.assertEqual(
                item["sha256"],
                hashlib.sha256(pl._canonical(grant)).hexdigest())

    def test_export_fails_closed_on_tampered_trail(self):
        plan = self._plan()
        tampered = copy.deepcopy(plan)
        tampered["trail"][0]["by"] = "mallory"
        export = pl.export_evidence(tampered, at=T1)
        self.assertFalse(export["ok"])
        self.assertFalse(export["trail_ok"])
        codes = [f["code"] for f in export["findings"]]
        self.assertIn("trail-tampered", codes)
        self.assertGreater(export["errors"], 0)


class ReportHandlerTests(unittest.TestCase):
    def test_report_counts_and_text(self):
        plan = pl.permission_log_plan(
            [_grant(), _grant(grantee="omar",
                              expires_at="2026-12-05T00:00:00+00:00")])
        plan = pl.revoke(plan, "perm-001", "mina")
        report = pl.permission_log_report(plan, at=T1)
        self.assertEqual(report["capability"], "audit.permission_log")
        self.assertEqual(report["grant_count"], 2)
        self.assertEqual(report["active"], 1)
        self.assertEqual(report["revoked"], 1)
        self.assertEqual(report["expired"], 1)
        self.assertTrue(report["trail_ok"])
        self.assertTrue(report["ok"])
        self.assertIn("سجل صلاحيات: 2 إذن", report["text"])

    def test_handler_end_to_end(self):
        report = pl.HANDLERS["audit.permission_log"](
            {"grants": [_grant()], "at": T1})
        self.assertTrue(report["ok"])
        self.assertEqual(report["grant_count"], 1)

    def test_handler_rejects_missing_grants(self):
        with self.assertRaises(ValueError):
            pl.HANDLERS["audit.permission_log"]({})
        with self.assertRaises(ValueError):
            pl.HANDLERS["audit.permission_log"]("not a dict")

    def test_info_lists_capability(self):
        self.assertIn("audit.permission_log", pl.INFO)
        self.assertIn("grants", pl.INFO["audit.permission_log"][1])

    def test_demo_file_hash_recomputes(self):
        demo_path = os.path.join(
            os.path.dirname(__file__), "..", "examples",
            "permission_log_demo.json")
        with open(demo_path, encoding="utf-8") as handle:
            demo = json.load(handle)
        claimed = demo.pop("demo_sha256")
        canonical = json.dumps(demo, sort_keys=True, indent=2,
                               ensure_ascii=False).encode("utf-8")
        self.assertEqual(
            hashlib.sha256(canonical).hexdigest(), claimed)
        self.assertTrue(demo["report"]["ok"])
        self.assertTrue(demo["evidence"]["ok"])
        self.assertTrue(demo["trail_ok"])


if __name__ == "__main__":
    unittest.main()
