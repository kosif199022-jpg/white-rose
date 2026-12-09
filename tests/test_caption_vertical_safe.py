import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.burn_captions import FONT, compile_ass
from white_rose.produce import produce


CUES = [{"text": "نورٌ فوقَ الماء", "start_ms": 250, "end_ms": 1000},
        {"text": "خطوةٌ نحوَ الفجر", "start_ms": 1000, "end_ms": 1800}]


class CaptionVerticalSafeTest(unittest.TestCase):
    def test_only_accepts_the_explicit_vertical_profile(self):
        _, proof = compile_ass({"layout": "vertical_safe"}, CUES, 144, 256, 16, 32)
        self.assertEqual(proof["layout"]["preset"], "vertical_safe")
        for spec, w, h in (({"layout": "vertical_safe"}, 256, 144),
                           ({"layout": "middle"}, 144, 256),
                           ({"layout": False}, 144, 256)):
            with self.subTest(spec=spec, w=w), self.assertRaises(ValueError):
                compile_ass(spec, CUES, w, h, 16, 32)

    @unittest.skipUnless(all(shutil.which(s) for s in ("ffmpeg", "ffprobe", "fc-match")),
                         "FFmpeg and Fontconfig required")
    def test_render_confirms_glyphs_inside_vertical_band(self):
        families = subprocess.check_output(["fc-match", "-f", "%{family}", FONT]).decode()
        if FONT not in families.split(","):
            self.skipTest("Noto Naskh Arabic font not present")
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            scene = {"width": 144, "height": 256, "fps": 16, "frames": 32,
                     "background": "#13253a", "grain": 0, "strokes": [
                         {"points": [[112, 92]], "radius": 12, "color": "#ffd675"}]}
            job = {"width": 144, "height": 256, "fps": 16, "mode": "pro", "sound": "synthetic",
                   "shots": [{"kind": "draw", "source": "scene.json", "frames": 32}],
                   "words": CUES, "burn_captions": {"layout": "vertical_safe"}}
            (d/"scene.json").write_text(json.dumps(scene))
            (d/"job.json").write_text(json.dumps(job))
            out = d/"out.mp4"
            r = produce(d/"job.json", out)
            layout = r["burn_captions"]["layout"]
            x0,y0,x1,y1 = layout["safe_box_px"]
            self.assertEqual(len(layout["cue_boxes_px"]), 2)
            for a,b,c,e in layout["cue_boxes_px"]:
                self.assertTrue(x0<=a<=c<=x1 and y0<=b<=e<=y1)
            self.assertTrue(r["burn_captions"]["edited_audio_packets_unchanged"])
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(out),
                                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-threads", "1", "-"])
            stride = 144*256*3
            self.assertEqual(len(raw), 32*stride)
            def caption_rows(i):
                f = raw[i*stride:(i+1)*stride]
                return [y for y in range(125, 256)
                        if any(f[(y*144+x)*3] > 175 for x in range(15,130))]
            self.assertEqual(caption_rows(0), [])
            self.assertTrue(caption_rows(12))
            self.assertGreaterEqual(min(caption_rows(12)), y0)
            self.assertLessEqual(max(caption_rows(12)), y1)
            job["words"] = [{"text": " ".join(["W"*20]*4), "start_ms": 250, "end_ms": 1800}]
            (d/"job.json").write_text(json.dumps(job))
            rejected=d/"rejected.mp4"
            with self.assertRaisesRegex(ValueError, r"vertical_safe caption 1 leaves"):
                produce(d/"job.json", rejected)
            self.assertFalse(rejected.exists())
