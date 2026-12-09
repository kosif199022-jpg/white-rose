import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.local_draw import render
from white_rose.produce import produce

SPEC={"mode":"open","center":[.18,.66],"start_frame":3,"end_frame":17,
      "matte":"#172952","feather_px":3}
SCENE={"width":128,"height":160,"paper_grain":0,"background":"#f8ba4b","strokes":[]}


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
class IrisAperture(unittest.TestCase):
    def test_off_center_open_and_close_in_final_mp4(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            for mode in ("open","close"):
                (p/f"{mode}.json").write_text(json.dumps(
                    {**SCENE,"iris_aperture":{**SPEC,"mode":mode}}))
            job={"mode":"pro","width":128,"height":160,"fps":12,"sound":"synthetic",
                 "shots":[{"kind":"draw","source":f"{mode}.json","frames":24}
                          for mode in ("open","close")],
                 "words":[{"start_ms":300,"end_ms":950,"text":"نفس التوقيت"}]}
            (p/"job.json").write_text(json.dumps(job))
            out=p/"out.mp4"
            proof=produce(p/"job.json",out)
            self.assertEqual((proof["frames"],proof["sound"]["accent_samples"]),(48,[0,48000]))
            self.assertIn("00:00:00,300 --> 00:00:00,950",out.with_suffix(".srt").read_text())
            self.assertEqual(proof["shots"][1]["iris_aperture"]["mode"],"close")
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-an","-f","rawvideo",
                                         "-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(raw),48*128*160*3)
            def red(frame,x,y):
                return raw[((frame*160+y)*128+x)*3]
            for frame,center_clear,corner_clear in [(0,False,False),(10,True,False),(17,True,True),
                                                   (24,True,True),(34,True,False),(41,False,False)]:
                self.assertEqual(red(frame,23,106)>150,center_clear,frame)
                self.assertEqual(red(frame,125,2)>150,corner_clear,frame)
            blended={red(10,x,106) for x in range(85,120)}
            self.assertTrue(any(45<c<215 for c in blended))

    def test_invalid_aperture_never_writes_a_video(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            for bad in ({"mode":"unknown"},{"center":[True,.5]},{"feather_px":17},
                        {"start_frame":18},{"end_frame":24},{"matte":"black"}):
                with self.subTest(bad=bad):
                    f=p/"scene.json"
                    f.write_text(json.dumps({**SCENE,"frames":24,"iris_aperture":{**SPEC,**bad}}))
                    with self.assertRaisesRegex(ValueError,"iris_aperture"):
                        render(f,p/"out.mp4")
                    self.assertFalse((p/"out.mp4").exists())
