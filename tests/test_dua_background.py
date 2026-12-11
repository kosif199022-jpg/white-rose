from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.dua_background import render, GateError


def ff(*args):
    return subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-xerror", *map(str,args)],
                          capture_output=True, check=True, timeout=90).stdout


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class BackgroundTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.audio = cls.root/"input.m4a"
        ff("-f","lavfi","-i","sine=f=443:r=32000:d=0.96","-c:a","aac",cls.audio)
        cls.red, cls.blue, cls.green = [cls.make(k,d) for k,d in
                                       [("red","0.44"),("blue","0.8"),("green","0.92")]]
        cls.copy = cls.root/"renamed.mov"
        shutil.copyfile(cls.red,cls.copy)

    @classmethod
    def make(cls, color, length):
        out = cls.root/(color+".mp4")
        ff("-f","lavfi","-i",f"color=c={color}:s=352x160:r=25:d={length}",
           "-c:v","libx264","-threads","2",out)
        return out

    def test_two_real_cuts_keep_audio_and_skip_identical_copy(self):
        target = self.root/"render.mp4"
        proof = render(self.audio,[self.blue,self.red,self.copy],[9,15],target)
        self.assertEqual([(m["start_frame"],m["end_frame_exclusive"]) for m in proof["shots"]],
                         [(0,9),(9,24)])
        self.assertTrue(proof["audio_unchanged"])
        self.assertEqual(proof["frames"],24)
        raw = ff("-i",target,"-vf","select='eq(n,0)+eq(n,8)+eq(n,9)+eq(n,23)',crop=2:2",
                 "-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-")
        self.assertEqual(len(raw),48)
        for i in (0,12):
            self.assertGreater(raw[i],190)
            self.assertLess(raw[i+2],35)
        for i in (24,36):
            self.assertGreater(raw[i+2],190)
            self.assertLess(raw[i],35)

    def test_used_digest_excludes_renamed_copy(self):
        import hashlib
        used = hashlib.sha256(self.red.read_bytes()).hexdigest()
        out = self.root/"rotation.mp4"
        result = render(self.audio,[self.red,self.copy,self.blue,self.green],[9,15],out,used=[used])
        self.assertNotIn(used,{s["sha256"] for s in result["shots"]})
        self.assertEqual(len(result["shots"]),2)
        self.assertEqual(set(result["used_sha256"]),{used} | {s["sha256"] for s in result["shots"]})

    def test_duplicate_only_fails_without_output(self):
        out = self.root/"reject.mp4"
        with self.assertRaisesRegex(GateError,"unused"):
            render(self.audio,[self.red,self.copy],[9,15],out)
        self.assertFalse(out.exists())

    def test_timing_mismatch_and_existing_file_fail(self):
        out = self.root/"exists.mp4"
        out.write_bytes(b"keep")
        with self.assertRaisesRegex(GateError,"new"):
            render(self.audio,[self.red,self.blue],[9,15],out)
        self.assertEqual(out.read_bytes(),b"keep")
        with self.assertRaisesRegex(GateError,"durations"):
            render(self.audio,[self.red],[4],self.root/"mismatch.mp4")

    def test_remuxed_picture_cannot_fill_a_second_slot(self):
        remux = self.root/"remux.mov"
        ff("-i",self.blue,"-map","0:v:0","-c:v","copy","-metadata","title=Repacked",remux)
        self.assertNotEqual(remux.read_bytes(),self.blue.read_bytes())
        out = self.root/"remux-reject.mp4"
        with self.assertRaisesRegex(GateError,"unused"):
            render(self.audio,[self.blue,remux],[9,15],out)
        self.assertFalse(out.exists())

    def test_video_history_excludes_remux_with_distinct_file_hash(self):
        remux = self.root/"rewrapped.mov"
        ff("-i",self.blue,"-map","0:v:0","-c:v","copy","-metadata","title=New label",remux)
        first = render(self.audio,[self.red,self.blue],[9,15],self.root/"first.mp4")
        out = self.root/"history-reject.mp4"
        with self.assertRaisesRegex(GateError,"unused"):
            render(self.audio,[remux,self.green],[9,15],out,
                   used=first["used_sha256"],used_video=first["used_video_sha256"])
        self.assertFalse(out.exists())
