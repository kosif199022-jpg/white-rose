"""اختبارات حزمة الأدلة (white_rose.evidence_bundle).

ملفات الاختبار تركيبية وتُكتب في مجلد مؤقت داخل الاختبار؛
لا تعتمد على أي ملف خارجي.
"""
import hashlib
import os
import tempfile
import unittest

from white_rose import evidence_bundle as eb

CLIP = b"synthetic evidence bytes: clip frame 1, frame 2\n"
VOICE = b"synthetic evidence bytes: voice tone\n"
NOTE = "ملاحظة تركيبية للدليل\n".encode("utf-8")


def _digest(data):
    return hashlib.sha256(data).hexdigest()


class FixtureMixin:
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.allowed = os.path.join(self.dir, "allowed")
        os.mkdir(self.allowed)

    def tearDown(self):
        self.tmp.cleanup()

    def _write(self, name, data, root=None):
        path = os.path.join(root or self.allowed, name)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def _entries(self):
        return [
            {"path": "clip.mp4", "sha256": _digest(CLIP),
             "size": len(CLIP), "source": "synthetic:demo/clip",
             "scope": "."},
            {"path": "voice.wav", "sha256": _digest(VOICE),
             "size": len(VOICE), "source": "synthetic:demo/voice",
             "scope": "."},
            {"path": "note.txt", "sha256": _digest(NOTE),
             "size": len(NOTE), "source": "synthetic:demo/note",
             "scope": "."},
        ]

    def _make_all(self):
        self._write("clip.mp4", CLIP)
        self._write("voice.wav", VOICE)
        self._write("note.txt", NOTE)

    def _plan(self, entries=None):
        return eb.evidence_bundle_plan(entries or self._entries(),
                                       base_dir=self.allowed)


