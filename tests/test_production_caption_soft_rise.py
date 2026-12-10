"""Check real Arabic caption motion and stable audio/timing."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import burn_captions, produce


class CaptionSoftRise(unittest.TestCase):
    cue={"text":"هُدوءُ اللَّيل","start_ms":250,"end_ms":1750}
    config={"layout":"vertical_safe","style":"white","motion":"soft_rise"}

    def test_contiguous_authored_frame_window_and_plain_text(self):
        body,details=burn_captions.compile_ass(self.config,[self.cue],216,384,24,48)
        events=[line for line in body.splitlines() if line.startswith("Dialogue")]
        self.assertEqual(details["cue_frame_ranges"],[[6,42]])
        self.assertEqual(len(events),sum(details["motion"]["event_counts"]))
        self.assertTrue(all(line.endswith(self.cue["text"]) for line in events))
        events=[line.split(",") for line in events]
        self.assertEqual(events[0][1],"0:00:00.25")
        self.assertEqual(events[-1][2],"0:00:01.75")
        self.assertEqual([row[2] for row in events[:-1]],[row[1] for row in events[1:]])
        for c in (dict(self.config,backplate="dark"),dict(self.config,layout=None),
                  dict(self.config,word_highlight=[1]),dict(self.config,motion="unsupported")):
            with self.subTest(c=c),self.assertRaises(ValueError):
                burn_captions.compile_ass(c,[self.cue],216,384,24,48)

    @unittest.skipUnless(all(shutil.which(x) for x in ("ffmpeg","ffprobe","fc-match")), "local renderer required")
    def test_exported_raster_rises_and_audio_packets_match(self):
        family=subprocess.check_output(["fc-match","-f","%{family}",burn_captions.FONT],encoding="utf8")
        if burn_captions.FONT not in family.split(","):
            self.skipTest("Noto Naskh Arabic required")
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            job=root/"project.json"
            (root/"scene.json").write_text(json.dumps(
                {"width":216,"height":384,"background":"#101021","paper_grain":0,"strokes":[]}))
            p={"mode":"pro","width":216,"height":384,"fps":24,"sound":"synthetic",
               "shots":[{"kind":"draw","source":"scene.json","frames":48}],"words":[self.cue]}
            job.write_text(json.dumps(p))
            base=root/"baseline.mp4"
            produce.produce(job,base)
            job.write_text(json.dumps({**p,"burn_captions":self.config}))
            out=root/"motion.mp4"
            receipt=produce.produce(job,out)
            self.assertTrue(receipt["decode_verified"])
            self.assertEqual(receipt["frames"],48)
            self.assertTrue(receipt["burn_captions"]["edited_audio_packets_unchanged"])
            self.assertEqual(out.with_suffix(".srt").read_bytes(),base.with_suffix(".srt").read_bytes())
            motion=receipt["burn_captions"]["motion"]
            self.assertEqual(motion["verified_raster_poses"],sum(motion["event_counts"]))
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",out,"-an","-pix_fmt","gray",
                                         "-threads","1","-f","rawvideo","-"])
            size=216*384
            self.assertEqual(len(raw),size*48)
            def measure(frame):
                pixels=raw[frame*size:(frame+1)*size]
                mass=[max(0,p-35) for p in pixels]
                total=sum(mass)
                y=sum((i//216)*p for i,p in enumerate(mass))/total if total else None
                return total,y
            self.assertEqual(measure(5)[0],0)
            self.assertEqual(measure(42)[0],0)
            first,settled=measure(6),measure(16)
            self.assertGreater(first[0],0)
            self.assertGreater(settled[0],2*first[0])
            self.assertGreater(first[1],settled[1]+3)
