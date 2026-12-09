import json
from pathlib import Path
import shutil
import tempfile
import unittest
from white_rose.caption_import import load_srt
from white_rose.produce import produce
from white_rose.production_captions import load_lrc_cues

ROOT = Path(__file__).resolve().parents[1]
ENHANCED = "[00:00.20]<00:00.20>يَا <00:01.00>رَبِّ\n[00:02.00]\n"

class TestProductionLrc(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root/"words.lrc"

    def read(self, source, unit="word"):
        self.source.write_text(source, encoding="utf-8-sig")
        return load_lrc_cues(self.source, unit, 48, 16)

    def test_enhanced_words_and_line(self):
        word, proof = self.read(ENHANCED)
        self.assertEqual(word, [
            {"text": "يَا", "start_ms": 200, "end_ms": 1000},
            {"text": "رَبِّ", "start_ms": 1000, "end_ms": 2000},
        ])
        self.assertEqual(proof["end_policy"], "source_timestamps")
        self.assertEqual(self.read(ENHANCED, "line")[0], [
            {"text": "يَا رَبِّ", "start_ms": 200, "end_ms": 2000}
        ])
        repeated = "[00:00.20]<00:00.20>يَا <00:01.00>يَا\n[00:02.00]\n"
        self.assertEqual([i["text"] for i in self.read(repeated)[0]], ["يَا", "يَا"])

    def test_plain_never_estimates_word_timing(self):
        text = "[00:00.20] أول سطر\n[00:01.20] ثاني سطر\n"
        with self.assertRaisesRegex(ValueError, "enhanced"):
            self.read(text)
        cues, proof = self.read(text, "line")
        self.assertEqual(cues[-1], {"text": "ثاني سطر", "start_ms": 1200, "end_ms": 3000})
        self.assertEqual(proof["end_policy"], "video_end_for_final_plain_line")

    def test_incomplete_and_out_of_bounds_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "closing"):
            self.read(ENHANCED.splitlines()[0], "line")
        with self.assertRaisesRegex(ValueError, "timeline"):
            self.read(ENHANCED.replace("[00:02.00]", "[00:05.00]"))
        with self.assertRaisesRegex(ValueError, "offset"):
            self.read("[offset:+500]\n" + ENHANCED)
        with self.assertRaisesRegex(ValueError, "200"):
            self.read("x" * 200001)

    def test_exclusive_inputs(self):
        p = ROOT/"examples"/"lrc-production.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        data["words"] = []
        cfg = self.root/"job.json"
        cfg.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "only one"):
            produce(cfg, self.root/"out.mp4")
        self.assertFalse((self.root/"out.mp4").exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg tools not installed")
    def test_render_and_roundtrip_subtitles(self):
        out = self.root/"proof.mp4"
        r = produce(ROOT/"examples"/"lrc-production.json", out)
        self.assertTrue(r["decode_verified"])
        self.assertEqual(r["frames"], 64)
        self.assertEqual(r["caption_source"]["unit"], "word")
        self.assertEqual(r["burn_captions"]["cue_frame_ranges"], [[8, 20], [20, 32], [32, 44], [44, 56]])
        track = load_srt(out.with_suffix(".srt"))["cues"]
        self.assertEqual([x["text"] for x in track], ["ضَوْءٌ", "فَوْقَ", "مَاءِ", "اللَّيْلِ"])
        self.assertEqual([x["start_ms"] for x in track], [500, 1250, 2000, 2750])
