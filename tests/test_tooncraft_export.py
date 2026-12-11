from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image,ImageDraw
from white_rose.tooncraft import tooncraft_compile
from white_rose.tooncraft_export import render


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
class ToonExportTest(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        self.asset=self.root/"petal.png"
        im=Image.new("RGBA",(32,16),(0,0,0,0))
        ImageDraw.Draw(im).rectangle((19,4,27,12),fill=(245,35,25,255))
        im.save(self.asset)
        self.plan=self.compile()
        self.output=self.root/"animation.mp4"

    def compile(self, limit=90):
        return tooncraft_compile(
            "petal",[dict(id="petal",label="Petal",width=32,height=16,pivot_x=.25,pivot_y=.5)],
            [dict(id="stem",length=20),dict(id="tip",length=14,parent="stem",symbol="petal",
                                          min_deg=0,max_deg=limit)],
            [dict(t=0,angles={"tip":0}),dict(t=.875,angles={"tip":90})],1,
            width=96,height=64,fps=16,root_x=16,root_y=24)

    def test_pivot_moves_coloured_sprite_from_right_to_below_joint(self):
        info=render(self.plan,{"petal":self.asset},self.output)
        self.assertEqual(info["frames"],16)
        data=subprocess.check_output(["ffmpeg","-v","error","-i",str(self.output),
                                      "-f","rawvideo","-pix_fmt","rgb24","-"])
        size=96*64*3
        self.assertEqual(len(data),16*size)
        def pixel(f,x,y):
            k=f*size+(y*96+x)*3
            return tuple(data[k:k+3])
        self.assertGreater(pixel(0,51,24)[0],200)
        self.assertGreater(pixel(15,36,39)[0],200)
        self.assertLess(pixel(0,36,39)[0],80)
        self.assertLess(pixel(15,51,24)[0],80)

    def test_rejects_stale_plan_and_joint_violation(self):
        altered=dict(self.plan,title="stale")
        with self.assertRaisesRegex(ValueError,"hash"):
            render(altered,{"petal":self.asset},self.output)
        with self.assertRaisesRegex(ValueError,"rig"):
            render(self.compile(limit=55),{"petal":self.asset},self.output)
        self.assertFalse(self.output.exists())

    def test_requires_exact_assets_and_refuses_overwrite(self):
        with self.assertRaisesRegex(ValueError,"symbols"):
            render(self.plan,{},self.output)
        Image.new("RGBA",(31,16)).save(self.asset)
        with self.assertRaisesRegex(ValueError,"PNG"):
            render(self.plan,{"petal":self.asset},self.output)
        self.output.write_bytes(b"keep")
        with self.assertRaisesRegex(ValueError,"new"):
            render(self.plan,{"petal":self.asset},self.output)
        self.assertEqual(self.output.read_bytes(),b"keep")
