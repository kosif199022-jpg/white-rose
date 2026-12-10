"""Test pen footprint clipping and actual production output."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import production_hatch
from white_rose.produce import produce


class ProductionHatch(unittest.TestCase):
    shape={"polygon":[[20,20],[150,20],[150,160],[101,160],[101,107],
                      [85,107],[85,160],[20,160]],
           "holes":[[[55,46],[95,46],[95,84],[55,84]]],"passes":2,
           "angle_deg":35,"spacing":17,"stroke_width":4,"paper":"#101010","ink":"#eeeeee"}

    def test_invalid_shapes_rejected(self):
        for patch in (
            {"polygon":[[20,20],[150,150],[20,150],[150,20]]},
            {"holes":[[[5,5],[22,5],[22,22],[5,22]]]},
            {"polygon":[[0,0],[150,150],[150,150]]},
            {"angle_deg":float("nan")},{"passes":True},{"paper":"open.svg"},
        ):
            with self.subTest(patch=patch),self.assertRaises(ValueError):
                production_hatch.prepare({**self.shape,**patch},176,176)

    def test_exact_paper_in_hole_and_notch_and_monotone_reveal(self):
        args=production_hatch.prepare(self.shape,176,176)
        result=list(production_hatch.canvases(*args,width=176,height=176,frames=24))
        visible=[]
        blank=(16,16,16)
        for im,_,_ in result:
            for box in ((56,47,94,83),(87,110,100,155),(0,0,19,175)):
                self.assertEqual(set(im.crop(box).getdata()),{blank})
            visible.append(sum(pixel!=blank for pixel in im.getdata()))
        self.assertEqual(visible[0],0)
        self.assertGreater(visible[12],600)
        self.assertGreater(visible[-1],visible[12]+600)
        self.assertEqual(visible,sorted(visible))
        self.assertEqual(result[-1][2],args[0]["segment_count"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg needed")
    def test_export_draws_on_both_passes_without_inking_hole(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"hatch.json").write_text(json.dumps(self.shape))
            job=root/"job.json"
            job.write_text(json.dumps({"width":176,"height":176,"fps":20,"mode":"pro",
                "sound":"synthetic","shots":[{"kind":"hatch","source":"hatch.json","frames":32}]}))
            out=root/"hatch.mp4"
            r=produce(job,out)
            info=r["shots"][0]["hatch"]
            self.assertTrue(r["decode_verified"])
            self.assertEqual((info["passes"],info["holes"],r["frames"]),(2,1,32))
            self.assertGreater(info["unique_source_canvases"],22)
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",out,
                         "-an","-pix_fmt","gray","-threads","1","-f","rawvideo","-"])
            stride=176*176
            self.assertEqual(len(raw),32*stride)
            def patch(f,x0,y0,x1,y1):
                return [raw[f*stride+y*176+x] for y in range(y0,y1) for x in range(x0,x1)]
            self.assertLess(max(patch(31,63,54,88,77)),27)
            self.assertLess(max(patch(31,89,115,97,155)),27)
            light=lambda f:sum(x>150 for x in patch(f,23,23,147,103))
            self.assertEqual(light(0),0)
            self.assertGreater(light(31),light(12)+300)
