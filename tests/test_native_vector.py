import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce


SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 128"><rect width="96" height="128" fill="#203040"/><path d="M 10 10 C 15 20 30 30 35 10" stroke="#cc8811" stroke-width="3" fill="none"/><g transform="translate(20,30)"><circle cx="28" cy="34" r="17" fill="#ee9b35"/></g></svg>'


def run(folder, svg):
    p=Path(folder)
    (p/"scene.svg").write_text(svg)
    (p/"job.json").write_text(json.dumps({"mode":"pro","width":96,"height":128,"fps":12,
       "sound":None,"shots":[{"kind":"vector","source":"scene.svg","frames":12}]}))
    return produce(p/"job.json",p/"out.mp4")


@unittest.skipUnless(all(shutil.which(c) for c in ("inkscape","ffmpeg","ffprobe")),"needs Inkscape and FFmpeg")
class NativeVector(unittest.TestCase):
    def test_native_svg_marks_are_visible_for_the_whole_shot(self):
        with tempfile.TemporaryDirectory() as folder:
            proof=run(folder,SVG)
            self.assertEqual(proof["frames"],12)
            self.assertIn("Inkscape",proof["shots"][0]["vector"]["renderer"])
            self.assertEqual(proof["shots"][0]["vector"]["shape_count"],3)
            pix=subprocess.check_output(["ffmpeg","-v","error","-i",str(Path(folder)/"out.mp4"),"-an",
                                         "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(pix),12*96*128*3)
            for f in (0,11):
                at=lambda x,y:((f*128+y)*96+x)*3
                self.assertGreater(pix[at(48,64)],211)
                self.assertLess(pix[at(10,64)],50)

    def test_rejects_outside_references_markup_and_nonnumeric_paths(self):
        for evil in ('<image href="file:///not-a-user-artwork.png"/>',
                     '<g style="fill:url(https://not-a-user-artwork.test/x)"/>',
                     '<script>example()</script>','<path d="M1 1 L1e999 2"/>',
                     '<rect width="20" height="20" onload="x()"/>'):
            with self.subTest(svg=evil),tempfile.TemporaryDirectory() as folder:
                doc='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 128">'+evil+'</svg>'
                with self.assertRaisesRegex(ValueError,"vector SVG"):
                    run(folder,doc)
                self.assertFalse((Path(folder)/"out.mp4").exists())
