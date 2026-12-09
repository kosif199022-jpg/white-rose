import ctypes.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from white_rose.produce import produce


@unittest.skipUnless(sys.platform.startswith("linux") and ctypes.util.find_library("EGL")
                     and ctypes.util.find_library("GLESv2") and
                     all(shutil.which(n) for n in ("ffmpeg","ffprobe","inkscape")),
                     "optional EGL/OpenGL ES, Inkscape and FFmpeg")
class ShaderWithVector(unittest.TestCase):
    def test_timed_graphic_composites_in_one_authored_shot(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            (p/"shader.json").write_text('{"preset":"nocturne"}')
            (p/"graphic.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 128">'
                '<circle cx="20" cy="30" r="10" fill="#81ffd9"/>'
                '<rect x="26" y="92" width="42" height="22" fill="#f5ca90" opacity=".6"/></svg>')
            shot={"kind":"shader","source":"shader.json","frames":24,
                  "vector_overlay":{"source":"graphic.svg","start_frame":5,"end_frame_exclusive":19}}
            spec={"mode":"pro","width":96,"height":128,"fps":12,"shots":[shot],"sound":"synthetic"}
            (p/"timeline.json").write_text(json.dumps(spec))
            try:
                proof=produce(p/"timeline.json",p/"out.mp4")
            except ValueError as e:
                if "headless EGL unavailable" in str(e):
                    self.skipTest(str(e))
                raise
            item=proof["shots"][0]
            self.assertEqual(item["shader"]["distinct_raw_frames"],24)
            self.assertEqual(item["vector_overlay"]["start_frame"],5)
            self.assertEqual(item["vector_overlay"]["end_frame_exclusive"],19)
            streams=json.loads(subprocess.check_output(["ffprobe","-v","error",
                "-show_entries","stream=codec_type","-of","json",str(p/"out.mp4")]))["streams"]
            self.assertEqual({s["codec_type"] for s in streams},{"video","audio"})
            data=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),"-an",
                "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(data),24*96*128*3)
            def rgb(f,x,y):
                i=((f*128+y)*96+x)*3
                return tuple(data[i:i+3])
            self.assertLess(rgb(4,20,30)[1],80)
            self.assertGreater(rgb(5,20,30)[1],215)
            self.assertGreater(rgb(18,20,30)[1],215)
            self.assertLess(rgb(19,20,30)[1],80)
            self.assertTrue(120<rgb(9,48,100)[0]<180)
            self.assertGreater(rgb(9,67,48)[0],225)
            self.assertGreater(sum(rgb(5,x,y)!=rgb(12,x,y) for x in range(77,96)
                                   for y in range(90,127)),50)
