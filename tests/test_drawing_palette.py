import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.drawing import paint_png
from white_rose.produce import produce


def badge(x):
    return {"width":96,"height":96,"paper_grain":0,"background":"#141c29",
            "drawing_palette":{"cloak":"#ff5570","ink":"#f7db9a"},
            "strokes":[{"points":[[x,32],[x,59]],"swatch":"cloak","radius":8},
                       {"points":[[14,77],[80,77]],"swatch":"ink","radius":3}]}


class DrawingPaletteTest(unittest.TestCase):
    def test_unknown_ambiguous_and_malformed_swatches_fail_closed(self):
        for edit in ({"swatch":"unknown"}, {"swatch":"cloak","color":"#999999"},
                     {"swatch":[]}, {"swatch":None}):
            with self.subTest(edit=edit):
                scene = badge(28)
                scene["strokes"][0].update(edit)
                with self.assertRaisesRegex(ValueError, "swatch"):
                    paint_png(scene)
        for colors in ([], {"cloak":"orange"}, {"A x":"#ffffff"}):
            with self.subTest(colors=colors), self.assertRaisesRegex(ValueError, "drawing_palette"):
                paint_png({**badge(28),"drawing_palette":colors})

    def test_png_link_resolves_to_identical_pixels_as_literal_color(self):
        scene = badge(28)
        literal = badge(28)
        literal.pop("drawing_palette")
        for stroke in literal["strokes"]:
            stroke["color"] = scene["drawing_palette"][stroke.pop("swatch")]
        self.assertEqual(paint_png(scene)["sha256"], paint_png(literal)["sha256"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_project_override_recolors_two_shots_but_not_gold_outline(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            sources = []
            for i,x in enumerate((29,65)):
                src = p/f"scene{i}.json"
                src.write_text(json.dumps(badge(x)))
                sources.append(src.read_bytes())
            project = {"width":96,"height":96,"fps":24,"mode":"pro","sound":None,
                       "drawing_palette":{"cloak":"#24dabc"},
                       "shots":[{"kind":"draw","source":f"scene{i}.json","frames":12} for i in range(2)]}
            spec = p/"project.json"
            spec.write_text(json.dumps(project))
            out = p/"show.mp4"
            result = produce(spec,out)
            self.assertTrue(result["decode_verified"])
            for i,row in enumerate(result["shots"]):
                self.assertEqual(row["drawing_palette"],{"cloak":"#24dabc","ink":"#f7db9a"})
                self.assertEqual((p/f"scene{i}.json").read_bytes(), sources[i])
            raw = subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-pix_fmt","rgb24",
                                           "-f","rawvideo","-threads","1","-"])
            self.assertEqual(len(raw), 24*96*96*3)
            def sample(i,x,y):
                k = (i*96*96+y*96+x)*3
                return tuple(raw[k:k+3])
            for i in range(24):
                r,g,b = sample(i,29 if i<12 else 65,43)
                self.assertGreater(g-r,90)
                self.assertGreater(b-r,75)
                r,g,b = sample(i,42,77)
                self.assertGreater(r-b,48)
            project["drawing_palette"]["misspelled"] = "#ffffff"
            spec.write_text(json.dumps(project))
            with self.assertRaisesRegex(ValueError, "unused drawing_palette"):
                produce(spec,p/"unused.mp4")
            self.assertFalse((p/"unused.mp4").exists())
