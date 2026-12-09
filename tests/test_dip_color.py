"""Check a cut through authored color in final decoded production frames."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce
from white_rose.transitions import compile_dips


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class DipColor(unittest.TestCase):
    def test_two_colored_cuts_keep_audio_caption_and_timeline(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for i, color in enumerate(("#e8253f", "#2638cc", "#29bc77")):
                (root/f"{i}.json").write_text(json.dumps(
                    {"width":64,"height":64,"paper_grain":0,"background":color,"strokes":[]}))
            job = {"mode":"pro","width":64,"height":64,"fps":12,"sound":"synthetic",
                   "shots":[{"kind":"draw","source":f"{i}.json","frames":12} for i in range(3)],
                   "transitions":[{"after_shot":1,"type":"dip_color","frames":4,"color":"#EEB45C"},
                                  {"after_shot":2,"type":"dip_color","frames":4,"color":"#cce8ff"}],
                   "words":[{"start_ms":1100,"end_ms":1800,"text":"نفس التوقيت"}]}
            (root/"job.json").write_text(json.dumps(job))
            output = root/"out.mp4"
            try:
                proof = produce(root/"job.json", output)
            except ValueError as exc:
                self.fail(f"production rejected authored color dips: {exc}")
            self.assertEqual(proof["frames"],36)
            self.assertEqual(proof["sound"]["accent_samples"],[0,24000,48000])
            self.assertIn("00:00:01,100 --> 00:00:01,800", output.with_suffix(".srt").read_text())
            self.assertEqual([(e["cut_frame"],e["color"]) for e in proof["transitions"]],
                             [(12,"#eeb45c"),(24,"#cce8ff")])
            raw = subprocess.check_output(["ffmpeg","-v","error","-i",str(output),"-an",
                                           "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(raw),36*64*64*3)
            def pixel(frame):
                i = ((frame*64+32)*64+32)*3
                return raw[i:i+3]
            for frame, expected in ((0,(232,37,63)),(11,(238,180,92)),(12,(238,180,92)),
                                    (17,(38,56,204)),(23,(204,232,255)),(24,(204,232,255)),
                                    (35,(41,188,119))):
                self.assertLessEqual(max(abs(a-b) for a,b in zip(pixel(frame),expected)),6)


class DipColorValidation(unittest.TestCase):
    def test_only_rgb_hex_can_reach_the_video_filter(self):
        for value in ("red","0xff1122","#001"," #ee00dd","#ff0033:alpha=1",None):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError,"#RRGGBB"):
                compile_dips([{"after_shot":1,"type":"dip_color","frames":4,"color":value}], [12,12])
