import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from white_rose.media import captions
from white_rose.produce import produce


REFERENCE = [{"text": "نور", "start_ms": 40, "end_ms": 290},
             {"text": "نور", "start_ms": 420, "end_ms": 665},
             {"text": "بعيد", "start_ms": 710, "end_ms": 980}]


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe") and shutil.which("fc-match"),
                     "FFmpeg and Fontconfig required")
class ExactLyricsTest(unittest.TestCase):
    def setup_files(self, folder, cues, *, background="#182536"):
        p=Path(folder)
        for i, color in enumerate(("#26a1bd","#ba487c")):
            scene={"width":144,"height":256,"paper_grain":0,"background":background,
                   "strokes":[{"points":[[41+i*34,66],[45+i*34,90]],"radius":5,"color":color}]}
            (p/f"scene{i}.json").write_text(json.dumps(scene))
        (p/"approved.json").write_text(json.dumps({"words":REFERENCE},ensure_ascii=False),encoding="utf8")
        (p/"lyrics.srt").write_text(captions({"words":cues})["srt"],encoding="utf8")
        j={"fps":24,"width":144,"height":256,"mode":"pro","sound":"synthetic","srt_file":"lyrics.srt",
           "burn_captions":{"style":"white","layout":"vertical_safe"},"lyric_reference":"approved.json",
           "shots":[{"kind":"draw","source":f"scene{i}.json","frames":12} for i in range(2)]}
        (p/"project.json").write_text(json.dumps(j))
        return p

    def test_checks_order_uneven_times_and_new_caption_pixels_on_both_sides_of_a_cut(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.setup_files(d,REFERENCE)
            mp4=p/"deliver.mp4"
            r=produce(p/"project.json",mp4)
            lyrics=r["lyric_review"]
            self.assertTrue(lyrics["exact_words_and_times"])
            self.assertEqual(lyrics["cue_count"],3)
            self.assertEqual(lyrics["video_sha256"],hashlib.sha256(mp4.read_bytes()).hexdigest())
            self.assertEqual(lyrics["subtitle_sha256"],hashlib.sha256(mp4.with_suffix(".srt").read_bytes()).hexdigest())
            self.assertEqual(lyrics["reference_sha256"],hashlib.sha256((p/"approved.json").read_bytes()).hexdigest())
            samples=lyrics["visible_samples"][1]["frames"]
            self.assertLess(samples[0],12)
            self.assertGreaterEqual(samples[-1],12)
            self.assertTrue(r["burn_captions"]["edited_audio_packets_unchanged"])

    def test_missing_repeat_and_shifted_time_fail_before_publication(self):
        for cues in ([REFERENCE[0],REFERENCE[2]],
                     [REFERENCE[0],{**REFERENCE[1],"start_ms":421},REFERENCE[2]]):
            with self.subTest(cues=cues), tempfile.TemporaryDirectory() as d:
                p=self.setup_files(d,cues)
                with self.assertRaisesRegex(ValueError,"lyric reference mismatch"):
                    produce(p/"project.json",p/"failed.mp4")
                self.assertFalse((p/"failed.mp4").exists())

    def test_white_on_white_is_not_accepted_as_readable_by_the_bright_caption_gate(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.setup_files(d,REFERENCE,background="#ffffff")
            with self.assertRaisesRegex(ValueError,"lyric visibility"):
                produce(p/"project.json",p/"washed-out.mp4")
            self.assertFalse((p/"washed-out.mp4").exists())

