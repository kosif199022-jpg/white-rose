import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import production_look
from white_rose.local_edit import edit
from white_rose.produce import produce


class ProductionAutoGrade(unittest.TestCase):
    def test_limits(self):
        for value in ({"auto": []}, {"auto": {"strength": True}},
                      {"auto": {"sample_frame": 24}}, {"auto": {"sample_frame": -1}},
                      {"auto": {"target_mid": float("nan")}}, {"auto": {"strength": 0}},
                      {"auto": {"file": "look.cube"}}, {"auto": {}, "knobs": {}}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                production_look.read_grade(value, frames=24)
        plan = production_look.read_grade({"auto": {}}, frames=24)
        for pixels in (b"", bytes(24*24*3)):
            with self.subTest(length=len(pixels)), self.assertRaises(ValueError):
                production_look.compile_auto(pixels, plan)

    @unittest.skipUnless(all(shutil.which(x) for x in ("ffmpeg","ffprobe")), "FFmpeg required")
    def test_selects_real_nonzero_frame_before_grading_whole_shot(self):
        ff = shutil.which("ffmpeg")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root/"two-casts.mp4"
            subprocess.run([ff,"-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","96x96",
                            "-r","16","-i","-","-c:v","libx264","-pix_fmt","yuv420p",
                            "-threads","1",source],check=True, input=
                            bytes((156,108,70))*96*96*16 + bytes((78,108,160))*96*96*16)
            shot={"kind":"clip","source":source.name,"frames":32}
            job={"mode":"pro","width":96,"height":96,"fps":16,"sound":"synthetic",
                 "words":[{"start_ms":250,"end_ms":1700,"text":"ضوء بارد"}],"shots":[shot]}
            config=root/"job.json"
            def export(name, grade):
                config.write_text(json.dumps(dict(job,shots=[{**shot,**grade}])))
                path=root/f"{name}.mp4"
                return path,produce(config,path)
            base,_=export("base",{})
            out,result=export("grade",{"grade":{"auto":{"sample_frame":23,"strength":1}}})
            entry=result["shot_looks"][0]
            self.assertEqual((entry["method"],entry["sample_frame"],entry["samples"]),
                             ("sampled_auto_grade",23,576))
            self.assertGreater(entry["recipe"]["slope"][0],entry["recipe"]["slope"][2])
            self.assertEqual(result["frames"],32)
            self.assertTrue(result["decode_verified"])
            self.assertLess(entry["sample_after_estimate"]["cast"],entry["sample_before"]["cast"])
            def data(path,*args):
                return subprocess.check_output([ff,"-v","error","-i",path,*args,"-"])
            aud=("-vn","-f","s16le","-acodec","pcm_s16le")
            self.assertEqual(data(base,*aud),data(out,*aud))
            self.assertEqual(base.with_suffix(".srt").read_bytes(),out.with_suffix(".srt").read_bytes())
            def center(path, n):
                raw=data(path,"-an","-vf",f"select=eq(n\\,{n})","-frames:v","1",
                         "-f","rawvideo","-pix_fmt","rgb24","-threads","1")
                idx=(48*96+48)*3
                self.assertEqual(len(raw),96*96*3)
                return tuple(raw[idx:idx+3])
            for n in (16,23,31):
                before,after=center(base,n),center(out,n)
                self.assertGreater(before[2]-before[0],65)
                self.assertLess(abs(after[2]-after[0]),25)
            self.assertNotEqual(center(base,0),center(out,0))

            # A local trim starts at the blue half of the source. The selected
            # frame must be relative to the trim, not to the whole source file.
            trimmed={"file":source.name,"start_ms":1000,"frames":16,"reading_hold_frames":4,
                     "grade":{"auto":{"sample_frame":2,"strength":1}}}
            edit_job={"width":96,"height":96,"fps":16,"clips":[trimmed]}
            config.write_text(json.dumps(edit_job))
            receipt=edit(config,root/"trim.mp4")
            self.assertGreater(receipt["shot_looks"][0]["recipe"]["slope"][0],
                               receipt["shot_looks"][0]["recipe"]["slope"][2])
            trimmed["grade"]["auto"]["sample_frame"]=12
            config.write_text(json.dumps(edit_job))
            with self.assertRaisesRegex(ValueError,"within the active shot"):
                edit(config,root/"outside.mp4")
            self.assertFalse((root/"outside.mp4").exists())
