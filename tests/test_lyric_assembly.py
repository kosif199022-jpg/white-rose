"""Verify chapters longer than the 20-second single-production guard."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.caption_import import load_srt
from white_rose.lyric_assembly import assemble
from white_rose.produce import produce


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe") and shutil.which("fc-match"),
                     "FFmpeg and Fontconfig required")
class LyricAssembly(unittest.TestCase):
    def test_exact_repeats_and_untouched_picture_and_master_audio_at_seam(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)
            def ff(*args):
                subprocess.run(["ffmpeg","-v","error",*map(str,args)],check=True)
            expected=[]
            for i,color in enumerate(("0x163454","0x223842")):
                clip=p/f"p{i}.mp4"
                ff("-f","lavfi","-i",f"color=c={color}:s=144x256:r=12","-t","16",
                   "-c:v","libx264",clip)
                start=14500 if i==0 else 100
                cues=[{"text":"نور","start_ms":start,"end_ms":start+550},
                      {"text":"بعيد","start_ms":start+630,"end_ms":start+1000}]
                expected.extend({**c,"start_ms":c["start_ms"]+i*16000,"end_ms":c["end_ms"]+i*16000}
                                for c in cues)
                ref=p/"ref.json";ref.write_text(json.dumps({"words":cues}))
                settings={"mode":"pro","width":144,"height":256,"fps":12,"sound":"synthetic","words":cues,
                          "lyric_reference":ref.name,"burn_captions":{"style":"white","layout":"vertical_safe"},
                          "shots":[{"kind":"clip","source":clip.name,"frames":96} for _ in range(2)]}
                q=p/"job.json";q.write_text(json.dumps(settings))
                produce(q,p/f"chapter{i}.mp4")
            master=p/"master.m4a"
            ff("-f","lavfi","-i","sine=frequency=330:sample_rate=48000:duration=32",
               "-c:a","aac",master)
            cfg={"chapters":["chapter0.mp4","chapter1.mp4"],"master_aac":master.name,"approved_words":expected}
            ref=p/"assembly.json"; ref.write_text(json.dumps(cfg))
            stitched=p/"assembled.mp4"
            report=assemble(ref,stitched)
            self.assertEqual(report["duration_ms"],32000)
            self.assertEqual(report["frames"],384)
            self.assertEqual(report["picture_packets_verified"],384)
            self.assertEqual(report["chapters"][1]["start_ms"],16000)
            self.assertTrue(report["master_audio"]["packet_payload_and_timing_match"])
            self.assertEqual(report["master_input_sha256"],hashlib.sha256(master.read_bytes()).hexdigest())
            self.assertEqual(load_srt(stitched.with_suffix(".srt"))["cues"],expected)
            self.assertEqual(report["video_sha256"],hashlib.sha256(stitched.read_bytes()).hexdigest())
            wrong={**cfg,"approved_words":[expected[0],expected[1],expected[3]]}
            ref.write_text(json.dumps(wrong))
            with self.assertRaisesRegex(ValueError,"full approved transcript"):
                assemble(ref,p/"missing-repeat.mp4")
            self.assertFalse((p/"missing-repeat.mp4").exists())
            ref.write_text(json.dumps({k:v for k,v in cfg.items() if k!="master_aac"}))
            with self.assertRaisesRegex(ValueError,"replacing chapter sound"):
                assemble(ref,p/"unapproved-mute.mp4")
            tamper=p/"chapter1.srt"
            tamper.write_text(tamper.read_text().replace("نور","صوت"))
            ref.write_text(json.dumps(cfg))
            with self.assertRaisesRegex(ValueError,"does not match its reviewed receipt"):
                assemble(ref,p/"tampered.mp4")
            self.assertFalse((p/"tampered.mp4").exists())
