"""Drive measured mastering all the way through the exported AAC."""
import array
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import wave

from test_picture_wipe import decode
from white_rose.loudness_master import decision, finish, options
from white_rose.produce import produce


class LoudnessMaster(unittest.TestCase):
    def test_peak_protection_and_bounded_schema(self):
        spec=options({"target_lufs":-16,"max_true_peak_dbtp":-1.5})
        quiet={"lufs":-32,"true_peak_dbtp":-5.5}
        gain=decision(spec,quiet)
        self.assertEqual(gain["applied_gain_db"],3.25)
        self.assertEqual(gain["limited_by"],"true_peak_headroom")
        with self.assertRaisesRegex(ValueError,"AAC exceeds"):
            finish(spec,quiet,gain,{"lufs":-29,"true_peak_dbtp":-1.3})
        for x in (None,{"target_lufs":True},{"target_lufs":float("nan")},{"max_true_peak_dbtp":0},{"filter":"bad"}):
            with self.subTest(x=x),self.assertRaises(ValueError): options(x)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_production_preserves_video_and_cues_and_verifies_aac(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=s=96x128:r=12",
                            "-t","3","-c:v","libx264",str(p/"clip.mp4")],check=True)
            freq=48000
            samples=array.array("h",(round(1800*math.sin(math.tau*440*i/freq)) for i in range(3*freq)))
            with wave.open(str(p/"bed.wav"),"wb") as w:
                w.setparams((1,2,freq,0,"NONE","not compressed"))
                w.writeframes(samples.tobytes())
            project={"mode":"pro","width":96,"height":128,"fps":12,"sound":"bed.wav",
                     "shots":[{"kind":"clip","source":"clip.mp4","frames":36}],
                     "words":[{"text":"الصورة ثابتة والتوقيت محفوظ","start_ms":190,"end_ms":2420}]}
            q=p/"request.json"
            q.write_text(json.dumps(project)); a=p/"base.mp4"
            ordinary=produce(q,a)
            project["audio_master"]={"target_lufs":-16,"max_true_peak_dbtp":-1.5}
            q.write_text(json.dumps(project)); b=p/"master.mp4"
            m=produce(q,b)
            self.assertEqual(m["cut_ranges"],ordinary["cut_ranges"])
            self.assertEqual(a.with_suffix(".srt").read_bytes(),b.with_suffix(".srt").read_bytes())
            data=["-an","-c:v","copy","-f","h264"]
            self.assertEqual(decode(a,data),decode(b,data))
            self.assertEqual(m["frames"],36)
            proof=m["audio_master"]
            self.assertLess(proof["before"]["lufs"],-25)
            self.assertAlmostEqual(proof["after_aac"]["lufs"],-16,delta=0.6)
            self.assertLessEqual(proof["after_aac"]["true_peak_dbtp"],-1.5)
            self.assertIsNone(proof["limited_by"])
            self.assertTrue(proof["within_one_lu"])
            subprocess.run(["ffmpeg","-v","error","-i",str(p/"bed.wav"),"-c:a","aac",
                            str(p/"original.m4a")],check=True)
            project["sound"]="original.m4a"
            q.write_text(json.dumps(project))
            with self.assertRaisesRegex(ValueError,"preserved AAC"):
                produce(q,p/"refused.mp4")
            self.assertFalse((p/"refused.mp4").exists())
