import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.local_draw import render
from white_rose.produce import produce

SCENE={"width":96,"height":128,"background":"#131927","paper_grain":0,"strokes":[]}
PETALS={"count":18,"seed":721,"period_frames":24,"palette":["#ff82ae","#ffd6e5"],"drift":.11}


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"needs FFmpeg")
class DriftingPetals(unittest.TestCase):
    def test_particles_move_and_repeat_in_decoded_export(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/"scene.json").write_text(json.dumps({**SCENE,"drifting_petals":PETALS}))
            job={"mode":"pro","width":96,"height":128,"fps":12,"sound":"synthetic",
                 "shots":[{"kind":"draw","source":"scene.json","frames":48}]}
            (p/"job.json").write_text(json.dumps(job))
            out=p/"out.mp4"
            proof=produce(p/"job.json",out)
            self.assertEqual(proof["shots"][0]["drifting_petals"]["period_frames"],24)
            self.assertEqual(proof["frames"],48)
            rgb=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-an","-f","rawvideo",
                                         "-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(rgb),48*96*128*3)
            def flecks(frame):
                i=frame*96*128*3
                return {j for j,v in enumerate(rgb[i:i+96*128*3:3]) if v>110}
            a,b,c=(flecks(i) for i in (0,12,24))
            self.assertGreater(len(a),20)
            self.assertGreater(len(a & c)/len(a | c),.85)
            self.assertLess(len(a & b)/len(a | b),.35)

    def test_invalid_particle_parameters_do_not_export(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            for bad in ({"seed":True},{"palette":[]},{"palette":["pink"]},{"period_frames":51},
                        {"drift":.8},{"count":60}):
                with self.subTest(bad=bad):
                    f=p/"scene.json";out=p/"out.mp4"
                    f.write_text(json.dumps({**SCENE,"frames":48,"drifting_petals":{**PETALS,**bad}}))
                    with self.assertRaisesRegex(ValueError,"drifting_petals"):
                        render(f,out)
                    self.assertFalse(out.exists())
