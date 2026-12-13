import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_pen import workforce_b5_interpreters as worker, workforce_proof


class InterpreterProbes(unittest.TestCase):
    def test_wrong_data_cannot_pass_oracle(self):
        with self.assertRaises(ValueError):
            worker.validate(json.dumps([[0, 0]] * 17).encode())

    def test_missing_trusted_profile(self):
        with TemporaryDirectory() as d:
            for name in worker.NAMES:
                with self.subTest(name=name), self.assertRaises(FileNotFoundError):
                    worker.geometry(name, Path(d), None)

    def test_clojure_probe_loads_clojure_string(self):
        # Regression: the Clojure probe calls clojure.string/join, so the
        # namespace must be loaded first or selecting Clojure fails at
        # runtime ("No such namespace: clojure.string").
        _filename, source = worker.SOURCES["Clojure"]
        self.assertIn("(require 'clojure.string)", source)
        self.assertLess(source.index("(require 'clojure.string)"),
                        source.index("clojure.string/join"))

    @unittest.skipUnless(os.environ.get("LIVING_PEN_INTERPRETER_PROFILE"),
                         "pinned optional interpreters not supplied")
    def test_native_receipts_pass_real_living_pen_raster(self):
        profiles = Path(os.environ["LIVING_PEN_INTERPRETER_PROFILE"])
        for name in worker.NAMES:
            with self.subTest(name=name), TemporaryDirectory() as d:
                root = Path(d)
                points, meta = worker.geometry(name, root, profiles)
                png = root/"proof.png"
                receipt = workforce_proof.write_png(workforce_proof.plan_points(points), png)
                self.assertEqual(meta["executed"], name)
                self.assertFalse(meta["fallback"])
                self.assertEqual(receipt["artifact_sha256"], hashlib.sha256(png.read_bytes()).hexdigest())