class PlanTests(FixtureMixin, unittest.TestCase):
    def test_valid_plan_keeps_items_and_totals(self):
        plan = self._plan()
        self.assertEqual(plan["kind"], "white-rose-evidence-bundle/1")
        self.assertEqual(plan["item_count"], 3)
        self.assertEqual(plan["total_size"],
                         len(CLIP) + len(VOICE) + len(NOTE))
        self.assertEqual(plan["items"][0]["source"],
                         "synthetic:demo/clip")
        self.assertEqual(plan["items"][1]["scope"], ".")
        self.assertEqual(plan["base_dir"], self.allowed)

    def test_plan_rejects_empty_and_non_list_entries(self):
        with self.assertRaises(ValueError):
            eb.evidence_bundle_plan([])
        with self.assertRaises(ValueError):
            eb.evidence_bundle_plan({"path": "x"})

    def test_plan_rejects_missing_fields(self):
        for field in ("sha256", "size", "source", "scope"):
            entries = self._entries()
            del entries[0][field]
            with self.assertRaises(ValueError, msg=field):
                eb.evidence_bundle_plan(entries, base_dir=self.allowed)

    def test_plan_rejects_bad_sha256(self):
        for bad in ("abc", "g" * 64, "0" * 63, "0" * 65, 1234, None):
            entries = self._entries()
            entries[0]["sha256"] = bad
            with self.assertRaises(ValueError, msg=repr(bad)):
                eb.evidence_bundle_plan(entries, base_dir=self.allowed)

    def test_plan_accepts_uppercase_sha256_as_lowercase(self):
        entries = self._entries()
        entries[0]["sha256"] = entries[0]["sha256"].upper()
        plan = eb.evidence_bundle_plan(entries, base_dir=self.allowed)
        self.assertEqual(plan["items"][0]["sha256"], _digest(CLIP))

    def test_plan_rejects_bad_size(self):
        for bad in (-1, 1.5, "54", True, None):
            entries = self._entries()
            entries[0]["size"] = bad
            with self.assertRaises(ValueError, msg=repr(bad)):
                eb.evidence_bundle_plan(entries, base_dir=self.allowed)

    def test_plan_rejects_bad_source_and_scope(self):
        for field, bad in (("source", ""), ("source", "   "),
                           ("source", "x" * 201),
                           ("source", "bad\x01label"),
                           ("scope", ""), ("scope", None)):
            entries = self._entries()
            entries[0][field] = bad
            with self.assertRaises(ValueError, msg="%s=%r" % (field, bad)):
                eb.evidence_bundle_plan(entries, base_dir=self.allowed)

    def test_plan_rejects_duplicate_path_after_normalization(self):
        entries = self._entries()
        entries.append({"path": "./clip.mp4", "sha256": _digest(CLIP),
                        "size": len(CLIP), "source": "synthetic:dup",
                        "scope": "."})
        with self.assertRaises(ValueError):
            eb.evidence_bundle_plan(entries, base_dir=self.allowed)

    def test_plan_rejects_absolute_path_outside_scope(self):
        outside = os.path.join(self.dir, "outside.txt")
        entries = [{"path": outside, "sha256": _digest(NOTE),
                    "size": len(NOTE), "source": "synthetic:out",
                    "scope": self.allowed}]
        with self.assertRaises(ValueError):
            eb.evidence_bundle_plan(entries, base_dir=self.allowed)

    def test_plan_accepts_absolute_path_inside_scope(self):
        inside = os.path.join(self.allowed, "clip.mp4")
        entries = [{"path": inside, "sha256": _digest(CLIP),
                    "size": len(CLIP), "source": "synthetic:in",
                    "scope": self.allowed}]
        plan = eb.evidence_bundle_plan(entries, base_dir=self.allowed)
        self.assertEqual(plan["item_count"], 1)

    def test_plan_rejects_dotdot_escape_from_scope(self):
        entries = self._entries()
        entries[0]["path"] = "../outside.txt"
        with self.assertRaises(ValueError):
            eb.evidence_bundle_plan(entries, base_dir=self.allowed)

    def test_plan_resolves_relative_scope_under_base_dir(self):
        sub = os.path.join(self.allowed, "sub")
        os.mkdir(sub)
        entries = [{"path": "sub/clip.mp4", "sha256": _digest(CLIP),
                    "size": len(CLIP), "source": "synthetic:sub",
                    "scope": "sub"}]
        plan = eb.evidence_bundle_plan(entries, base_dir=self.allowed)
        self.assertEqual(plan["item_count"], 1)

    def test_plan_does_not_read_disk(self):
        plan = self._plan()
        self.assertTrue(eb.evidence_bundle_check(plan)["ok"])
        self.assertFalse(os.path.exists(
            os.path.join(self.allowed, "clip.mp4")))


class VerifyTests(FixtureMixin, unittest.TestCase):
    def test_verify_all_ok(self):
        self._make_all()
        verification = eb.evidence_bundle_verify(self._plan())
        self.assertTrue(verification["ok"])
        self.assertEqual(verification["ok_count"], 3)
        self.assertEqual(verification["missing"], [])
        self.assertEqual(verification["changed"], [])
        self.assertEqual(verification["out_of_scope"], [])
        self.assertEqual(verification["results"][0]["detail"], "match")

    def test_verify_detects_missing_file(self):
        self._write("clip.mp4", CLIP)
        verification = eb.evidence_bundle_verify(self._plan())
        self.assertFalse(verification["ok"])
        self.assertEqual(verification["missing"],
                         ["voice.wav", "note.txt"])
        self.assertEqual(verification["results"][1]["status"], "missing")
        self.assertIsNone(verification["results"][1]["actual_sha256"])

    def test_verify_detects_changed_hash_and_size(self):
        self._make_all()
        self._write("voice.wav", VOICE + b"tampered")
        verification = eb.evidence_bundle_verify(self._plan())
        self.assertFalse(verification["ok"])
        self.assertEqual(verification["changed"], ["voice.wav"])
        self.assertEqual(verification["results"][1]["detail"],
                         "size-mismatch+hash-mismatch")

    def test_verify_detects_hash_only_change(self):
        self._make_all()
        same_len = VOICE[:-1] + b"X"
        self.assertEqual(len(same_len), len(VOICE))
        self._write("voice.wav", same_len)
        verification = eb.evidence_bundle_verify(self._plan())
        self.assertEqual(verification["results"][1]["detail"],
                         "hash-mismatch")

    def test_verify_out_of_scope_under_other_base_dir(self):
        self._make_all()
        other = os.path.join(self.dir, "other")
        os.mkdir(other)
        self._write("clip.mp4", CLIP, root=other)
        plan = eb.evidence_bundle_plan(
            [{"path": "clip.mp4", "sha256": _digest(CLIP),
              "size": len(CLIP), "source": "synthetic:clip",
              "scope": self.allowed}],
            base_dir=self.allowed)
        verification = eb.evidence_bundle_verify(plan, base_dir=other)
        self.assertFalse(verification["ok"])
        self.assertEqual(verification["out_of_scope"], ["clip.mp4"])
        self.assertEqual(verification["results"][0]["status"],
                         "out-of-scope")

    def test_verify_rejects_wrong_plan_and_base_dir(self):
        with self.assertRaises(ValueError):
            eb.evidence_bundle_verify({"kind": "nope", "items": []})
        with self.assertRaises(ValueError):
            eb.evidence_bundle_verify(self._plan(), base_dir="")


