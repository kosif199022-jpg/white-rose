import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from white_rose.storycanvas_route import export_chapters, route_chapters


def scene():
    script = [("start", "start", 0, "بداية"),
              ("pick", "decision", 0, "اختيار"),
              ("sun", "shot", 0.75, "الشمس"),
              ("moon", "shot", 1, "القَمَر = ضوء \u061b #١"),
              ("street", "scene", 1, "لقطة؛ شارع"),
              ("end", "end", 0, "نهاية")]
    edges = [("start", "pick", "flow"), ("pick", "sun", "branch"),
             ("pick", "moon", "branch"), ("sun", "street", "merge"),
             ("moon", "street", "merge"), ("street", "end", "flow")]
    return {"title": "لوحة", "duration_s": 3,
            "nodes": [{"id": k, "kind": role, "duration_s": t, "label": title,
                       "x": (i%3)*230, "y": (i//3)*150}
                      for i, (k, role, t, title) in enumerate(script)],
            "edges": [{"from": a, "to": b, "kind": role} for a, b, role in edges]}


ROUTE = ["start", "pick", "moon", "street", "end"]


class StoryCanvasRouteTests(unittest.TestCase):
    def test_route_rebases_without_unselected_shot(self):
        rows = route_chapters(scene(), ROUTE)
        self.assertEqual([(r["node_id"], r["start_ms"], r["end_ms"]) for r in rows],
                         [("moon", 0, 1000), ("street", 1000, 2000)])
        other = route_chapters(scene(), ["start", "pick", "sun", "street", "end"])
        self.assertEqual((other[1]["start_ms"], other[1]["end_ms"]), (750, 1750))

    def test_non_edges_and_sub_millisecond_duration_refused(self):
        with self.assertRaisesRegex(ValueError, "declared flow"):
            route_chapters(scene(), ["start", "moon", "end"])
        invalid = scene()
        invalid["nodes"][3]["duration_s"] = 1.0001
        with self.assertRaisesRegex(ValueError, "whole-millisecond"):
            route_chapters(invalid, ROUTE)

    @unittest.skipUnless(shutil.which("ffprobe"), "ffprobe is unavailable")
    def test_ffmpeg_parses_exact_arabic_and_millisecond_boundaries(self):
        with TemporaryDirectory() as directory:
            target = Path(directory, "chapters.ffmetadata")
            expected = export_chapters(scene(), ROUTE, target)
            raw = subprocess.check_output([
                "ffprobe", "-v", "error", "-f", "ffmetadata", "-i", str(target),
                "-show_chapters", "-of", "json",
            ], timeout=20)
            rows = json.loads(raw)["chapters"]
            self.assertEqual([(r["start"], r["end"], r["tags"]["title"]) for r in rows],
                             [(r["start_ms"], r["end_ms"], r["title"]) for r in expected])
