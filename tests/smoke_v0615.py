"""Arabic must actually appear only within its interval in decoded frames."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from white_rose.produce import produce

class BurnArabic(unittest.TestCase):
    def fixture(self,root,text="السَّلَامُ عَلَيْكُمْ"):
        (root/"scene.json").write_text('{"width":256,"height":256,"background":"#161b25","paper_grain":0,"strokes":[]}')
        (root/"source.srt").write_text(f"1\n00:00:00,501 --> 00:00:01,249\n{text}\n",encoding="utf-8")
        job={"mode":"pro","fps":16,"width":256,"height":256,"sound":"synthetic",
             "shots":[{"kind":"draw","source":"scene.json","frames":24}],
             "srt_file":"source.srt","burn_captions":{"style":"warm"}}
        (root/"project.json").write_text(json.dumps(job))
        return root/"project.json"

    def test_arabic_appears_on_correct_frames(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); out=root/"out.mp4"
            try:
                r=produce(self.fixture(root),out)
            except ValueError as exc:
                self.fail(str(exc))
            raw=subprocess.check_output([shutil.which("ffmpeg"),"-v","error","-i",str(out),
                                         "-an","-f","rawvideo","-pix_fmt","gray","-threads","1","-"])
            sz=256*256
            bright=lambda i: sum(x>170 for x in raw[i*sz:(i+1)*sz])
            self.assertEqual(len(raw),24*sz)
            self.assertLess(bright(8),4)
            self.assertGreater(bright(9),65)
            self.assertGreater(bright(19),65)
            self.assertLess(bright(20),4)
            self.assertTrue(r["burn_captions"]["edited_audio_packets_unchanged"])
            self.assertEqual((root/"source.srt").read_text(),out.with_suffix(".srt").read_text())

    def test_rejects_subtitle_control_codes(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); out=root/"out.mp4"
            with self.assertRaisesRegex(ValueError,"plain text"):
                produce(self.fixture(root,r"دعاء {\pos(9,9)}"),out)
            self.assertFalse(out.exists())
