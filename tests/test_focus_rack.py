import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce


SPEC={"from":[.28,.48],"to":[.72,.48],"radius":[.14,.23],
      "start_frame":6,"end_frame":17,"blur_px":4}


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
class FocusRackTest(unittest.TestCase):
    def run_project(self,root,spec):
        stripes=[{"points":[[x,y-18],[x,y+18]],"color":"#fdeab0","radius":1.6}
                 for y in [46] for center in [27,69] for x in range(center-9,center+10,5)]
        scene={"width":96,"height":96,"background":"#131e2b","paper_grain":0,
               "strokes":stripes,"focus_rack":spec,"drawing_exposure":[{"frame":0,"step":4}]}
        project={"width":96,"height":96,"fps":24,"mode":"pro","sound":"synthetic",
                 "shots":[{"kind":"draw","source":"scene.json","frames":24}]}
        (root/"scene.json").write_text(json.dumps(scene))
        (root/"project.json").write_text(json.dumps(project))
        out=root/"focus.mp4"
        return out,produce(root/"project.json",out)

    def test_real_export_hands_detail_from_left_to_right_without_extra_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            video,r=self.run_project(Path(tmp),SPEC)
            self.assertTrue(r["decode_verified"])
            self.assertEqual(r["shots"][0].get("focus_rack",{}).get("end_frame"),17)
            self.assertEqual(r["shots"][0]["drawing_exposure"]["drawing_updates"],6)
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(video),"-f","rawvideo",
                                         "-pix_fmt","gray","-threads","1","-"])
        self.assertEqual(len(raw),24*96*96)
        def edges(i,c):
            j=i*96*96+46*96
            return sum(abs(raw[j+x]-raw[j+x+1]) for x in range(c-8,c+8))
        self.assertGreater(edges(1,27),3*edges(1,69))
        self.assertGreater(edges(22,69),3*edges(22,27))
        self.assertLess(edges(11,27),edges(1,27))
        self.assertLess(edges(11,69),edges(22,69))

    def test_bad_window_and_bad_times_are_not_silently_ignored(self):
        for patch in ({"from":[.02,.48]},{"end_frame":5},{"blur_px":True},
                      {"to":[.28,.48]},{"radius":[.1]}):
            with self.subTest(patch=patch),tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)
                with self.assertRaisesRegex(ValueError,"focus_rack"):
                    self.run_project(p,{**SPEC,**patch})
                self.assertFalse((p/"focus.mp4").exists())
