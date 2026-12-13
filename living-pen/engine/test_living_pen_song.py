"""Song engine: camera measure, caption timing, Arabic typesetting, cast registry, still-photo remake.

Synthetic inputs only (no reel, no lyrics, no font in the repo). Tests that need ffmpeg, OpenCV,
an Arabic font or libraqm skip with the reason when those are missing.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

from living_pen import audio_sync, calligraphy
from living_pen.cast import ids, load, prompt

HAS_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
try:
    import cv2  # noqa: F401
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
HAS_FONT = calligraphy.find_font() is not None


def _write_video(path, frames, fps):
    h, w = frames[0].shape[:2]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}",
                          "-r", str(fps), "-i", "-", "-c:v", "libx264", "-qp", "0", "-pix_fmt", "yuv420p", path],
                         stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.astype(np.uint8).tobytes())
    p.stdin.close()
    assert p.wait() == 0


class KashidaTest(unittest.TestCase):
    def test_slots_skip_non_joining_letters_and_keep_marks(self):
        self.assertEqual(calligraphy.kashida("الدنيا", 2), "الدنيــا")
        self.assertEqual(calligraphy.kashida("بنعيشا", 3), "بنعيشـــا")
        self.assertEqual(calligraphy.kashida("مرّة", 1, "first"), "مـرّة")
        self.assertEqual(calligraphy.kashida("ورد", 2), "ورد")          # nothing joins forward
        self.assertEqual(calligraphy.kashida_slots("بَحر"), [2, 3])       # after the fatha, not inside it


@unittest.skipUnless(HAS_FONT, "no Arabic font (set LIVING_PEN_FONT or install fonts-hosny-amiri)")
class TypesetTest(unittest.TestCase):
    def test_line_is_right_to_left_and_words_appear_on_their_onsets(self):
        w, h, parts = calligraphy.layout_line("سطر أول من الكلام", 60)
        xs = [x for _, x in parts]
        self.assertEqual(xs, sorted(xs, reverse=True))                   # first word on the right
        a = np.array(calligraphy.line_at("سطر أول", [0.0, 1.0], 0.5, size=60))[..., 3]
        b = np.array(calligraphy.line_at("سطر أول", [0.0, 1.0], 1.5, size=60))[..., 3]
        self.assertGreater(a[:, a.shape[1] // 2:].sum(), 0)              # right half (word 1) drawn
        self.assertEqual(a[:, :a.shape[1] // 3].sum(), 0)                   # word 2 not yet
        self.assertGreater(b[:, :b.shape[1] // 3].sum(), 0)              # word 2 arrived

    def test_stack_rows(self):
        im = calligraphy.stack(["الدنيا", "بنعيشا", "مرّة"], size=50)
        self.assertGreater(im.height, 2 * 50)
        self.assertGreater(np.array(im)[..., 3].sum(), 0)


@unittest.skipUnless(HAS_FFMPEG and HAS_CV2, "needs ffmpeg + opencv")
class MotionMeasureTest(unittest.TestCase):
    def test_still_photo_pan_is_measured(self):
        from living_pen.motion_measure import measure, pan_crop
        rng = np.random.default_rng(3)
        big = cv2.GaussianBlur(rng.integers(0, 255, (240, 520)).astype(np.float32), (0, 0), 3)
        big = (big - big.min()) / (big.max() - big.min()) * 255
        fps, v = 10, 12.0                                                 # content moves right 12 px/s
        frames = [big[:, int(round(200 - v * k / fps)):int(round(200 - v * k / fps)) + 180] for k in range(5 * fps)]
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "pan.mp4")
            _write_video(p, frames, fps)
            m = measure(p, step=1.0, width=180)
        self.assertTrue(m["still_photo"], m)
        self.assertAlmostEqual(m["pan_px_s"][0], v, delta=1.0)
        self.assertAlmostEqual(m["pan_px_s"][1], 0.0, delta=0.5)
        self.assertEqual(pan_crop(2.0, 230, 7.5), 215.0)


@unittest.skipUnless(HAS_FFMPEG, "needs ffmpeg")
class CaptionTimingTest(unittest.TestCase):
    def test_events_rows_and_alignment(self):
        fps, w, h = 10, 200, 360
        band = (20, 160, 160, 60)
        frames = []
        for k in range(6 * fps):
            f = np.full((h, w), 40, np.uint8)
            t = k / fps
            if 1.0 <= t < 2.5:
                f[170:190, 40:180] = 255                                   # caption 1, row 0
            if 1.5 <= t < 2.5:
                f[195:212, 50:170] = 255                                   # caption 1, row 1
            if 3.5 <= t < 5.0:
                f[170:190, 30:150] = 255                                   # caption 2
            frames.append(f)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "cap.mp4")
            _write_video(p, frames, fps)
            ev = audio_sync.caption_events(p, band=band, fps=fps)
            segs = audio_sync.caption_rows(p, band, [(5, 30), (33, 55)], fps=fps)
            self.assertEqual(len(ev), 2, ev)
            self.assertAlmostEqual(ev[0][0], 1.0, delta=0.15)
            self.assertAlmostEqual(ev[1][1], 5.0, delta=0.15)
            self.assertEqual([s["row"] for s in segs], [0, 1, 0])
            self.assertAlmostEqual(segs[1]["on"], 1.5, delta=0.15)
            self.assertEqual(len(audio_sync.group_rows(segs)), 2)
            with self.assertRaises(PermissionError):
                audio_sync.crops(p, ev, band, os.path.join(d, "c"))
            self.assertEqual(len(audio_sync.crops(p, ev, band, os.path.join(d, "c"), approved=True)), 2)
        words = audio_sync.align_lines(["سطر أول", "سطر تاني طويل"], [(1.0, 2.5), (3.5, 5.0)],
                                       whisper=[("x", 1.1), ("y", 1.7)])
        self.assertEqual([x["t"] for x in words[:2]], [1.1, 1.7])               # whisper counts match
        self.assertEqual(words[2]["t"], 3.5)                                   # spread by letters
        self.assertTrue(words[2]["t"] < words[3]["t"] < words[4]["t"] < 5.0)
        with self.assertRaises(ValueError):
            audio_sync.align_lines(["a"], [])


class CastTest(unittest.TestCase):
    def test_registry_has_words_and_lessons_but_no_images_or_links(self):
        self.assertIn("el-ragel-wel-sit", ids())
        c = load("el-ragel-wel-sit")
        p = prompt(c, "They sit on old stone stairs.", mood="golden hour")
        for must in ("side braid", "round black glasses", "burgundy scarf", "no text", "They sit"):
            self.assertIn(must, p)
        raw = json.dumps(c)
        self.assertNotIn("http", raw)
        self.assertTrue(any("الملامح" in x for x in c["lessons"]))
        with self.assertRaises(KeyError):
            load("nobody")

    def test_gen_dry_run_needs_no_key_and_sends_refs(self):
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "living_pen", "song")
        out = subprocess.run([sys.executable, os.path.join(here, "gen.py"), os.path.join(here, "scenes.example.json"),
                              "unused", "--ref", "https://example.invalid/a.jpg", "--dry-run"],
                             capture_output=True, text=True, check=True).stdout
        b = json.loads(out)
        self.assertEqual(len(b), 3)
        self.assertEqual(b[0]["image_urls"], ["https://example.invalid/a.jpg"])
        self.assertIn("crimson red belted wool coat-dress", b[0]["prompt"])


@unittest.skipUnless(HAS_FFMPEG and HAS_FONT, "needs ffmpeg + an Arabic font")
class RemakeTest(unittest.TestCase):
    def test_remake_pans_writes_words_and_copies_audio(self):
        from living_pen.song import remake
        with tempfile.TemporaryDirectory() as d:
            ref = os.path.join(d, "ref.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=gray:s=360x640:d=1:r=10", "-f", "lavfi",
                            "-i", "sine=f=440:d=1", "-c:v", "libx264", "-c:a", "aac", "-shortest", ref], check=True)
            bg = os.path.join(d, "bg.png")
            g = np.tile(np.linspace(0, 255, 1600), (1920, 1)).astype(np.uint8)
            Image.fromarray(g).convert("RGB").save(bg)
            rows = [dict(w="الدنيا", row=0, on=0.1, full=0.3, out=0.7, off=0.9)]
            out = os.path.join(d, "out.mp4")
            with self.assertRaises(PermissionError):
                remake.render(ref, bg, rows, out, pan=10.0)
            r = remake.render(ref, bg, rows, out, approved=True, pan=10.0, start_x=300)
            with self.assertRaises(FileExistsError):
                remake.render(ref, bg, rows, out, approved=True, pan=10.0)
            self.assertEqual(r["frames"], 30)
            self.assertAlmostEqual(r["pan_out_px_s"], 30.0)               # 640 -> 1920 is x3
            codecs = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name",
                                              "-of", "csv=p=0", out], text=True).split()
            self.assertEqual(codecs, ["h264", "aac"])
            bg_img = Image.open(bg).convert("RGB")
            f0 = remake.frame(bg_img, 0.5, rows, {"الدنيا": calligraphy.word_sprite("الدنيا", 84)}, 300, 30.0,
                              (900,))
            self.assertGreater(np.abs(np.array(f0, int) - np.array(bg_img.crop((285, 0, 1365, 1920)), int)).sum(), 0)


if __name__ == "__main__":
    unittest.main()
