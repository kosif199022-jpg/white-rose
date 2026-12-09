"""اختبارات بيان وسائط نسخ الإنتاج (white_rose.media_manifest).

ملفات الاختبار تركيبية وتُكتب في مجلد مؤقت داخل الاختبار؛
لا تعتمد على أي ملف خارجي.
"""
import hashlib
import os
import tempfile
import unittest

from white_rose import media_manifest as mm

VIDEO = b"synthetic video bytes: frame 1, frame 2, frame 3\n"
AUDIO = b"synthetic audio bytes: tone tone tone\n"
CAPTION = "سطر تركيبي للاختبار\n".encode("utf-8")


def _digest(data):
    return hashlib.sha256(data).hexdigest()


class FixtureMixin:
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _write(self, name, data):
        path = os.path.join(self.dir, name)
        with open(path, "wb") as handle:
            handle.write(data)
        return path

    def _entries(self):
        return [
            {"path": "clip.mp4", "role": "video",
             "sha256": _digest(VIDEO), "size": len(VIDEO)},
            {"path": "voice.wav", "role": "audio",
             "sha256": _digest(AUDIO), "size": len(AUDIO)},
            {"path": "caption.srt", "role": "caption",
             "sha256": _digest(CAPTION), "size": len(CAPTION)},
        ]

    def _make_all(self):
        self._write("clip.mp4", VIDEO)
        self._write("voice.wav", AUDIO)
        self._write("caption.srt", CAPTION)


class PlanTests(FixtureMixin, unittest.TestCase):
    def test_valid_plan_keeps_entries_and_totals(self):
        plan = mm.media_manifest_plan(self._entries())
        self.assertEqual(plan["kind"], "white-rose-media-manifest/1")
        self.assertEqual(plan["file_count"], 3)
        self.assertEqual(plan["total_size"],
                         len(VIDEO) + len(AUDIO) + len(CAPTION))
        self.assertEqual(plan["files"][0]["role"], "video")
        self.assertEqual(plan["files"][1]["sha256"], _digest(AUDIO))

    def test_uppercase_hash_is_normalised(self):
        entries = self._entries()
        entries[0]["sha256"] = entries[0]["sha256"].upper()
        plan = mm.media_manifest_plan(entries)
        self.assertEqual(plan["files"][0]["sha256"], _digest(VIDEO))

    def test_malformed_hash_rejected(self):
        entries = self._entries()
        entries[0]["sha256"] = "not-a-hash"
        with self.assertRaises(ValueError):
            mm.media_manifest_plan(entries)

    def test_short_hash_rejected(self):
        entries = self._entries()
        entries[1]["sha256"] = "ab" * 16
        with self.assertRaises(ValueError):
            mm.media_manifest_plan(entries)

    def test_missing_hash_rejected(self):
        entries = self._entries()
        del entries[2]["sha256"]
        with self.assertRaises(ValueError):
            mm.media_manifest_plan(entries)

    def test_negative_size_rejected(self):
        entries = self._entries()
        entries[0]["size"] = -1
        with self.assertRaises(ValueError):
            mm.media_manifest_plan(entries)

    def test_empty_entries_rejected(self):
        with self.assertRaises(ValueError):
            mm.media_manifest_plan([])

    def test_duplicate_path_rejected(self):
        entries = self._entries()
        entries.append(dict(entries[0]))
        with self.assertRaises(ValueError):
            mm.media_manifest_plan(entries)

    def test_missing_role_rejected(self):
        entries = self._entries()
        del entries[0]["role"]
        with self.assertRaises(ValueError):
            mm.media_manifest_plan(entries)


