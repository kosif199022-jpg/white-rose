import ctypes.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from white_rose.produce import produce


def project(p, spec):
    (p/"shade.json").write_text(json.dumps(spec))
    (p/"timeline.json").write_text(json.dumps({"mode":"pro","width":96,"height":128,"fps":12,
       "shots":[{"kind":"shader","source":"shade.json","frames":24}],"sound":None}))
    return produce(p/"timeline.json",p/"out.mp4")


class ShaderContract(unittest.TestCase):
    def test_project_cannot_supply_shader_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            with self.assertRaisesRegex(ValueError,"bundled shader preset"):
                project(p,{"preset":"nocturne","code":"not compiled"})
            self.assertFalse((p/"out.mp4").exists())


@unittest.skipUnless(sys.platform.startswith("linux") and ctypes.util.find_library("EGL")
                     and ctypes.util.find_library("GLESv2") and shutil.which("ffmpeg"),
                     "optional EGL/OpenGL ES and FFmpeg")
class NativeShaderProof(unittest.TestCase):
    def test_shader_compiles_and_creates_moving_pixels(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            try:
                r=project(p,{"preset":"nocturne"})
            except ValueError as e:
                if "headless EGL unavailable" in str(e):
                    self.skipTest(str(e))
                raise
            info=r["shots"][0]["shader"]
            self.assertEqual(info["frames"],24)
            self.assertIn("OpenGL ES",info["gl_version"])
            self.assertGreater(info["distinct_raw_frames"],20)
            data=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),"-an",
                 "-pix_fmt","rgb24","-f","rawvideo","-threads","1","-"])
            self.assertEqual(len(data),96*128*24*3)
            def rgb(f,x,y):
                i=((f*128+y)*96+x)*3
                return tuple(data[i:i+3])
            # Sparse, independently specified color regions of the sky and moon.
            self.assertLess(rgb(0,5,10)[0],45)
            self.assertGreater(rgb(0,67,48)[0],200)
            self.assertGreater(rgb(0,67,48)[0],rgb(0,67,48)[2]+35)
            # No black/NaN band where a water-only expression reaches the sky.
            self.assertGreater(min(rgb(0,x,y)[2] for x in range(96) for y in range(55,66)),25)
            frame=96*128*3
            self.assertGreater(sum(abs(a-b)>7 for a,b in zip(data[:frame],data[10*frame:11*frame])),100)
