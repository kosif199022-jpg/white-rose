"""Verify a baked color recipe on actual exported frames."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import auto_grade, grade_lut, production_look
from white_rose.produce import produce


class ProductionGradeRecipe(unittest.TestCase):
    def test_recipe_validation(self):
        for spec in (
            {"recipe":{}}, {"recipe":{"file":"sample.cube"}},
            {"recipe":{"contrast":float("nan")}}, {"recipe":{"contrast":True}},
            {"recipe":{"slope":[1, 1, 2]}}, {"recipe":{"power":[1, 1]}},
            {"recipe":{"saturation":1}, "cube_size":65},
            {"recipe":{"saturation":1}, "knobs":{}},
        ):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                production_look.read_grade(spec)
        self.assertIsNone(production_look.compile_grade({"recipe":{"saturation":1}}))

    def test_bake_consumes_exact_auto_grade_recipe(self):
        recipe = auto_grade.auto_grade_correct([[.63,.44,.31]]*100)["recipe"]
        cube, proof = production_look.compile_grade({"recipe":recipe, "cube_size":17})
        self.assertEqual(proof["recipe"], recipe)
        self.assertEqual(proof["cube_sha256"], hashlib.sha256(cube.encode("ascii")).hexdigest())
        self.assertEqual(cube, grade_lut.grade_lut_compile(recipe, 17)["cube"])

    @unittest.skipUnless(all(shutil.which(x) for x in ("ffmpeg","ffprobe")), "FFmpeg required")
    def test_export_corrects_cast_across_graded_shot_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rgb = (158,111,77)
            scene = {"width":128, "height":128, "background":"#9e6f4d",
                     "paper_grain":0, "strokes":[]}
            (root/"scene.json").write_text(json.dumps(scene))
            shot = {"kind":"draw","source":"scene.json","frames":16}
            recipe = auto_grade.auto_grade_correct([[v/255 for v in rgb]]*100)["recipe"]
            job = {"mode":"pro","width":128,"height":128,"fps":16,"sound":"synthetic",
                   "words":[{"start_ms":100,"end_ms":1800,"text":"اختبار الإضاءة"}],
                   "shots":[shot,{**shot,"grade":{"recipe":recipe}}]}
            config = root/"job.json"
            baseline_job = dict(job, shots=[shot, shot])
            def export(opts, output):
                config.write_text(json.dumps(opts))
                return produce(config, output)
            baseline, output = root/"base.mp4", root/"corrected.mp4"
            export(baseline_job, baseline)
            result = export(job, output)
            self.assertEqual(result["frames"],32)
            self.assertEqual(len(result["shot_looks"]),1)
            self.assertEqual(result["shot_looks"][0]["start_frame"],16)
            self.assertEqual(result["shot_looks"][0]["method"],"baked_rgb_recipe")
            self.assertEqual(output.with_suffix(".srt").read_bytes(),
                             baseline.with_suffix(".srt").read_bytes())
            def decode(path, *opts):
                return subprocess.check_output([shutil.which("ffmpeg"),"-v","error",
                                                "-i",str(path),*opts,"-"])
            audio = ("-vn","-f","s16le","-acodec","pcm_s16le")
            self.assertEqual(decode(output,*audio), decode(baseline,*audio))
            video = ("-an","-f","rawvideo","-pix_fmt","rgb24","-threads","1")
            buf, clean = decode(output,*video), decode(baseline,*video)
            stride = 128*128*3
            self.assertEqual(len(buf),32*stride)
            self.assertEqual(buf[:16*stride],clean[:16*stride])
            for frame in (16,23,31):
                pos = stride*frame+(64*128+64)*3
                before, after = clean[pos:pos+3], buf[pos:pos+3]
                self.assertGreater(max(before)-min(before),70)
                self.assertLess(max(after)-min(after),25)
                expected = grade_lut.grade_lut_pixel([v/255 for v in before], recipe)
                self.assertTrue(all(abs(a-b*255)<6 for a,b in zip(after,expected)))
