"""Living Pen Pro: brushes, layers/ORA, smart ink, fill, SVG, book tools, adviser, document, CLI, MCP."""
import io
import json
import math
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

from living_pen import inverse
from living_pen.pro import book_tools, brushes, document, fill, knowledge, layers, smart, vector
from living_pen.studio import StdioServer, TOOLS, pro_call

HERE = Path(__file__).resolve().parent
RNG = np.random.default_rng(5)


def noisy(points, sigma=2.0):
    p = np.asarray(points, float)
    return p + RNG.normal(0, sigma, p.shape)


class BrushTests(unittest.TestCase):
    def test_every_preset_paints_and_is_deterministic(self):
        tex = brushes.tooth(200, 80, 1)
        pts = [[10, 40], [70, 20], [130, 60], [190, 40]]
        for name in brushes.BRUSHES:
            a, b = brushes.new_layer(200, 80), brushes.new_layer(200, 80)
            if name in ("eraser", "smudge"):
                for layer in (a, b):
                    brushes.stamp_stroke(layer, [[10, 40], [190, 40]], (200, 30, 30), "marker", size=20)
            before = a.copy()
            ra = brushes.stamp_stroke(a, pts, (20, 20, 20), name, pressure=[.3, 1, 1, .3], seed=4, texture=tex)
            brushes.stamp_stroke(b, pts, (20, 20, 20), name, pressure=[.3, 1, 1, .3], seed=4, texture=tex)
            self.assertTrue(np.array_equal(a, b), name)
            self.assertFalse(np.array_equal(a, before), name)
            self.assertGreater(ra["dabs"], 0)
            self.assertTrue(0 <= a.min() and a.max() <= 1.0001, name)

    def test_pressure_changes_width_and_eraser_removes(self):
        thin, thick = brushes.new_layer(200, 60), brushes.new_layer(200, 60)
        brushes.stamp_stroke(thin, [[10, 30], [190, 30]], brush_spec="ink_pen", pressure=0.2)
        brushes.stamp_stroke(thick, [[10, 30], [190, 30]], brush_spec="ink_pen", pressure=1.0)
        self.assertGreater(thick[..., 3].sum(), 1.8 * thin[..., 3].sum())
        ink = thick[..., 3].sum()
        brushes.stamp_stroke(thick, [[10, 30], [190, 30]], brush_spec="eraser", size=12, pressure=1.0)
        self.assertLess(thick[..., 3].sum(), 0.05 * ink)

    def test_grain_and_dry_brush_leave_gaps(self):
        tex = brushes.tooth(300, 60, 2)
        smooth, rough = brushes.new_layer(300, 60), brushes.new_layer(300, 60)
        brushes.stamp_stroke(smooth, [[10, 30], [290, 30]], brush_spec="marker", size=8)
        brushes.stamp_stroke(rough, [[10, 30], [290, 30]], brush_spec="charcoal", size=8, texture=tex, pressure=0.7)
        band = lambda L: L[26:34, 40:260, 3]
        self.assertGreater(band(smooth).min(), 0.5)
        self.assertLess(band(rough).min(), 0.2)
        self.assertGreater(band(rough).std(), 3 * band(smooth).std())

    def test_bad_input_is_refused(self):
        L = brushes.new_layer(20, 20)
        for bad in (dict(brush_spec="nope"), dict(color=(300, 0, 0)), dict(pressure=[0.5]), dict(size=-1)):
            with self.assertRaises(ValueError):
                brushes.stamp_stroke(L, [[1, 1], [9, 9]], **bad)
        with self.assertRaises(ValueError):
            brushes.stamp_stroke(L, [[1, float("nan")], [2, 2]])


