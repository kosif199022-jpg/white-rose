"""اختبارات باني حزم القدرات (white_rose.cap_pack)."""
import copy
import hashlib
import unittest

from white_rose import cap_pack


def _record_hash(text):
    """هاش سجل تركيبي — مادة اختبار فقط."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


CAPS = [
    {"id": "think.demo_one", "description": "قدرة تركيبية أولى",
     "module": "demo_one",
     "record_hash": _record_hash("demo-one-record")},
    {"id": "edit.demo_two", "description": "قدرة تركيبية ثانية",
     "module": "demo_two",
     "record_hash": _record_hash("demo-two-record")},
    {"id": "text.demo_three", "description": "قدرة تركيبية ثالثة",
     "module": "demo_three",
     "record_hash": _record_hash("demo-three-record")},
]

NAME = "حزمة تجريبية تركيبية"
VERSION = "0.1.0"
DESCRIPTION = "حزمة تركيبية لاختبار باني حزم القدرات"
CREATED_AT = "2026-12-09T05:00:00+00:00"


def _plan():
    return cap_pack.cap_pack_plan(NAME, VERSION, DESCRIPTION, CAPS,
                                  created_at=CREATED_AT)


class BuildTests(unittest.TestCase):
    def test_valid_pack_builds_and_verifies(self):
        pack = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                       CAPS, created_at=CREATED_AT)
        self.assertEqual(pack["kind"], cap_pack.CAP_PACK_KIND)
        self.assertEqual(pack["name"], NAME)
        self.assertEqual(pack["version"], VERSION)
        self.assertEqual(pack["created_at"], CREATED_AT)
        self.assertEqual(len(pack["capabilities"]), 3)
        self.assertEqual(len(pack["manifest"]["capabilities"]), 3)
        self.assertEqual(pack["manifest"]["version"], VERSION)
        self.assertEqual(len(pack["pack_hash"]), 64)
        for cap in pack["capabilities"]:
            self.assertEqual(
                pack["manifest"]["capabilities"][cap["id"]],
                cap["hash"])
        result = cap_pack.verify_cap_pack(pack, CAPS)
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], 0)

    def test_build_is_deterministic(self):
        first = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                        CAPS, created_at=CREATED_AT)
        second = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                         CAPS, created_at=CREATED_AT)
        self.assertEqual(first, second)
        self.assertEqual(first["pack_hash"], second["pack_hash"])

    def test_capability_hash_depends_on_record(self):
        pack = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                       CAPS, created_at=CREATED_AT)
        changed = copy.deepcopy(CAPS)
        changed[0] = dict(changed[0])
        changed[0]["record_hash"] = _record_hash("other-record")
        other = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                        changed, created_at=CREATED_AT)
        self.assertNotEqual(pack["capabilities"][0]["hash"],
                            other["capabilities"][0]["hash"])
        self.assertNotEqual(pack["pack_hash"], other["pack_hash"])

    def test_report_and_text(self):
        report = cap_pack.cap_pack_report(_plan())
        self.assertEqual(report["capability"], "think.cap_pack")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["capability_count"], 3)
        self.assertIn("3 قدرة", report["text"])
        self.assertIn("تُسلَّم", report["text"])


class TamperTests(unittest.TestCase):
    def test_changed_capability_hash_detected(self):
        pack = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                       CAPS, created_at=CREATED_AT)
        tampered = copy.deepcopy(pack)
        tampered["capabilities"][1]["description"] = "وصف مبدَّل"
        result = cap_pack.verify_cap_pack(tampered, CAPS)
        self.assertFalse(result["ok"])
        self.assertTrue(any(f["code"] == "hash-mismatch"
                            for f in result["findings"]))

    def test_changed_record_hash_detected(self):
        pack = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                       CAPS, created_at=CREATED_AT)
        tampered = copy.deepcopy(pack)
        tampered["capabilities"][0]["record_hash"] = _record_hash(
            "forged-record")
        result = cap_pack.verify_cap_pack(tampered, CAPS)
        self.assertFalse(result["ok"])
        self.assertTrue(any(f["code"] == "hash-mismatch"
                            for f in result["findings"]))

    def test_missing_capability_detected(self):
        pack = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                       CAPS, created_at=CREATED_AT)
        result = cap_pack.verify_cap_pack(pack, CAPS + [
            {"id": "think.demo_missing",
             "description": "قدرة متوقعة غائبة",
             "module": "demo_missing",
             "record_hash": _record_hash("missing-record")}])
        self.assertFalse(result["ok"])
        self.assertTrue(any(f["code"] == "capability-missing"
                            for f in result["findings"]))

    def test_removed_capability_detected(self):
        pack = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                       CAPS, created_at=CREATED_AT)
        pruned = copy.deepcopy(pack)
        pruned["capabilities"] = pruned["capabilities"][:2]
        result = cap_pack.verify_cap_pack(pruned, CAPS)
        self.assertFalse(result["ok"])
        self.assertTrue(any(f["code"] == "capability-missing"
                            for f in result["findings"]))

    def test_tampered_pack_hash_detected(self):
        pack = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                       CAPS, created_at=CREATED_AT)
        tampered = copy.deepcopy(pack)
        tampered["pack_hash"] = "0" * 64
        result = cap_pack.verify_cap_pack(tampered)
        self.assertFalse(result["ok"])
        self.assertTrue(any(f["code"] == "pack-hash-mismatch"
                            for f in result["findings"]))


class VersionTests(unittest.TestCase):
    def test_inconsistent_version_rejected(self):
        pack = cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION,
                                       CAPS, created_at=CREATED_AT)
        tampered = copy.deepcopy(pack)
        tampered["manifest"]["version"] = "0.2.0"
        result = cap_pack.verify_cap_pack(tampered)
        self.assertFalse(result["ok"])
        self.assertTrue(any(f["code"] == "version-mismatch"
                            for f in result["findings"]))

    def test_bad_version_rejected_at_build(self):
        with self.assertRaises(ValueError):
            cap_pack.build_cap_pack(NAME, "0.1", DESCRIPTION, CAPS,
                                    created_at=CREATED_AT)
        with self.assertRaises(ValueError):
            cap_pack.build_cap_pack(NAME, "v0.1.0", DESCRIPTION, CAPS,
                                    created_at=CREATED_AT)

    def test_version_mismatch_in_plan_check(self):
        plan = _plan()
        plan["manifest"] = dict(plan["manifest"])
        plan["manifest"]["version"] = "9.9.9"
        check = cap_pack.cap_pack_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "version-mismatch"
                            for f in check["findings"]))


class EmptyAndDuplicateTests(unittest.TestCase):
    def test_empty_pack_rejected(self):
        with self.assertRaises(ValueError):
            cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION, [],
                                    created_at=CREATED_AT)
        check = cap_pack.cap_pack_check(
            cap_pack.cap_pack_plan(NAME, VERSION, DESCRIPTION, [],
                                   created_at=CREATED_AT))
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "empty-pack"
                            for f in check["findings"]))

    def test_duplicate_capability_id_rejected(self):
        dup = CAPS + [dict(CAPS[0])]
        with self.assertRaises(ValueError):
            cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION, dup,
                                    created_at=CREATED_AT)

    def test_bad_record_hash_rejected(self):
        bad = copy.deepcopy(CAPS)
        bad[0] = dict(bad[0])
        bad[0]["record_hash"] = "not-a-sha256"
        with self.assertRaises(ValueError):
            cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION, bad,
                                    created_at=CREATED_AT)

    def test_missing_field_rejected(self):
        bad = copy.deepcopy(CAPS)
        bad[1] = {"id": "edit.demo_two",
                  "description": "بلا وحدة ولا هاش"}
        with self.assertRaises(ValueError):
            cap_pack.build_cap_pack(NAME, VERSION, DESCRIPTION, bad,
                                    created_at=CREATED_AT)

    def test_verify_bad_pack_rejected(self):
        result = cap_pack.verify_cap_pack({"kind": "nope"})
        self.assertFalse(result["ok"])
        self.assertTrue(any(f["code"] == "bad-pack"
                            for f in result["findings"]))


class HandlerTests(unittest.TestCase):
    def test_handler_registered_and_runs(self):
        result = cap_pack.HANDLERS["think.cap_pack"](
            {"name": NAME, "version": VERSION,
             "description": DESCRIPTION, "capabilities": CAPS,
             "created_at": CREATED_AT})
        self.assertEqual(result["capability"], "think.cap_pack")
        self.assertTrue(result["ok"])
        self.assertEqual(result["capability_count"], 3)
        self.assertEqual(result["pack"]["pack_hash"],
                         cap_pack.build_cap_pack(
                             NAME, VERSION, DESCRIPTION, CAPS,
                             created_at=CREATED_AT)["pack_hash"])

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            cap_pack.HANDLERS["think.cap_pack"]({})
        with self.assertRaises(ValueError):
            cap_pack.HANDLERS["think.cap_pack"]({"name": NAME})

    def test_info_names_capability(self):
        self.assertIn("think.cap_pack", cap_pack.INFO)
        purpose, inputs = cap_pack.INFO["think.cap_pack"]
        self.assertIn("حزمة", purpose)
        self.assertIn("capabilities", inputs)


if __name__ == "__main__":
    unittest.main()
