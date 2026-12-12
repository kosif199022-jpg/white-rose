import tempfile
import unittest
from pathlib import Path

from white_rose import language_layers as ll, language_pack, languages, storm_fx as fx

NAMES = ["fortran", "php", "sql"]


class StormTests(unittest.TestCase):
    def test_discovery(self):
        rows = languages.states({"languages": NAMES})["languages"]
        self.assertEqual({x["language"] for x in rows}, set(NAMES))
        self.assertTrue(all(x["state"] != "tested_ok" for x in rows))

    def test_bad_inputs(self):
        for fn in (fx.rain_lines, fx.wave_offsets, fx.light_paths):
            for t in (True, -1, float("nan"), float("inf"), 86401):
                with self.assertRaises(ValueError):
                    fn([], t)
            with self.assertRaises(ValueError):
                fn([], 1)
        with self.assertRaises(ValueError):
            fx.rain_lines([{"points": [[2, 1], [float("nan"), 8]]}]*24, 0)

    def test_seed_guard(self):
        for name in NAMES:
            with self.assertRaises(ValueError):
                languages.states({"languages": [name], "seed": "not numeric", "test": True})

    def test_real_workers(self):
        for name, count in zip(NAMES, (12, 7, 24)):
            with self.subTest(language=name):
                if not ll._runtime(name, ll.WORKERS[name][0]):
                    self.skipTest("missing " + name)
                def run(seed):
                    row = languages.states(dict(test=True, languages=[name], seed=seed))["languages"][0]
                    self.assertEqual(row["state"], "tested_ok", row)
                    self.assertEqual(row["strokes"], count)
                    return row["stroke_sha256"]
                self.assertEqual(run(31), run(31))
                self.assertNotEqual(run(31), run(32))

    def test_bake_read_sample_and_detect_damage(self):
        if not all(ll._runtime(n, ll.WORKERS[n][0]) for n in NAMES):
            self.skipTest("requires all three storm workers")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/"storm"
            report = language_pack.bake(folder, NAMES)
            self.assertTrue(report["complete"], report)
            pack = fx.read_storm_pack(folder)
            first = fx.sample(pack, 0, flash_at=1)
            second = fx.sample(pack, 1, flash_at=1)
            self.assertEqual(first["strength"], 0)
            self.assertEqual(second["strength"], 1)
            self.assertEqual(second, fx.sample(pack, 48/48, flash_at=1))
            for key in ("rain", "waves"):
                self.assertNotEqual(first[key], second[key])
            path = folder/"batch-00.json"
            path.write_bytes(path.read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError, "checksum"):
                fx.read_storm_pack(folder)