class LayerTests(unittest.TestCase):
    def two(self):
        a, b = brushes.new_layer(40, 30), brushes.new_layer(40, 30)
        a[5:25, 5:25] = (1, 0, 0, 1)
        b[10:30, 15:35] = (0, 0, 1, 0.5)
        return [dict(name="red", pixels=a), dict(name="blue", pixels=b, blend="multiply", opacity=0.8)]

    def test_blend_math(self):
        ls = self.two()
        out = layers.flatten(ls, (255, 255, 255))
        self.assertEqual(out[0, 0].tolist(), [255, 255, 255])
        self.assertEqual(out[7, 7].tolist(), [255, 0, 0])
        self.assertEqual(out[12, 20].tolist(), [153, 0, 0])          # red * (1-0.4) + red*blue*0.4
        ls[1]["visible"] = False
        self.assertEqual(layers.flatten(ls)[12, 20].tolist(), [255, 0, 0])
        for mode in layers.BLEND:
            ls[1].update(visible=True, blend=mode)
            self.assertEqual(layers.flatten(ls).shape, (30, 40, 3))

    def test_openraster_round_trip(self):
        ls = self.two()
        data = layers.ora_bytes(ls, (250, 240, 230))
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            self.assertEqual(z.namelist()[0], "mimetype")
            self.assertEqual(z.getinfo("mimetype").compress_type, zipfile.ZIP_STORED)
            self.assertEqual(z.read("mimetype"), b"image/openraster")
            self.assertIn("stack.xml", z.namelist())
            merged = np.asarray(Image.open(io.BytesIO(z.read("mergedimage.png"))))
        self.assertTrue(np.array_equal(merged, layers.flatten(ls, (250, 240, 230))))
        w, h, back = layers.ora_read(data)
        self.assertEqual((w, h, [l["name"] for l in back]), (40, 30, ["background", "red", "blue"]))
        self.assertEqual(back[2]["blend"], "multiply")
        self.assertAlmostEqual(back[2]["opacity"], 0.8)
        self.assertTrue(np.array_equal(layers.flatten(back[1:], (250, 240, 230)), merged))


class SmartTests(unittest.TestCase):
    def test_pentagons_and_hexagons_keep_their_corners(self):
        rng = np.random.default_rng(3)
        for k in (5, 6):
            v = [(200 + 100 * math.cos(2 * math.pi * i / k + 0.3), 200 + 100 * math.sin(2 * math.pi * i / k + 0.3)) for i in range(k)]
            pts = smart.resample(v + [v[0]], n=200)
            hits = sum(smart.recognize(pts + rng.normal(0, 2, pts.shape))["params"].get("corners") == k for _ in range(10))
            self.assertGreaterEqual(hits, 8, k)

    def test_shapes_are_recognised_from_shaky_input(self):
        t = np.linspace(0.1, 2 * math.pi + 0.05, 70)
        cases = {
            "circle": np.c_[200 + 80 * np.cos(t), 200 + 80 * np.sin(t)],
            "ellipse": np.c_[200 + 120 * np.cos(t), 200 + 50 * np.sin(t)],
            "rectangle": smart.resample([[50, 50], [250, 52], [252, 150], [48, 148], [52, 52]], n=60),
            "triangle": smart.resample([[100, 50], [220, 200], [20, 190], [98, 54]], n=60),
            "line": smart.resample([[10, 10], [300, 120]], n=40),
            "freehand": np.c_[np.linspace(0, 300, 60), 50 * np.sin(np.linspace(0, 6, 60))],
        }
        for kind, pts in cases.items():
            for _ in range(5):
                self.assertEqual(smart.recognize(noisy(pts))["kind"], kind)
        r = smart.recognize(noisy(cases["circle"]))
        self.assertLess(abs(r["params"]["radius"] - 80), 4)
        rect = smart.recognize(noisy(cases["rectangle"]))
        self.assertEqual(rect["params"]["rotation"], 0.0)
        self.assertLess(abs(rect["params"]["width"] - 200), 10)

    def test_stabilize_reduces_tremor_and_keeps_ends(self):
        raw = noisy(smart.resample([[0, 0], [300, 0], [300, 200]], n=150), 3)
        rough = np.abs(np.diff(raw, 2, axis=0)).mean()
        for mode in ("string", "average", "euro"):
            out = smart.stabilize(raw, 0.6, mode)
            self.assertLess(np.abs(np.diff(out, 2, axis=0)).mean(), 0.5 * rough, mode)
            self.assertTrue(np.allclose(out[-1], raw[-1]), mode)
        self.assertTrue(np.array_equal(smart.stabilize(raw, 0.0), raw))

    def test_simplify_symmetry_pressure_and_snap(self):
        line = smart.simplify([[0, 0], [25, 0.2], [50, -0.1], [100, 0], [100, 40], [100.3, 70], [100, 100]], 0.5)
        self.assertEqual(line.round().tolist(), [[0, 0], [100, 0], [100, 100]])
        copies = smart.symmetry([[10, 0], [20, 5]], "radial", (0, 0), 4)
        self.assertEqual(len(copies), 4)
        self.assertTrue(np.allclose(copies[2], [[-10, 0], [-20, -5]]))
        self.assertEqual(len(smart.symmetry([[1, 2], [3, 4]], "mandala", (0, 0), 6)), 12)
        self.assertTrue(np.allclose(smart.symmetry([[1, 2], [3, 4]], "mirror_x", (5, 0))[1], [[9, 2], [7, 4]]))
        pr = smart.simulate_pressure(smart.resample([[0, 0], [100, 0], [100, 100]], n=40))
        self.assertLess(pr[0], pr[20])
        self.assertTrue(0 <= pr.min() and pr.max() <= 1)
        snap = smart.perspective_snap([[100, 100], [200, 108]], [[1000, 150]])
        self.assertEqual(snap["snapped_to"], "vp0")
        (x0, y0), (x1, y1) = snap["points"]
        self.assertAlmostEqual((y1 - y0) / (x1 - x0), (150 - 104) / (1000 - 150), places=3)
        self.assertIsNone(smart.perspective_snap([[0, 0], [10, 10]], [[1000, 0]], horizon_vertical=False)["snapped_to"])


