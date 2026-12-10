import os
from pathlib import Path
import tempfile
import unittest

from white_rose import creative_rapier, creative_seven


class CreativeRapierTests(unittest.TestCase):
    def test_unknown_module_is_not_executed(self):
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/"rapier.cjs"
            marker=Path(d)/"should-not-exist"
            file.write_text("require('fs').writeFileSync("+repr(str(marker))+", 'bad');")
            with self.assertRaisesRegex(ValueError,"hash"):
                creative_rapier.simulate(file,24)
            self.assertFalse(marker.exists())

    @unittest.skipUnless(os.getenv("WHITE_ROSE_TEST_RAPIER"),"set path to pinned Rapier runtime")
    def test_native_collision_calibrates_across_window(self):
        module=os.environ["WHITE_ROSE_TEST_RAPIER"]
        for target in (12,18,24,35):
            with self.subTest(target=target):
                y,hits,r=creative_rapier.simulate(module,target)
                self.assertEqual(hits[0],target)
                self.assertLess(r["max_penetration_px"],.2)
                self.assertEqual(r["engine"],"rapier3d_wasm")
                self.assertLess(min(y[target+1:target+4]),y[target])

    @unittest.skipUnless(os.getenv("WHITE_ROSE_TEST_RAPIER"),"set path to pinned Rapier runtime")
    def test_native_motion_changes_actual_drawn_frames(self):
        data=creative_rapier.simulate(os.environ["WHITE_ROSE_TEST_RAPIER"],24)
        native=list(creative_seven.painted_frames(2026,24,motion=data[:2]))
        fallback=list(creative_seven.painted_frames(2026,24))
        self.assertEqual(len(native),48)
        self.assertEqual(native[0].tobytes(),fallback[0].tobytes())
        self.assertNotEqual(native[20].tobytes(),fallback[20].tobytes())
