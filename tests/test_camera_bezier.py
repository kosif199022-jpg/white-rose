"""Compare an exported camera arc against an independent image-space oracle."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image, ImageDraw

from white_rose.camera_2d import track
from white_rose.produce import produce


KEYS = [{"frame": 0, "x": .35, "y": .55, "scale": .5},
        {"frame": 24, "x": .65, "y": .55, "scale": .5}]
PATH = [[{"x": .36, "y": .27, "scale": .5},
         {"x": .64, "y": .27, "scale": .5}]]
SPEC = {"keyframes": KEYS, "easing": "linear", "path_controls": PATH}


class CameraBezier(unittest.TestCase):
    def test_symmetric_arc_and_outbound_controls(self):
        boxes, proof = track(SPEC, 25, 200, 200)
        center = lambda b: ((b[0]+b[2])/2, (b[1]+b[3])/2)
        self.assertAlmostEqual(center(boxes[12])[0], 100)
        self.assertAlmostEqual(center(boxes[12])[1], 68)
        self.assertEqual(proof["path"]["type"], "cubic_bezier")
        self.assertAlmostEqual(center(boxes[0])[1], 110)
        self.assertAlmostEqual(center(boxes[-1])[1], 110)
        for bad in [{**SPEC, "path_controls": []}, {**SPEC, "easing": "spring"},
                    {**SPEC, "anticipation": {}},
                    {**SPEC, "path_controls": [[{**PATH[0][0], "y": .1}, PATH[0][1]]]}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                track(bad, 25, 200, 200)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_rendered_arc_stays_on_canvas(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plate = Image.new("RGB", (192, 192), (30, 80, 90))
            ImageDraw.Draw(plate).ellipse((90, 81, 102, 93), fill=(246, 31, 42))
            plate.save(root/"plate.png")
            (root/"shot.json").write_text(json.dumps({"image":"plate.png","camera":SPEC}))
            (root/"job.json").write_text(json.dumps({"mode":"pro","fps":24,"width":96,"height":96,
                "shots":[{"kind":"photo","source":"shot.json","frames":25}]}))
            out=root/"arc.mp4"
            result=produce(root/"job.json",out)
            self.assertEqual(result["frames"], 25)
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),
                                           "-an","-f","rawvideo","-pix_fmt","rgb24","-"])
            self.assertEqual(len(raw),25*96*96*3)
            for idx in (0,6,12,18,24):
                t=idx/24
                # Independent polynomial for the selected 2D pan (no zoom).
                cx=.35 + .03*t + .81*t*t - .54*t*t*t
                cy=.55 - .84*t + .84*t*t
                r=96*96*3
                pixels=list(zip(*(iter(raw[idx*r:(idx+1)*r]),)*3,strict=True))
                red=[(i%96,i//96) for i,(a,b,c) in enumerate(pixels) if a>175 and b<85 and c<90]
                self.assertGreater(len(red),30)
                x,y=map(lambda a:sum(a)/len(a),zip(*red,strict=True))
                self.assertAlmostEqual(x,(.5-cx+.25)*192,delta=2)
                self.assertAlmostEqual(y,(87/192-cy+.25)*192,delta=2)
