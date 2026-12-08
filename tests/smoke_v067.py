import struct
import tempfile
import unittest
import wave
from pathlib import Path
from white_rose.produce import _score, read_obj

class Production(unittest.TestCase):
    def test_score_sample_alignment(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"score.wav"
            config=_score(p,88,20,[0,40])
            self.assertEqual(config["accent_samples"],[0,48000])
            with wave.open(str(p)) as w:
                self.assertEqual(w.getnframes(),105600)
                w.setpos(46000)
                before=struct.unpack("<240h",w.readframes(240))
                w.setpos(48400)
                after=struct.unpack("<240h",w.readframes(240))
            self.assertLess(max(map(abs,before)),2000)
            self.assertGreater(max(map(abs,after)),3000)
    def test_bounded_json(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"project.json"
            p.write_text('[]')
            with self.assertRaises(ValueError):read_obj(p,100)
            p.write_text('{"mode":"pro"}')
            with self.assertRaises(ValueError):read_obj(p,4)

if __name__=="__main__":unittest.main()
