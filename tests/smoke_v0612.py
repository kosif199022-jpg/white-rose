"""2D camera geometry and end-to-end production regression."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce

class DrawCamera(unittest.TestCase):
    def test_camera_moves_actual_pixels_and_keeps_caption_timing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            scene={"width":96,"height":96,"paper_grain":0,"background":"#101018",
                   "strokes":[{"color":"#ff2020","radius":6,"points":[[62,48]]}],
                   "camera_2d":{"keyframes":[{"frame":0,"x":.5,"y":.5,"scale":1},
                                              {"frame":11,"x":.65,"y":.5,"scale":.5}]}}
            (root/"scene.json").write_text(json.dumps(scene))
            project={"mode":"pro","width":96,"height":96,"fps":12,
                     "shots":[{"kind":"draw","source":"scene.json","frames":12}],
                     "words":[{"start_ms":0,"end_ms":900,"text":"لقطة"}],"sound":"synthetic"}
            (root/"job.json").write_text(json.dumps(project))
            out=root/"out.mp4"
            report=produce(root/"job.json",out)
            ff=shutil.which("ffmpeg")
            data=subprocess.check_output([ff,"-v","error","-i",str(out),"-an","-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            size=96*96*3
            self.assertEqual(len(data),12*size)
            def red_track(b):
                xs=[n%96 for n,p in enumerate(zip(b[0::3],b[1::3],b[2::3])) if p[0]>140 and p[1]<90 and p[2]<90]
                return len(xs),sum(xs)/len(xs)
            initial,x0=red_track(data[:size])
            final,x1=red_track(data[-size:])
            self.assertGreater(final,initial*2.5)
            self.assertGreater(x0-x1,10)
            self.assertEqual(report["shots"][0]["camera_2d"]["frames"],12)
            self.assertEqual(report["sound"]["accent_samples"],[0])
            self.assertIn("00:00:00,000 --> 00:00:00,900",out.with_suffix(".srt").read_text())

    def test_crop_outside_canvas_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            from white_rose.local_draw import render
            root=Path(tmp)
            src=root/"in.json"
            src.write_text(json.dumps({"width":64,"height":64,"frames":12,"strokes":[],
               "camera_2d":{"keyframes":[{"frame":0,"x":.2,"y":.5,"scale":1},
                                         {"frame":11,"x":.5,"y":.5,"scale":1}]}}))
            with self.assertRaisesRegex(ValueError,"outside"):
                render(src,root/"out.mp4")
            self.assertFalse((root/"out.mp4").exists())

if __name__=="__main__":unittest.main()
