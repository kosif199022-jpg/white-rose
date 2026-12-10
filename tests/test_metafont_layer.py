import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from white_rose import language_layers as layers
from white_rose.produce import produce


def request(seed=74):
    return {"width":180,"height":320,"layers":[{"language":"metafont","seed":seed,"window":[.15,.86]}]}


class MetafontWorker(unittest.TestCase):
    def test_missing_runtime_does_not_simulate(self):
        with TemporaryDirectory() as d, patch.object(layers,"_runtime",return_value=None):
            with self.assertRaisesRegex(ValueError,"missing runtime for metafont"):
                layers.make_scene(request(),d)

    @unittest.skipUnless(shutil.which("mf"), "optional Metafont runtime")
    def test_native_curve_against_recursive_oracle(self):
        with TemporaryDirectory() as d:
            scene,reports=layers.make_scene(request(),d)
            again,_=layers.make_scene(request(),d)
            other_seed,_=layers.make_scene(request(75),d)
        self.assertEqual(scene,again)
        self.assertNotEqual(scene["strokes"],other_seed["strokes"])
        self.assertIn("Metafont",reports[0]["runtime"])
        self.assertEqual(reports[0]["window"],[.15,.86])
        self.assertEqual(len(scene["strokes"]),9)
        for i,stroke in enumerate(scene["strokes"]):
            x0=12+4.5*i
            y0=256-9*i
            y1=y0-(130-6*i+74%19)
            skew=74%13-6+i/5
            controls=[(x0,y0),(x0+16+skew,y1),(164-x0+skew,y1),(180-x0,y0)]
            self.assertEqual(len(stroke["points"]),41)
            for j,p in enumerate(stroke["points"]):
                # Independent de Casteljau evaluation (do not duplicate MF's sampler).
                q=controls
                while len(q)>1:
                    q=[tuple(a+(b-a)*j/40 for a,b in zip(v,w)) for v,w in zip(q,q[1:])]
                self.assertTrue(all(abs(a-b)<.004 for a,b in zip(p,q[0])),(i,j,p,q))
            self.assertLess(stroke["start"],stroke["end"])
            self.assertGreaterEqual(stroke["start"],.15)
            self.assertLessEqual(stroke["end"],.86)

    @unittest.skipUnless(all(shutil.which(x) for x in ("mf","ffmpeg","ffprobe")), "optional native render")
    def test_production_renders_native_strokes_in_time_window(self):
        with TemporaryDirectory() as d:
            p=Path(d)
            (p/"scene.json").write_text(json.dumps(request()))
            (p/"project.json").write_text(json.dumps({"mode":"pro","width":180,"height":320,"fps":12,"sound":None,
                "shots":[{"kind":"language","source":"scene.json","frames":48}]}))
            report=produce(p/"project.json",p/"metafont.mp4")
            self.assertTrue(report["decode_verified"])
            self.assertEqual(report["shots"][0]["language_workers"][0]["language"],"metafont")
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"metafont.mp4"),
                "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            size=180*320*3
            self.assertEqual(len(raw),48*size)
            first=raw[:size]
            last=raw[-size:]
            self.assertGreater(sum(last[k]>130 and first[k]<95 for k in range(0,size,3)),400)
            self.assertGreater(len({hashlib.sha256(raw[i:i+size]).digest() for i in range(0,len(raw),size)}),23)
