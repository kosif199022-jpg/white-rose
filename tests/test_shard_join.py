import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import shard_join


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class ShardJoinTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.out = self.root / "joined.mp4"
        self.manifest = self.root / "manifest.json"
        self.data = {"fps": 24, "shards": []}

    def add(self, name, color, start, count, dims="72x128"):
        clip = self.root / name
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi",
                        "-i", f"color={color}:s={dims}:r=24", "-frames:v", str(count),
                        "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-threads", "1",
                        str(clip)], check=True)
        self.data["shards"].append({"file": name, "start_frame": start,
                                    "end_frame_exclusive": start + count,
                                    "sha256": hashlib.sha256(clip.read_bytes()).hexdigest()})
        self.manifest.write_text(json.dumps(self.data), encoding="utf8")

    def test_join_preserves_every_decoded_frame_in_order(self):
        self.add("000.mp4", "red", 0, 11)
        self.add("001.mp4", "blue", 11, 13)
        receipt = shard_join.join(self.manifest, self.out)
        self.assertEqual(receipt["frames"], 24)
        self.assertTrue(receipt["decoded_frames_exact"])
        self.assertTrue(receipt["stream_copy"])
        self.assertEqual(json.loads(self.out.with_suffix(".receipt.json").read_text()), receipt)
        frames = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(self.out),
                                          "-vf", "scale=1:1", "-pix_fmt", "rgb24",
                                          "-f", "rawvideo", "-"])
        self.assertEqual(len(frames), 72)
        self.assertGreater(frames[30], frames[32])
        self.assertLess(frames[33], frames[35])

    def test_gap_or_overlap_is_rejected_before_publication(self):
        self.add("000.mp4", "red", 0, 5)
        self.add("001.mp4", "blue", 6, 5)
        with self.assertRaisesRegex(ValueError, "contiguous"):
            shard_join.join(self.manifest, self.out)
        self.assertFalse(self.out.exists())

    def test_incorrect_digest_is_rejected(self):
        self.add("000.mp4", "red", 0, 6)
        self.add("001.mp4", "blue", 6, 6)
        self.data["shards"][1]["sha256"] = "0" * 64
        self.manifest.write_text(json.dumps(self.data), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "checksum"):
            shard_join.join(self.manifest, self.out)
        self.assertFalse(self.out.exists())

    def test_different_dimensions_are_rejected(self):
        self.add("000.mp4", "red", 0, 6)
        self.add("001.mp4", "blue", 6, 6, dims="80x128")
        with self.assertRaisesRegex(ValueError, "same video format"):
            shard_join.join(self.manifest, self.out)
        self.assertFalse(self.out.exists())

    def test_longer_chunk_is_rejected_instead_of_truncated(self):
        self.add("000.mp4", "red", 0, 12)
        self.add("001.mp4", "blue", 11, 13)
        self.data["shards"][0]["end_frame_exclusive"] = 11
        self.manifest.write_text(json.dumps(self.data), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "frame count"):
            shard_join.join(self.manifest, self.out)
        self.assertFalse(self.out.exists())
