"""render.languages / render.language_layers: every bundled language worker
exposed as a capability; a language is called working only after it ran."""
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from white_rose import core, language_layers, languages


class LanguageCapabilityTests(unittest.TestCase):
    def test_registered_and_planned(self):
        self.assertIn("render.languages", core.HANDLERS)
        self.assertIn("render.language_layers", core.HANDLERS)
        ids = [s["id"] for s in core.plan("enable all programming languages")["steps"]]
        self.assertIn("render.languages", ids)

    def test_lists_all_twenty_languages_without_running(self):
        with mock.patch.object(language_layers, "_run", side_effect=AssertionError("ran")):
            out = languages.states({})
        self.assertEqual(out["total"], len(language_layers.WORKERS))
        self.assertEqual({r["language"] for r in out["languages"]}, set(language_layers.WORKERS))
        self.assertNotIn("tested_ok", out["counts"])

    def test_missing_runtime_is_not_claimed(self):
        with mock.patch.object(language_layers, "_runtime", return_value=None):
            out = languages.states({"test": True, "languages": ["go", "ruby"]})
        self.assertEqual([r["state"] for r in out["languages"]], ["missing_or_not_on_path"] * 2)

    def test_failed_worker_is_reported(self):
        with mock.patch.object(language_layers, "_runtime", return_value="/bin/false"), \
                mock.patch.object(language_layers, "make_scene", side_effect=ValueError("bad output")):
            out = languages.states({"test": True, "languages": ["perl"]})
        self.assertEqual(out["languages"][0]["state"], "failed")
        self.assertIn("bad output", out["languages"][0]["error"])

    @unittest.skipUnless(shutil.which("python3") or shutil.which("python"), "requires Python on PATH")
    def test_python_worker_really_runs(self):
        out = languages.states({"test": True, "languages": ["python"], "seed": 5})
        row = out["languages"][0]
        self.assertEqual(row["state"], "tested_ok", row)
        self.assertGreater(row["strokes"], 0)
        self.assertEqual(row["stroke_sha256"], languages.states(
            {"test": True, "languages": ["python"], "seed": 5})["languages"][0]["stroke_sha256"])

    def test_bad_payloads(self):
        for bad in ({"languages": ["cobol"]}, {"test": "yes"}, {"seed": -1}, {"other": 1}):
            with self.assertRaises(ValueError):
                languages.states(bad)
        for bad in ({}, {"scene": {}, "mp4": True}, {"scene": {}, "fps": 5}):
            with self.assertRaises(ValueError):
                languages.layers(bad)

    @unittest.skipUnless(shutil.which("python3") or shutil.which("python"), "requires Python on PATH")
    def test_layers_write_scene(self):
        with tempfile.TemporaryDirectory() as tmp:
            scene = {"width": 180, "height": 320, "layers": [{"language": "python", "seed": 2}]}
            out = languages.layers({"scene": scene, "out_dir": str(Path(tmp) / "s")})
            self.assertTrue(Path(out["scene"]).is_file())
            self.assertEqual(out["workers"][0]["language"], "python")
            again = languages.layers({"scene": scene})
            self.assertEqual(out["scene_sha256"], again["scene_sha256"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe")
                         and (shutil.which("python3") or shutil.which("python")), "requires FFmpeg")
    def test_layers_mp4(self):
        with tempfile.TemporaryDirectory() as tmp:
            scene = {"width": 180, "height": 320, "layers": [{"language": "python", "seed": 2}]}
            out = core.execute("render.language_layers", {"scene": scene, "out_dir": str(Path(tmp) / "m"),
                                                         "mp4": True, "frames": 12})["result"]
            self.assertGreater(Path(out["mp4"]).stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
