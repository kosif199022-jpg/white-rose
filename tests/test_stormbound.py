import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from white_rose import advisor, language_layers as ll, language_pack, languages
from white_rose.drawing import ink_schema


class StormboundTests(unittest.TestCase):
    def test_lesson_routing(self):
        for brief in ["تنين يهاجم دب في المطر", "dragon lunge", "Stormbound"]:
            self.assertEqual(advisor.advise({"brief": brief})["production_lessons"][0]["id"],
                             "WR-STORMBOUND-01")
        self.assertNotIn("production_lessons", advisor.advise({"brief": "quiet landscape"}))

    def test_host_path_never_from_scene(self):
        with mock.patch.dict(os.environ, {"WHITE_ROSE_RUBY": "relative/ruby"}):
            self.assertIsNone(ll._runtime("ruby", "ruby"))
        with self.assertRaises(ValueError):
            ll.make_scene({"width": 180, "height": 320,
                           "layers": [dict(language="python", seed=5, exe="python")]}, ".")

    def test_go_name_collision(self):
        with mock.patch.object(ll, "_candidates", return_value=["wrong", "sdk"]), \
             mock.patch.object(ll, "_run", side_effect=[ValueError("not Go"), b"go version go1.23.0 linux/amd64\n"]):
            self.assertEqual(ll._go_compiler("wrong", ".")[0], "sdk")
        with mock.patch.object(ll, "_candidates", return_value=["wrong"]), \
             mock.patch.object(ll, "_run", return_value=b"Board game"):
            with self.assertRaisesRegex(ValueError, "WHITE_ROSE_GO"):
                ll._go_compiler("wrong", ".")

    def test_timeout_does_not_abort_inventory(self):
        with mock.patch.object(ll, "make_scene", side_effect=subprocess.TimeoutExpired("worker", 5)):
            result = languages.states(dict(test=True, languages=["python"]))
        self.assertEqual(result["counts"], {"failed": 1})

    def test_no_implicit_worker_execution(self):
        with mock.patch.object(ll, "_run", side_effect=AssertionError("executed")):
            self.assertNotIn("tested_ok", languages.states({})["counts"])

    def test_real_pack_hd_and_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "pack"
            report = language_pack.bake(folder, ["python"])
            self.assertTrue(report["complete"])
            self.assertEqual(report["grid"], [480, 270])
            self.assertEqual(report["scale_xy"], [4, 4])
            record = report["batches"][0]
            data = (folder / record["file"]).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), record["sha256"])
            ink_schema(json.loads(data))
            with self.assertRaises(FileExistsError):
                language_pack.bake(folder, ["python"])

    def test_partial_pack_preserves_order_and_limits(self):
        def scene(spec, tmp):
            lang = spec["layers"][0]["language"]
            if lang == "go":
                raise ValueError("missing SDK")
            stroke = dict(points=[[1, 1]], color="#010203", radius=1)
            return {"strokes": [stroke] * 26}, [{"language": lang, "strokes": 26}]

        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(ll, "_runtime", return_value="mock"), \
             mock.patch.object(ll, "make_scene", side_effect=scene):
            r = language_pack.bake(Path(tmp) / "pack", ["c", "go", "ruby", "java", "perl"])
        self.assertFalse(r["complete"])
        self.assertEqual([x["strokes"] for x in r["batches"]], [78, 26])
        self.assertEqual(r["workers"][1]["state"], "failed")
        self.assertEqual(r["workers"][-1]["first_stroke"], 0)


if __name__ == "__main__":
    unittest.main()
