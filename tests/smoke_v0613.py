"""Production must apply dip transitions to pixels without moving the cut."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce

class DipTransitions(unittest.TestCase):
    def project(self, root, frames=4):
        for n,c in enumerate(("#ff2020","#2040ff")):
            (root/f"{n}.json").write_text(json.dumps(
                {"width":64,"height":64,"paper_grain":0,"background":c,"strokes":[]}))
        job={"mode":"pro","width":64,"height":64,"fps":12,"sound":"synthetic",
             "shots":[{"kind":"draw","source":f"{i}.json","frames":12} for i in range(2)],
             "transitions":[{"after_shot":1,"type":"dip_black","frames":frames}],
             "words":[{"start_ms":1100,"end_ms":1800,"text":"نفس توقيت الكلام"}]}
        (root/"job.json").write_text(json.dumps(job))
        return root/"job.json"

    def test_dip_is_visible_and_keeps_cut_sound_and_text_timing(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            out=root/"out.mp4"
            try:
                r=produce(self.project(root),out)
            except ValueError as exc:
                self.fail(f"production rejected the transition: {exc}")
            self.assertEqual((r["frames"],r["sound"]["accent_samples"]),(24,[0,24000]))
            self.assertEqual(r["transitions"][0]["cut_frame"],12)
            self.assertIn("00:00:01,100 --> 00:00:01,800",out.with_suffix(".srt").read_text())
            raw=subprocess.check_output([shutil.which("ffmpeg"),"-v","error","-i",str(out),"-an",
                                         "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            sz=64*64*3
            self.assertEqual(len(raw),24*sz)
            peak=lambda i: max(raw[i*sz:(i+1)*sz])
            self.assertGreater(peak(0),180)
            self.assertGreater(peak(23),180)
            self.assertLess(peak(11),10)
            self.assertLess(peak(12),10)
            self.assertGreater(peak(8),peak(10))
            self.assertLess(peak(13),peak(15))

    def test_transition_cannot_consume_entire_shot(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaisesRegex(ValueError,"consume"):
                produce(self.project(root,12),root/"out.mp4")
            self.assertFalse((root/"out.mp4").exists())
