from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import dua_delivery as delivery_gate


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg and FFprobe required")
class TestDeliveryGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root=Path(cls.tmp.name)
        cls.tone=cls.root/"source.m4a"
        cls.alt=cls.root/"rerecorded.m4a"
        for filename,freq in ((cls.tone,360),(cls.alt,725)):
            cls.ff("-f","lavfi","-i",f"sine=f={freq}:r=32000:d=0.64","-c:a","aac",filename)
        cls.body=cls.video("body.mp4","color=c=teal:s=1080x1920:r=25:d=0.64")
        cls.final=cls.video("final.mp4","color=c=teal:s=1080x1920:r=25:d=0.8,"
                            "drawbox=x=0:y=0:w=iw:h=ih:color=navy:t=fill:enable='gte(n,16)'")

        cls.outro=cls.video("approved.mp4","color=c=navy:s=1080x1920:r=25:d=0.16")
        cls.wrong_outro=cls.video("wrong.mp4","color=c=red:s=1080x1920:r=25:d=0.16")

    @staticmethod
    def ff(*args):
        subprocess.run(["ffmpeg","-v","error","-nostdin","-xerror",*map(str,args)],
                       check=True,capture_output=True,timeout=40)

    @classmethod
    def video(cls,name,source,audio=None):
        out=cls.root/name
        cls.ff("-f","lavfi","-i",source,"-i",audio or cls.tone,"-map","0:v","-map","1:a",
               "-c:a","copy","-c:v","libx264","-preset","ultrafast","-crf",0,
               "-threads",2,"-pix_fmt","yuv420p",out)
        return out

    def test_real_render_passes_with_exact_audio_and_outro_prefix(self):
        r=delivery_gate.verify(self.tone,self.body,self.final,self.outro,page_copy=True)
        self.assertTrue(r["ok"],r)
        self.assertEqual((r["body_frames"],r["final_frames"],r["body_audio_packets"]),(16,20,21))

    def test_black_frame_and_picture_change_are_reported(self):
        black=self.video("black.mp4",
            "color=c=teal:s=1080x1920:r=25:d=0.64,drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='eq(n,8)'")
        r=delivery_gate.verify(self.tone,black,self.final,self.outro)
        self.assertFalse(r["ok"])
        self.assertEqual(r["first_black_frames"],[8])
        self.assertFalse(r["checks"]["picture_body_equals_final_prefix"])
        self.assertTrue(r["checks"]["audio_body_equals_final_prefix"])

    def test_audio_changes_even_with_same_duration(self):
        altered=self.video("altered.mp4","color=c=teal:s=1080x1920:r=25:d=0.8",self.alt)
        r=delivery_gate.verify(self.tone,self.body,altered,self.outro)
        self.assertFalse(r["ok"])
        self.assertFalse(r["checks"]["audio_body_equals_final_prefix"])
        self.assertTrue(r["checks"]["picture_body_equals_final_prefix"])

    def test_wrong_outro_rejected_even_with_matching_duration(self):
        r=delivery_gate.verify(self.tone,self.body,self.final,self.wrong_outro)
        self.assertFalse(r["ok"])
        self.assertTrue(r["checks"]["outro_follows_without_gap"])
        self.assertFalse(r["checks"]["approved_outro_matches_final_tail"])

    def test_black_frame_in_final_outro_is_rejected(self):
        black_tail=self.video("black-tail.mp4","color=c=teal:s=1080x1920:r=25:d=0.8,"
            "drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='gte(n,16)'")
        r=delivery_gate.verify(self.tone,self.body,black_tail,self.outro)
        self.assertFalse(r["ok"])
        self.assertTrue(r["checks"]["no_black_frames_in_body"])
        self.assertFalse(r["checks"]["no_black_frames_in_final"])

    def test_outro_cannot_be_skipped(self):
        r=delivery_gate.verify(self.tone,self.body,self.body,self.outro)
        self.assertFalse(r["checks"]["approved_outro_matches_final_tail"])
        self.assertFalse(r["ok"])


if __name__=="__main__":
    unittest.main()