class VerifyTests(FixtureMixin, unittest.TestCase):
    def test_clean_manifest_verifies_and_ships(self):
        self._make_all()
        plan = mm.media_manifest_plan(self._entries(),
                                      base_dir=self.dir)
        report = mm.media_manifest_report(plan)
        self.assertEqual(report["capability"], "edit.media_manifest")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["ok_count"], 3)
        self.assertEqual(report["missing"], [])
        self.assertEqual(report["changed"], [])
        self.assertEqual(report["extra"], [])
        self.assertTrue(all(r["status"] == "ok"
                            for r in report["results"]))
        self.assertIn("3 ملف", report["text"])
        self.assertIn("يُسلَّم", report["text"])

    def test_changed_file_detected(self):
        self._make_all()
        plan = mm.media_manifest_plan(self._entries(),
                                      base_dir=self.dir)
        self._write("voice.wav", AUDIO + b"tampered")
        report = mm.media_manifest_report(plan)
        self.assertFalse(report["ok"])
        self.assertEqual(report["changed"], ["voice.wav"])
        changed = [r for r in report["results"]
                   if r["path"] == "voice.wav"][0]
        self.assertEqual(changed["status"], "changed")
        self.assertIn("hash-mismatch", changed["detail"])
        self.assertIn("size-mismatch", changed["detail"])
        self.assertTrue(any(f["code"] == "changed-file"
                            for f in report["findings"]))

    def test_wellformed_wrong_hash_detected_as_changed(self):
        self._make_all()
        entries = self._entries()
        entries[0]["sha256"] = _digest(b"different bytes")
        plan = mm.media_manifest_plan(entries, base_dir=self.dir)
        report = mm.media_manifest_report(plan)
        self.assertFalse(report["ok"])
        self.assertEqual(report["changed"], ["clip.mp4"])

    def test_missing_file_detected(self):
        self._make_all()
        plan = mm.media_manifest_plan(self._entries(),
                                      base_dir=self.dir)
        os.remove(os.path.join(self.dir, "caption.srt"))
        report = mm.media_manifest_report(plan)
        self.assertFalse(report["ok"])
        self.assertEqual(report["missing"], ["caption.srt"])
        self.assertEqual(report["ok_count"], 2)
        missing = [r for r in report["results"]
                   if r["path"] == "caption.srt"][0]
        self.assertEqual(missing["status"], "missing")
        self.assertIsNone(missing["actual_sha256"])
        self.assertIsNone(missing["actual_size"])
        self.assertTrue(any(f["code"] == "missing-file"
                            for f in report["findings"]))
        self.assertIn("ممنوع التسليم", report["text"])

    def test_extra_file_is_warning_not_error(self):
        self._make_all()
        plan = mm.media_manifest_plan(self._entries(),
                                      base_dir=self.dir)
        verification = mm.media_manifest_verify(
            plan, present=["clip.mp4", "voice.wav", "caption.srt",
                           "leftover.tmp"])
        self.assertEqual(verification["extra"], ["leftover.tmp"])
        check = mm.media_manifest_check(plan, verification)
        self.assertTrue(check["ok"])
        self.assertEqual(check["warnings"], 1)
        self.assertTrue(any(f["code"] == "extra-file"
                            for f in check["findings"]))

    def test_no_present_means_no_extra_guessing(self):
        self._make_all()
        self._write("unlisted.tmp", b"not in the manifest")
        plan = mm.media_manifest_plan(self._entries(),
                                      base_dir=self.dir)
        verification = mm.media_manifest_verify(plan)
        self.assertEqual(verification["extra"], [])
        self.assertTrue(verification["ok"])

    def test_check_without_verification_is_plan_only(self):
        plan = mm.media_manifest_plan(self._entries())
        check = mm.media_manifest_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["findings"], [])


class HandlerAndInfoTests(FixtureMixin, unittest.TestCase):
    def test_handler_registered_and_runs(self):
        self._make_all()
        result = mm.HANDLERS["edit.media_manifest"](
            {"entries": self._entries(), "base_dir": self.dir})
        self.assertEqual(result["capability"], "edit.media_manifest")
        self.assertTrue(result["ok"])
        self.assertEqual(result["file_count"], 3)

    def test_handler_with_present_flags_extra(self):
        self._make_all()
        result = mm.HANDLERS["edit.media_manifest"](
            {"entries": self._entries(), "base_dir": self.dir,
             "present": ["clip.mp4", "voice.wav", "caption.srt",
                         "extra.bin"]})
        self.assertTrue(result["ok"])
        self.assertEqual(result["extra"], ["extra.bin"])
        self.assertEqual(result["warnings"], 1)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            mm.HANDLERS["edit.media_manifest"]({})
        with self.assertRaises(ValueError):
            mm.HANDLERS["edit.media_manifest"]({"entries": []})

    def test_info_names_capability(self):
        self.assertIn("edit.media_manifest", mm.INFO)
        purpose, inputs = mm.INFO["edit.media_manifest"]
        self.assertIn("بيان", purpose)
        self.assertEqual(inputs, "entries, base_dir?, present?")


if __name__ == "__main__":
    unittest.main()
