import importlib.util
from pathlib import Path
import tempfile
import unittest

from white_rose import creative_seven as c


class CreativeSevenTests(unittest.TestCase):
    def test_explicit_stagger_and_easing(self):
        at_3=c.stagger(3,5,start=0,span=35,delay=3)
        self.assertGreater(at_3[0],0)
        self.assertEqual(at_3[1:],[0]*4)
        self.assertEqual(c.stagger(35,5,start=0,span=35,delay=3),[1]*5)
        self.assertLess(at_3[0],3/23)

    def test_physically_separate_floor_and_rebound(self):
        frames,hits=c.seal_positions(24)
        self.assertEqual(hits[0],24)
        self.assertEqual(frames[24],279)
        self.assertLess(frames[25],frames[24])
        self.assertLessEqual(max(frames),279)
        self.assertTrue(all(c.seal_positions(f)[1][0]==f for f in range(12,36)))

    @unittest.skipUnless(importlib.util.find_spec("numpy"),"NumPy required")
    def test_original_score_onset_and_silence_do_not_guess(self):
        import numpy as np
        import runpy

        source=Path(__file__).resolve().parents[1]/"examples/creative-seven/make_score.py"
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"score.wav"
            runpy.run_path(str(source))["make"](path)
            y=c.soundtrack(path)
            self.assertEqual(len(y),c.RATE*4)
            self.assertIn(24,c.onset_frames(y))
            self.assertEqual(c.onset_frames(np.zeros_like(y)),[])

    def test_procedural_art_and_effect_are_reproducible(self):
        shots=list(c.painted_frames(2026,24))
        self.assertEqual(len(shots),c.ACTIVE)
        self.assertGreater(len({x.tobytes() for x in shots}),32)
        self.assertEqual(shots[27].tobytes(),list(c.painted_frames(2026,24))[27].tobytes())
        self.assertNotEqual(shots[27].tobytes(),list(c.painted_frames(2027,24))[27].tobytes())
