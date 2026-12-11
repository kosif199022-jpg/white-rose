"""Qualification distinguishes registration from native output consumed by the pen."""
from pathlib import Path
import json
import shutil
import tempfile
import unittest
from unittest.mock import patch
from living_pen import workforce_proof as proof

class ProofTests(unittest.TestCase):
    def test_complete_inventory_is_not_a_qualification(self):
        result=proof.inventory()
        names={r["name"] for r in result["entries"]}
        self.assertEqual(result["candidate_count"],len(names))
        self.assertTrue({"Lua","Wenyan","HSP","Paper.js","FFmpeg","Blender","GLSL"}<=names)
        self.assertFalse(any(r["verification"].startswith("verified_") for r in result["entries"]))

    def test_native_fallback_never_passes(self):
        with tempfile.TemporaryDirectory() as d, patch.object(
            proof.language_workers,"plan",return_value=({},{"executed":"python","fallback":True})):
            r=proof.qualify(["JavaScript"],out=Path(d)/"report",approved=True)
            rows={x["name"]:x for x in r["entries"]}
            self.assertEqual(rows["JavaScript"]["verification"],"unavailable")
            self.assertNotIn("artifact_sha256",rows["JavaScript"])

    def test_python_worker_consumed_and_hashed(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"report"
            r=proof.qualify(["Python"],out=out,approved=True)
            rows={x["name"]:x for x in r["entries"]}
            self.assertEqual(rows["Python"]["verification"],"verified_png")
            self.assertEqual(r["summary"]["verified_png"],1)
            self.assertEqual(rows["Wenyan"]["verification"],"not_selected")
            self.assertTrue((out/"python.png").read_bytes().startswith(b"\x89PNG"))
            self.assertEqual(json.loads((out/"verification.json").read_text())["schema"],r["schema"])
            with self.assertRaises(FileExistsError):
                proof.qualify(["Python"],out=out,approved=True)

    def test_no_explicit_run_no_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"nothing"
            with self.assertRaises(PermissionError):
                proof.qualify(["Python"],out=out,approved=False)
            self.assertFalse(out.exists())

    @unittest.skipUnless(shutil.which("node"),"native Node unavailable")
    def test_javascript_is_native(self):
        with tempfile.TemporaryDirectory() as d:
            r=proof.qualify(["JavaScript"],out=Path(d)/"j",approved=True)
            row=next(x for x in r["entries"] if x["name"]=="JavaScript")
            self.assertEqual(row["verification"],"verified_png")
            self.assertEqual(row["executed"],"javascript")