class CheckReportTests(FixtureMixin, unittest.TestCase):
    def test_check_clean_plan_without_verification(self):
        check = eb.evidence_bundle_check(self._plan())
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)
        self.assertEqual(check["findings"], [])

    def test_check_reports_all_three_error_kinds(self):
        self._make_all()
        self._write("voice.wav", VOICE + b"x")
        plan = self._plan()
        verification = eb.evidence_bundle_verify(plan)
        check = eb.evidence_bundle_check(plan, verification)
        self.assertFalse(check["ok"])
        codes = [f["code"] for f in check["findings"]]
        self.assertIn("changed-file", codes)
        self.assertEqual(check["errors"], len(check["findings"]))

    def test_check_out_of_scope_is_error(self):
        other = os.path.join(self.dir, "other")
        os.mkdir(other)
        plan = eb.evidence_bundle_plan(
            [{"path": "clip.mp4", "sha256": _digest(CLIP),
              "size": len(CLIP), "source": "synthetic:clip",
              "scope": self.allowed}],
            base_dir=self.allowed)
        verification = eb.evidence_bundle_verify(plan, base_dir=other)
        check = eb.evidence_bundle_check(plan, verification)
        self.assertFalse(check["ok"])
        self.assertEqual(check["findings"][0]["code"], "out-of-scope")

    def test_report_end_to_end_ok(self):
        self._make_all()
        report = eb.evidence_bundle_report(self._plan())
        self.assertEqual(report["capability"], "audit.evidence_bundle")
        self.assertTrue(report["ok"])
        self.assertEqual(report["checked"], 3)
        self.assertIn("حزمة أدلة", report["text"])
        self.assertIn("تُسلَّم", report["text"])

    def test_report_text_lists_findings(self):
        verification = eb.evidence_bundle_verify(self._plan())
        text = eb.evidence_bundle_text(self._plan(), verification)
        self.assertIn("ممنوعة التسليم", text)
        self.assertIn("[missing-file]", text)

    def test_report_rejects_wrong_verification(self):
        with self.assertRaises(ValueError):
            eb.evidence_bundle_report(
                self._plan(), verification={"kind": "nope"})


class HandlerTests(FixtureMixin, unittest.TestCase):
    def test_handler_end_to_end(self):
        self._make_all()
        report = eb.HANDLERS["audit.evidence_bundle"](
            {"entries": self._entries(), "base_dir": self.allowed})
        self.assertTrue(report["ok"])
        self.assertEqual(report["ok_count"], 3)

    def test_handler_rejects_missing_entries(self):
        with self.assertRaises(ValueError):
            eb.HANDLERS["audit.evidence_bundle"]({})
        with self.assertRaises(ValueError):
            eb.HANDLERS["audit.evidence_bundle"]("not a dict")

    def test_info_lists_capability(self):
        self.assertIn("audit.evidence_bundle", eb.INFO)
        self.assertIn("entries", eb.INFO["audit.evidence_bundle"][1])


if __name__ == "__main__":
    unittest.main()
