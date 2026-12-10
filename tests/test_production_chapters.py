"""Prove Arabic chapter markers and stream preservation on exported MP4."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import production_chapters
from white_rose.produce import produce
from test_picture_wipe import job


def probe(path, *args):
    return json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", *args, "-of", "json", str(path)]))


class ProductionChapters(unittest.TestCase):
    def test_chapter_count_and_title_constraints(self):
        for bad in [None, [], ["One"], [None, "Two"], ["First", "  "], ["First", 1],
                    ["First", "two\n[CHAPTER]"], ["First", "\u2028"], ["First", "Two"+chr(92)], ["ش"*121, None]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                production_chapters.titles(bad, 2)
        self.assertEqual(production_chapters.titles(["عنوان", None], 2), ["عنوان", None])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_chapters_roundtrip_and_packet_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            job(root, "from_left")
            plan = root / "job.json"
            d = json.loads(plan.read_text())
            d["fps"] = 24
            d["shots"][0]["frames"] = 13
            d["shots"][1]["frames"] = 24
            d["shots"].append({"kind": "draw", "source": "scene0.json", "frames": 13})
            d["transitions"] = [{"after_shot": 1, "type": "dissolve", "frames": 7}]
            plan.write_text(json.dumps(d))
            clean = root/"bare.mp4"
            produce(plan, clean)
            titles = ["البداية = ١؛ #ليل \\ الفجر", "الفجر;", None]
            d["chapters"] = titles
            plan.write_text(json.dumps(d))
            out = root/"with_chapters.mp4"
            proved = produce(plan, out)
            self.assertEqual(proved["frames"], 50)
            self.assertEqual(probe(clean, "-show_chapters")["chapters"], [])
            rows = probe(out, "-show_chapters")["chapters"]
            self.assertEqual([(r["start"],r["end"],r["tags"]["title"]) for r in rows],
                             [(0,542,titles[0]),(542,2083,titles[1])])
            for stream in ("a:0", "v:0"):
                args = ["-select_streams",stream,"-show_packets","-show_data_hash","sha256",
                        "-show_entries","packet=pts_time,dts_time,duration_time,data_hash"]
                with self.subTest(stream=stream):
                    old = probe(clean,*args)["packets"]
                    self.assertGreater(len(old), 20)
                    self.assertEqual(probe(out,*args)["packets"], old)
            self.assertEqual(out.with_suffix(".srt").read_bytes(),clean.with_suffix(".srt").read_bytes())