class FillTests(unittest.TestCase):
    def test_gap_closing_keeps_the_fill_inside(self):
        img = np.full((60, 60, 3), 255, np.uint8)
        img[10:50, [10, 49]] = 0
        img[[10, 49], 10:50] = 0
        img[28:31, 49] = 255                                           # a 3 px break in the outline
        self.assertGreater(fill.flood_mask(img, (30, 30), gap=0, grow=0).sum(), 3000)   # leaks
        closed = fill.flood_mask(img, (30, 30), gap=3, grow=0)
        self.assertEqual(int(closed.sum()), 38 * 38)
        self.assertFalse(closed[5, 5])
        with self.assertRaises(ValueError):
            fill.flood_mask(img, (99, 5))

    def test_gradient(self):
        g = fill.gradient(5, 2, (0, 0), (4, 0), [(0, 0, 0), (255, 255, 255)])
        self.assertTrue(np.allclose(g[0, :, 0], [0, .25, .5, .75, 1]))
        r = fill.gradient(9, 9, (4, 4), (8, 4), [(255, 0, 0), (0, 0, 255)], "radial")
        self.assertTrue(np.allclose(r[4, 4, :3], [1, 0, 0]) and np.allclose(r[4, 8, :3], [0, 0, 1]))


class VectorTests(unittest.TestCase):
    def test_path_commands(self):
        arc = np.array(vector.path_to_polylines("M0 0 A1 1 0 0 1 2 0", 0.01)[0])
        self.assertLess(np.abs(np.hypot(arc[:, 0] - 1, arc[:, 1]) - 1).max(), 1e-9)
        self.assertTrue(np.allclose(arc[len(arc) // 2], [1, -1]))
        sq = vector.path_to_polylines("m10 10 h80 v80 h-80 z")[0]
        self.assertEqual(sq, [[10, 10], [90, 10], [90, 90], [10, 90], [10, 10]])
        q = np.array(vector.path_to_polylines("M0 0 Q 50 100 100 0", 0.05)[0])
        self.assertAlmostEqual(float(q[:, 1].max()), 50.0, delta=0.5)
        two = vector.path_to_polylines("M0 0 L5 5 M10 10 L20 20 30 10")
        self.assertEqual([len(p) for p in two], [2, 3])
        s = np.array(vector.path_to_polylines("M0 0 C0 10 10 10 10 0 S20 -10 20 0", 0.05)[0])
        self.assertTrue(np.allclose(s[-1], [20, 0]) and s[:, 1].min() < -7)
        with self.assertRaises(ValueError):
            vector.path_to_polylines("L 1")

    def test_read_svg_transforms_styles_and_safety(self):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="200" height="200">'
               '<g transform="translate(10,10) scale(0.5)" stroke="#f00" fill="none"><path d="M10 10 h80"/>'
               '<circle cx="50" cy="50" r="10"/><rect x="1" y="2" width="3" height="4" style="stroke:blue;stroke-width:3"/>'
               '<defs><path d="M0 0 L9 9"/></defs></g><polygon points="0,0 10,0 10,10" fill="rgb(0,128,0)"/></svg>')
        art = vector.read_svg(svg)
        self.assertEqual((art["width"], len(art["paths"])), (200.0, 4))
        self.assertEqual(art["paths"][0]["points"], [[30.0, 30.0], [110.0, 30.0]])
        self.assertEqual(art["paths"][0]["stroke"], (255, 0, 0))
        self.assertTrue(art["paths"][1]["closed"])
        self.assertEqual((art["paths"][2]["stroke"], art["paths"][2]["width"]), ((0, 0, 255), 3.0))
        self.assertEqual(art["paths"][3]["fill"], (0, 128, 0))
        for bad in ('<!DOCTYPE svg [<!ENTITY a "b">]><svg/>', "<html/>", "<svg"):
            with self.assertRaises(ValueError):
                vector.read_svg(bad)

    def test_write_svg_round_trip(self):
        text = vector.write_svg([dict(points=[[0, 5], [10, 5], [20, 5]], widths=[2, 6, 2], color=(10, 20, 30)),
                                 dict(points=[[0, 0], [5, 5]], width=2)], 30, 10)
        art = vector.read_svg(text)
        self.assertEqual(len(art["paths"]), 2)
        ys = [p[1] for p in art["paths"][0]["points"]]
        self.assertAlmostEqual(max(ys) - min(ys), 6.0, places=1)       # widest point keeps its width
        self.assertEqual(art["paths"][0]["fill"], (10, 20, 30))


class BookToolTests(unittest.TestCase):
    def test_hatch_tone_follows_spacing(self):
        square = [[0, 0], [100, 0], [100, 100], [0, 100]]
        mid = book_tools.hatch(square, 0.5)
        self.assertAlmostEqual(mid["spacing"], 2 * mid["width"], places=2)   # lines as wide as the gaps
        self.assertGreater(len(book_tools.hatch(square, 0.75)["lines"]), len(book_tools.hatch(square, 0.25)["lines"]))
        self.assertEqual(book_tools.hatch(square, 0.0)["lines"], [])
        for line in mid["lines"]:
            for x, y in (line[0], line[-1]):
                self.assertTrue(-0.01 <= x <= 100.01 and -0.01 <= y <= 100.01)
        self.assertEqual(book_tools.value_scale(9)[4], 0.5)
        # rendered tone is close to the requested value
        doc = dict(width=120, height=120, layers=[dict(ops=[dict(op="hatch", polygon=[[10, 10], [110, 10], [110, 110], [10, 110]],
                                                             value=0.5, color=[0, 0, 0], wobble=0)])])
        img = document.render(doc)["image"][25:95, 25:95].astype(float).mean() / 255
        self.assertAlmostEqual(1 - img, 0.5, delta=0.12)

    def test_values_and_colour(self):
        ramp = np.tile(np.linspace(0, 255, 100).astype(np.uint8)[None, :, None], (10, 1, 3))
        vs = book_tools.value_study(ramp, 4)
        self.assertEqual(vs["levels"], [0, 85, 170, 255])
        self.assertTrue(all(abs(s - 0.25) < 0.02 for s in vs["share"]))
        img = np.zeros((10, 20, 3), np.uint8)
        img[:, :10], img[:, 10:] = 220, 60
        left = np.zeros((10, 20), bool)
        left[:, :10] = True
        gap = book_tools.light_shadow_gap(img, left, ~left)
        self.assertTrue(gap["ok"] and gap["gap_steps"] > 5)
        self.assertAlmostEqual(float(book_tools.light_falloff(2.0)), 0.25)
        g = book_tools.gamut_mask([(0, 255, 0), (200, 60, 40)], [(255, 0, 0), (255, 220, 0), (60, 60, 200)])
        self.assertEqual(g["inside"], [False, True])
        self.assertEqual(g["colors"][1], [200, 60, 40])
        self.assertEqual(book_tools.gamut_mask([g["colors"][0]], [(255, 0, 0), (255, 220, 0), (60, 60, 200)])["inside"], [True])

    def test_perspective_and_guides(self):
        self.assertEqual(book_tools.depth_spacing(0, 100, 400, 4), [0.0, 100.0, 160.0, 200.0])
        f = book_tools.figure_at(900, 500, 600, 700)
        self.assertAlmostEqual(f["height"], 400 / 3, places=2)
        self.assertAlmostEqual((700 - 600) / f["height"], (900 - 600) / 400, places=4)   # horizon cuts both alike
        grid = book_tools.perspective_grid(800, 600, 250, [100, 900])
        self.assertEqual(grid[0], [[0.0, 250.0], [800.0, 250.0]])
        self.assertGreater(len(grid), 20)
        self.assertEqual(len(book_tools.screen_divisions(900, 600, 3)["points"]), 4)
        cp = book_tools.copperplate_guides(800, 600)
        row = cp["rows"][0]
        self.assertAlmostEqual((row["waist"] - row["ascender"]) / (row["base"] - row["waist"]), 1.5)
        (x0, y0), (x1, y1) = cp["slant_lines"][0]
        self.assertAlmostEqual(abs(math.degrees(math.atan2(y1 - y0, x1 - x0))) % 180, 180 - 55, delta=0.2)
        self.assertEqual(set(book_tools.SOURCES), {n for n in book_tools.SOURCES if hasattr(book_tools, n)})

    def test_sources_exist_in_teach(self):
        teach = HERE.parent / "teach" / "drawing"
        if not teach.is_dir():
            self.skipTest("teach/ lessons are not in this checkout")
        for name, (lesson, rules) in book_tools.SOURCES.items():
            parsed = {r["number"] for r in knowledge.parse_lessons((teach / lesson).read_text(encoding="utf-8"))}
            self.assertTrue(set(rules) <= parsed, name)


class KnowledgeTests(unittest.TestCase):
    LESSON = ("# كتاب الحبر\n\n### القاعدة 1 — التهشير يصنع الدرجة\nقرّب الخطوط لتغمّق الدرجة.\n\n"
              "### القاعدة 2 — المنظور بنقطتين\nكل الخطوط تذهب إلى نقطتي التلاشي.\n\n### التمرين 1 — جرّب\nنص.\n")

    def test_parse_and_search(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "drawing").mkdir()
            (Path(d) / "drawing" / "ink.md").write_text(self.LESSON, encoding="utf-8")
            (Path(d) / "drawing" / "skip.BLOCKED.md").write_text(self.LESSON, encoding="utf-8")
            st = knowledge.status([d])
            self.assertEqual((st["rules"], st["books"], st["tracks"]), (2, 1, {"drawing": 2}))
            top = knowledge.advise("التَّهْشِير بالحبر", k=1, roots=[d])[0]      # diacritics are folded
            self.assertEqual((top["number"], top["file"], top["book"]), (1, "drawing/ink.md", "كتاب الحبر"))
            self.assertEqual(knowledge.advise("نقطتي التلاشي", roots=[d])[0]["number"], 2)
            self.assertEqual(knowledge.advise("zzz", roots=[d]), [])
            self.assertEqual(knowledge.advise("المنظور", roots=[d], track="montage"), [])
        with self.assertRaises(ValueError):
            knowledge.advise("")

    def test_repository_lessons_are_indexed(self):
        if not (HERE.parent / "teach").is_dir():
            self.skipTest("teach/ lessons are not in this checkout")
        st = knowledge.status()
        self.assertGreater(st["tracks"].get("drawing", 0), 3000)
        hits = knowledge.advise("ميل الحروف 55 درجة", k=5, track="drawing")
        self.assertIn("mastering-copperplate-calligraphy-winters.md", " ".join(h["file"] for h in hits))


class DocumentTests(unittest.TestCase):
    def test_sample_renders_and_exports(self):
        doc = document.sample()
        a, b = document.render(doc), document.render(doc)
        self.assertTrue(np.array_equal(a["image"], b["image"]))
        self.assertEqual(a["image"].shape, (640, 640, 3))
        self.assertEqual(len(a["layers"]), 4)
        self.assertGreater(a["stats"]["strokes"], 20)
        png = document.export(doc, "png")
        self.assertTrue(png.startswith(b"\x89PNG"))
        w, h, ls = layers.ora_read(document.export(doc, "ora"))
        self.assertEqual((w, h, len(ls)), (640, 640, 5))
        art = vector.read_svg(document.export(doc, "svg"))
        self.assertGreater(len(art["paths"]), 20)

    def test_operations(self):
        base = dict(width=160, height=120)
        ring = dict(op="shape", kind="circle", center=[80, 60], radius=40, brush="fineliner", color=[0, 0, 0], size=1.5)
        img = document.render(dict(base, layers=[dict(ops=[ring, dict(op="fill", at=[80, 60], color=[255, 0, 0], gap=1)])]))["image"]
        self.assertEqual(img[60, 80].tolist(), [255, 0, 0])
        self.assertEqual(img[5, 5].tolist(), [255, 255, 255])
        sym = document.render(dict(base, layers=[dict(ops=[dict(op="stroke", points=[[20, 20], [60, 50]], color=[0, 0, 0],
                                                                symmetry=dict(mode="mirror_x", center=[79.5, 60]))])]))["image"]
        self.assertTrue(np.abs(sym.astype(int) - sym[:, ::-1].astype(int)).mean() < 1.0)
        shaky = noisy(np.c_[80 + 40 * np.cos(np.linspace(0, 6.3, 50)), 60 + 40 * np.sin(np.linspace(0, 6.3, 50))], 1.5)
        snapped = document.render(dict(base, layers=[dict(ops=[dict(op="stroke", points=shaky.tolist(), snap_shape=True,
                                                                    brush="fineliner", color=[0, 0, 0])])]))["image"]
        yy, xx = np.nonzero(snapped.sum(-1) < 300)
        self.assertLess(np.abs(np.hypot(xx - 80, yy - 60) - 40).max(), 4.5)
        svg = '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"><path d="M1 1 L9 9" stroke="#00f"/></svg>'
        blue = document.render(dict(base, layers=[dict(ops=[dict(op="svg", data=svg)])]))["image"]
        self.assertGreater((blue[..., 2].astype(int) - blue[..., 0]).max(), 150)
        wash = document.render(dict(base, paper=dict(preset="cold_press"), layers=[dict(ops=[
            dict(op="wash", points=[[40, 60], [120, 60]], radius=14, pigment="french_ultramarine", steps=20)])]))["image"]
        self.assertGreater(int(wash[5, 5, 0]) - int(wash[60, 80, 0]), 40)
        for kind in ("halves", "thirds", "quarters", "perspective", "copperplate"):
            document.render(dict(base, layers=[dict(ops=[dict(op="guides", kind=kind)])]))
        mult = document.render(dict(base, background=[200, 200, 200], layers=[
            dict(blend="multiply", ops=[dict(op="gradient", start=[0, 0], end=[160, 0], colors=[[255, 255, 255], [0, 0, 0]])])]))["image"]
        self.assertGreater(int(mult[60, 5, 0]), int(mult[60, 150, 0]) + 150)

    def test_limits_and_errors(self):
        ok = dict(width=32, height=32, layers=[dict(ops=[])])
        document.render(ok)
        for bad in (dict(ok, width=5000), dict(ok, layers=[]), dict(ok, extra=1), dict(ok, layers=[dict(blend="x")]),
                    dict(ok, layers=[dict(ops=[dict(op="rm")])]), dict(ok, layers=[dict(ops=[dict(op="stroke", points="x")])]),
                    dict(ok, layers=[dict(ops=[dict(op="stroke", points=[[1, 1], [2, 2]], brush="nope")])]),
                    dict(ok, layers=[dict(ops=[dict(op="fill", at=[99, 99])])]), [], None):
            with self.assertRaises((ValueError, TypeError)):
                document.render(bad)
        with self.assertRaises(ValueError):
            document.export(ok, "pdf")


class InverseCurvedTests(unittest.TestCase):
    def test_curved_strokes_repaint_and_replay(self):
        target = Image.fromarray(document.render(document.sample())["image"]).resize((160, 160))
        res = inverse.paint_curved(target, radii=(8, 4, 2))
        self.assertLess(res["error_after"], 0.4 * res["error_before"])
        self.assertTrue(np.array_equal(np.asarray(inverse.replay(res["strokes"], target.size)), np.asarray(res["canvas"])))
        self.assertGreater(np.mean([len(s["points"]) for s in res["strokes"]]), 2.5)
        again = inverse.paint_curved(target, radii=(8, 4, 2))
        self.assertEqual(res["strokes"], again["strokes"])
        straight = inverse.paint(target, radii=(8, 4, 2))
        self.assertTrue(np.array_equal(np.asarray(inverse.replay(straight["strokes"], target.size)), np.asarray(straight["canvas"])))


class InterfaceTests(unittest.TestCase):
    def call(self, name, args):
        req = dict(jsonrpc="2.0", id=1, method="tools/call", params=dict(name=name, arguments=args))
        return StdioServer().dispatch(req)["result"]

    def test_mcp_tools(self):
        names = {t["name"] for t in TOOLS}
        self.assertTrue({"living_pen_pro_brushes", "living_pen_pro_sample", "living_pen_pro_draw",
                         "living_pen_pro_recognize", "living_pen_pro_advise"} <= names)
        info = json.loads(self.call("living_pen_pro_brushes", {})["content"][0]["text"])
        self.assertEqual(set(info["brushes"]), set(brushes.BRUSHES))
        doc = dict(width=64, height=64, layers=[dict(ops=[dict(op="stroke", points=[[5, 5], [60, 60]])])])
        img = self.call("living_pen_pro_draw", dict(document=doc))["content"][0]
        self.assertEqual(img["mimeType"], "image/png")
        import base64
        self.assertEqual(base64.b64decode(img["data"]), document.export(doc, "png"))
        self.assertIn("<svg", self.call("living_pen_pro_draw", dict(document=doc, format="svg"))["content"][0]["text"])
        line = json.loads(self.call("living_pen_pro_recognize", dict(points=[[0, 0], [50, 1], [100, 0]]))["content"][0]["text"])
        self.assertEqual(line["kind"], "line")
        self.assertTrue(self.call("living_pen_pro_draw", dict(document=dict(width=1)))["isError"])
        self.assertTrue(self.call("living_pen_pro_draw", dict(document=doc, format="ora"))["isError"])
        self.assertTrue(self.call("living_pen_pro_advise", dict(query=""))["isError"])
        self.assertIn("rules", pro_call("advise", dict(query="perspective")))

    def test_cli_contract(self):
        def run(*args):
            r = subprocess.run([sys.executable, str(HERE / "rose.py"), "pen", "pro", *args], capture_output=True, text=True,
                               encoding="utf-8", timeout=120)
            return r.returncode, json.loads(r.stdout.strip().splitlines()[-1])
        with tempfile.TemporaryDirectory() as d:
            doc, png, ora = Path(d) / "doc.json", Path(d) / "out.png", Path(d) / "out.ora"
            self.assertEqual(run("sample", "--out", str(doc))[0], 3)                      # no approval, no write
            self.assertFalse(doc.exists())
            self.assertEqual(run("sample", "--out", str(doc), "--approve-write")[0], 0)
            code, res = run("render", str(doc), "--out", str(png), "--approve-write")
            self.assertEqual(code, 0)
            self.assertEqual(png.read_bytes(), document.export(document.sample(), "png"))
            self.assertEqual(run("render", str(doc), "--out", str(png), "--approve-write")[0], 1)   # never overwrites
            self.assertEqual(run("render", str(doc), "--out", str(ora), "--approve-write")[0], 0)
            self.assertEqual(layers.ora_read(ora.read_bytes())[0], 640)
            code, res = run("paint", str(png), "--out", str(Path(d) / "painted.png"), "--max-side", "120", "--approve-write")
            self.assertEqual(code, 0)
            self.assertLess(res["error_after"], res["error_before"])
            pts = Path(d) / "pts.json"
            pts.write_text(json.dumps([[0, 0], [40, 1], [80, 0]]), encoding="utf-8")
            self.assertEqual(run("recognize", str(pts))[1]["kind"], "line")
            self.assertEqual(run("brushes")[0], 0)
            self.assertIn("tools", run("books")[1])


if __name__ == "__main__":
    unittest.main()
