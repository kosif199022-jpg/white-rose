import shutil
import subprocess
from pathlib import Path
import tempfile
import unittest

from white_rose.shot_splice import replace_shot


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class ShotSpliceTests(unittest.TestCase):
    def fixture(self, base, name, color, count, sound=False):
        path = base / (name + ".mp4")
        cmd = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
               f"color={color}:s=96x54:r=24"]
        if sound:
            cmd += ["-f", "lavfi", "-i", "sine=frequency=670:sample_rate=48000",
                    "-c:a", "aac", "-t", str(count / 24)]
        subprocess.run(cmd + ["-frames:v", str(count), "-c:v", "libx264",
                              str(path)], check=True, timeout=25)
        return path

    def test_replaces_only_planned_frames_and_copies_aac(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = self.fixture(root, "main", "blue", 16, sound=True)
            insert = self.fixture(root, "insert", "red", 5)
            out = root / "new.mp4"
            result = replace_shot(master, insert, out, start=5, end=10, fps="24")
            self.assertEqual(result["frames"], 16)
            self.assertTrue(result["audio_preserved"])
            pixels = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(out), "-vf", "scale=1:1",
                 "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], timeout=20)
            colors = [pixels[i] > pixels[i + 2] for i in range(0, len(pixels), 3)]
            self.assertEqual(colors, [False] * 5 + [True] * 5 + [False] * 6)

    def annotate(self, master):
        root = master.parent
        captions = root / "captions.srt"
        captions.write_text("1\n00:00:00,083 --> 00:00:00,458\nوَصَلَ المطرُ\n\n", encoding="utf-8")
        chapter = root / "chapters.txt"
        chapter.write_text(";FFMETADATA1\n[CHAPTER]\nTIMEBASE=1/1000\nSTART=0\nEND=542\ntitle=تحت المطر\n",
                           encoding="utf-8")
        enriched = root / "enriched.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(master), "-i", str(captions),
                        "-i", str(chapter), "-map", "0", "-map", "1:s", "-map_chapters", "2",
                        "-c", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=ara",
                        str(enriched)], check=True, timeout=25)
        return enriched

    def test_arabic_subtitle_and_chapter_survive(self):
        import json
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = self.annotate(self.fixture(root, "main", "blue", 16, sound=True))
            insert = self.fixture(root, "insert", "red", 5)
            out = root / "new.mp4"
            result = replace_shot(master, insert, out, start=5, end=10, fps="24")
            self.assertEqual((result["subtitle_tracks_preserved"], result["chapters_preserved"]), (1, 1))
            chapter = json.loads(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_chapters", "-of", "json", str(out)],
                timeout=20))["chapters"][0]
            self.assertEqual((chapter["tags"]["title"], chapter["start_time"], chapter["end_time"]),
                             ("تحت المطر", "0.000000", "0.542000"))
            subtitles = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(out), "-map", "0:s:0", "-f", "srt", "-"],
                timeout=20).decode("utf-8")
            self.assertIn("00:00:00,083 --> 00:00:00,458\nوَصَلَ المطرُ", subtitles)

    def test_length_mismatch_or_existing_destination_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = self.fixture(root, "main", "blue", 16, sound=True)
            insert = self.fixture(root, "insert", "red", 4)
            out = root / "new.mp4"
            with self.assertRaisesRegex(ValueError, "replacement"):
                replace_shot(master, insert, out, start=5, end=10, fps="24")
            self.assertFalse(out.exists())
            out.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                replace_shot(master, insert, out, start=5, end=9, fps="24")
            self.assertEqual(out.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
