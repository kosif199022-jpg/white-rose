import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from white_rose import language_layers as layer
from white_rose.produce import produce


def spec(seed):
    return {"width":180,"height":320,"layers":[{"language":"metapost","seed":seed,"window":[.1,.88]}]}


class MetaPostLayer(unittest.TestCase):
    def test_missing_runtime_is_explicit(self):
        with TemporaryDirectory() as d,patch.object(layer,"_runtime",return_value=None):
            with self.assertRaisesRegex(ValueError,"missing runtime for metapost"):
                layer.make_scene(spec(37),d)

    @unittest.skipUnless(shutil.which("mpost"),"optional native MetaPost")
    def test_native_arc_length_and_leaf_attachments(self):
        with TemporaryDirectory() as d:
            scene,r=layer.make_scene(spec(37),d)
            repeat,_=layer.make_scene(spec(37),d)
            variant,_=layer.make_scene(spec(38),d)
        self.assertEqual(scene,repeat)
        self.assertNotEqual(scene["strokes"],variant["strokes"])
        self.assertIn("MetaPost",r[0]["runtime"])
        self.assertEqual(r[0]["geometry_points"],13*41)
        paths=[s["points"] for s in scene["strokes"]]
        self.assertEqual(len(paths),13)
        self.assertEqual(paths[0][0],[74,276])
        self.assertEqual(paths[0][-1],[104,44])
        for row in paths:
            self.assertEqual(len(row),41)
            intervals=[math.dist(a,b) for a,b in zip(row,row[1:])]
            # Chords approximate arc intervals, with curvature accounting for tiny deviations.
            self.assertGreater(min(intervals)/max(intervals),.82)
        for j in range(1,13,2):
            a,b=paths[j],paths[j+1]
            self.assertEqual(a[0],a[-1])
            self.assertEqual(b[0],b[-1])
            self.assertEqual(a[0],b[0])
            self.assertLess(min(math.dist(a[0],q) for q in paths[0]),3.1)
            self.assertLess(min(p[0] for p in a),a[0][0]-17)
            self.assertGreater(max(p[0] for p in b),b[0][0]+17)
        self.assertTrue(all(.1<=s["start"]<s["end"]<=.88 for s in scene["strokes"]))

    @unittest.skipUnless(all(shutil.which(x) for x in ("mpost","ffmpeg","ffprobe")), "native production tools")
    def test_native_ink_grows_in_exported_video(self):
        with TemporaryDirectory() as d:
            p=Path(d)
            (p/"fern.json").write_text(json.dumps(spec(37)))
            (p/"job.json").write_text(json.dumps({"mode":"pro","width":180,"height":320,"fps":12,
                "sound":None,"shots":[{"kind":"language","source":"fern.json","frames":36}]}))
            report=produce(p/"job.json",p/"fern.mp4")
            self.assertEqual(report["shots"][0]["language_workers"][0]["sampling"],"arc_length")
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"fern.mp4"),
                  "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            n=180*320*3
            self.assertEqual(len(raw),36*n)
            green=lambda f:sum(x>115 for x in raw[f*n+1:(f+1)*n:3])
            self.assertEqual(green(0),0)
            self.assertGreater(green(18),150)
            self.assertGreater(green(35),green(18)+250)
