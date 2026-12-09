import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.language_layers import make_scene
from white_rose.produce import produce


def scene(window=None):
    layer={"language":"python","seed":20}
    if window is not None:
        layer["window"]=window
    return {"width":180,"height":320,"background":"#171325","layers":[layer]}


class LayerWindows(unittest.TestCase):
    def test_timing_remap_does_not_change_geometry(self):
        with tempfile.TemporaryDirectory() as d:
            normal,_=make_scene(scene(),d)
            delayed,records=make_scene(scene([.4,.9]),d)
        self.assertEqual(records[0]["window"],[.4,.9])
        for a,b in zip(normal["strokes"],delayed["strokes"]):
            self.assertEqual(a["points"],b["points"])
            self.assertAlmostEqual(b["start"],.4+.5*a["start"])
            self.assertAlmostEqual(b["end"],.4+.5*a["end"])

    def test_invalid_windows_are_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            for invalid in ([True,1],[.5,.5],[.6,.2],[.2,1.2],[float("nan"),.4],"late",[]):
                with self.subTest(window=invalid), self.assertRaisesRegex(ValueError,"window"):
                    make_scene(scene(invalid),d)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"needs FFmpeg")
    def test_layer_starts_later_in_actual_mp4(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for name,window in (("early",[0,.5]),("late",[.5,1])):
                (p/"scene.json").write_text(json.dumps(scene(window)))
                job={"mode":"pro","width":180,"height":320,"fps":12,"sound":None,
                     "shots":[{"kind":"language","source":"scene.json","frames":24}]}
                (p/"job.json").write_text(json.dumps(job))
                out=p/f"{name}.mp4"
                self.assertEqual(produce(p/"job.json",out)["frames"],24)
            def brightness(name, frame):
                raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/f"{name}.mp4"),"-an",
                    "-vf",f"select=eq(n\\,{frame})","-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
                self.assertEqual(len(raw),180*320*3)
                return sum(raw[i]>150 for i in range(0,len(raw),3))
            self.assertGreater(brightness("early",10),25)
            self.assertEqual(brightness("late",10),0)
            self.assertGreater(brightness("late",23),25)
