# -*- coding: utf-8 -*-
"""Run 350: mitch_leeuwe_engine_demo must be import-safe.

Before, importing it ran os.makedirs(engine/figures) at module level --
the last import-time write found by run 349's sweep of all non-test/demo
modules. Now figures/ is created lazily by save(); the CLI still renders
the same 8 figures.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

_STUB_AND_IMPORT = """
import sys, types
import numpy as np
arr = np.zeros((4, 4, 3), dtype=np.uint8)
for name in ("character_build", "colour", "gesture", "painting",
             "perspective", "squash_stretch"):
    sys.modules[name] = types.ModuleType(name)
sys.modules["gesture"].render_gesture = lambda: arr
sys.modules["squash_stretch"].render_squash_stretch = lambda: arr
sys.modules["painting"].render_sphere_study = lambda: arr
sys.modules["perspective"].render_perspective = lambda: arr
sys.modules["colour"].render_dual_scheme = lambda: arr
sys.modules["colour"].render_composition = lambda: arr
sys.modules["character_build"].render_character_build = (
    lambda mood, stretch=1.0: arr)
sys.path.insert(0, {tmp!r})
import mitch_leeuwe_engine_demo as demo
"""


class TestMitchLeeuweEngineDemo(unittest.TestCase):
    def _copy_demo(self, tmp):
        shutil.copy(os.path.join(HERE, "mitch_leeuwe_engine_demo.py"), tmp)

    def test_import_creates_nothing_and_prints_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._copy_demo(tmp)
            r = subprocess.run(
                [sys.executable, "-c", _STUB_AND_IMPORT.format(tmp=tmp)],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout, "")
            self.assertFalse(os.path.exists(os.path.join(tmp, "figures")))

    def test_main_creates_figures_dir_and_eight_pngs(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._copy_demo(tmp)
            code = (_STUB_AND_IMPORT.format(tmp=tmp)
                    + "raise SystemExit(demo.main())\n")
            r = subprocess.run([sys.executable, "-c", code],
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("ALL FIGURES OK — 8 figures", r.stdout)
            names = sorted(os.listdir(os.path.join(tmp, "figures")))
            self.assertEqual(len(names), 8)
            for name in names:
                with open(os.path.join(tmp, "figures", name), "rb") as fh:
                    self.assertEqual(fh.read(8), b"\x89PNG\r\n\x1a\n")


if __name__ == "__main__":
    unittest.main()
