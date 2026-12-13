"""Independent compatibility checks for the Living Pen Pro public API.

The native Inkscape check skips if absent; GIMP 3 also needs a display.
SVG fixtures other than the native export are minimal hand-written repros,
not claimed as Figma or Illustrator exports.
"""
import hashlib
import io
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
from PIL import Image

from living_pen.pro import brushes, layers, smart, vector

SVG_NS = 'xmlns="http://www.w3.org/2000/svg"'
ART = (f'<svg {SVG_NS} width="96" height="64" viewBox="0 0 96 64">'
       '<g transform="translate(16 6)"><path fill="#a03366" d="M4,4 h20 v15 h-20 z"/></g></svg>')


def seeded_pixels(seed):
    canvas = brushes.new_layer(96, 64)
    texture = brushes.tooth(96, 64, 7)
    brushes.stamp_stroke(canvas, [(7, 20), (21, 13), (44, 31), (86, 28)],
                         (70, 30, 20), "charcoal", pressure=[0.4, 0.9, 0.7, 0.3],
                         size=15, seed=seed, texture=texture)
    return layers.flatten([dict(name="charcoal", pixels=canvas)], (244, 235, 223))


def seeded_digest():
    return hashlib.sha256(seeded_pixels(41).tobytes()).hexdigest()


def multilayer():
    bottom, top, hidden = (brushes.new_layer(96, 64) for _ in range(3))
    bottom[8:48, 8:72] = (1, 0, 0, 1)
    top[16:40, 20:76] = (0, 0, 1, 1)
    hidden[:] = (0, 1, 0, 1)
    return [
        dict(name="ورق & أرضية", pixels=bottom),
        dict(name="blue", pixels=top),
        dict(name="hidden", pixels=hidden, visible=False),
    ]


class SvgInteroperability(unittest.TestCase):
    @unittest.skipUnless(shutil.which("inkscape"), "Inkscape is not installed")
    def test_native_inkscape_plain_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, plain = (Path(tmp) / name for name in ("source.svg", "plain.svg"))
            source.write_text(ART, encoding="utf-8")
            subprocess.run(["inkscape", "--export-plain-svg", f"--export-filename={plain}",
                            str(source)], check=True, capture_output=True, timeout=30)
            actual = vector.read_svg(plain.read_bytes())
        self.assertEqual((actual["width"], actual["height"]), (96, 64))
        self.assertEqual(len(actual["paths"]), 1)
        p = actual["paths"][0]
        self.assertEqual((p["closed"], p["fill"]), (True, (160, 51, 102)))
        self.assertEqual(p["points"], [[20, 10], [40, 10], [40, 25], [20, 25], [20, 10]])

    @unittest.expectedFailure
    def test_physical_svg_dimensions_convert_to_css_pixels(self):
        # 25.4 mm and 1 in both represent 96 CSS px.
        src = f'<svg {SVG_NS} width="25.4mm" height="1in" viewBox="0 0 96 96"><path d="M0 0L96 96"/></svg>'
        actual = vector.read_svg(src)
        self.assertEqual((actual["width"], actual["height"]), (96, 96))
        self.assertEqual(actual["paths"][0]["points"][-1], [96, 96])

    @unittest.expectedFailure
    def test_round_rect_does_not_restore_sharp_corners(self):
        actual = vector.read_svg(f'<svg {SVG_NS}><rect x="10" y="10" width="60" height="40" rx="8"/></svg>')
        self.assertEqual(len(actual["paths"]), 1)
        self.assertNotIn([10, 10], actual["paths"][0]["points"])


class OpenRasterInteroperability(unittest.TestCase):
    def test_openraster_container_contract(self):
        # https://www.openraster.org/baseline/file-layout-spec.html
        with zipfile.ZipFile(io.BytesIO(layers.ora_bytes(multilayer()))) as z:
            self.assertIsNone(z.testzip())
            first = z.infolist()[0]
            self.assertEqual((first.filename, first.compress_type, z.read(first)),
                             ("mimetype", zipfile.ZIP_STORED, b"image/openraster"))
            image = ET.fromstring(z.read("stack.xml"))
            self.assertEqual((image.tag, image.get("w"), image.get("h")), ("image", "96", "64"))
            stack = image.findall("./stack/layer")
            self.assertEqual([n.get("name") for n in stack],
                             ["hidden", "blue", "ورق & أرضية", "background"])
            self.assertEqual([n.get("visibility") for n in stack],
                             ["hidden", "visible", "visible", "visible"])
            for entry in stack:
                with Image.open(io.BytesIO(z.read(entry.attrib["src"]))) as png:
                    self.assertEqual((png.format, png.size), ("PNG", (96, 64)))
                    png.verify()
            with Image.open(io.BytesIO(z.read("mergedimage.png"))) as png:
                self.assertEqual(png.getpixel((22, 22)), (0, 0, 255))
                self.assertEqual(png.getpixel((10, 10)), (255, 0, 0))
                self.assertEqual(png.getpixel((0, 0)), (255, 255, 255))
            thumb = z.read("Thumbnails/thumbnail.png")
            self.assertEqual(thumb[24], 8)  # bit depth in IHDR
            self.assertEqual(thumb[28], 0)  # no interlace
            with Image.open(io.BytesIO(thumb)) as png:
                self.assertEqual(png.size, (96, 64))

    @unittest.skipUnless(shutil.which("gimp"), "GIMP is not installed")
    def test_gimp3_opens_editable_layers(self):
        import json
        if sys.platform.startswith("linux") and not (os.getenv("DISPLAY") or os.getenv("WAYLAND_DISPLAY")):
            self.skipTest("GIMP 3 needs a Linux display (for example xvfb-run)")
        version = subprocess.check_output(["gimp", "--version"], text=True, timeout=15)
        if "version 3." not in version:
            self.skipTest("The interoperability check needs GIMP 3 Python batch mode")
        with tempfile.TemporaryDirectory() as tmp:
            path, report = (Path(tmp) / name for name in ("proof.ora", "layers.json"))
            path.write_bytes(layers.ora_bytes(multilayer()))
            batch = ("import json; from gi.repository import Gimp, Gio; "
                     f"img=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, Gio.File.new_for_path({str(path)!r})); "
                     f"open({str(report)!r},'w',encoding='utf-8').write(json.dumps("
                     "[img.get_width(), img.get_height(), "
                     "[[l.get_name(),l.get_visible()] for l in img.get_layers()]]))")
            env = dict(os.environ, XDG_CONFIG_HOME=str(Path(tmp) / "config"),
                       XDG_CACHE_HOME=str(Path(tmp) / "cache"), GIMP3_DIRECTORY=str(Path(tmp) / "gimp"))
            proc = subprocess.run(["gimp", "--new-instance", "--no-interface", "--quit",
                            "--batch-interpreter=python-fu-eval", "--batch", batch],
                           capture_output=True, text=True, env=env, timeout=90)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(report.is_file(), proc.stderr or "GIMP did not write its layer inspection")
            data = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(data, [96, 64, [["hidden", False], ["blue", True],
                                         ["ورق & أرضية", True], ["background", True]]])


class InkInteroperability(unittest.TestCase):
    def test_seeded_brush_repeats_across_python_processes(self):
        env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parent))
        actual = subprocess.check_output(
            [sys.executable, "-c", "from test_living_pen_pro_compat import seeded_digest; print(seeded_digest())"],
            env=env, text=True, timeout=30).strip()
        self.assertEqual(actual, seeded_digest())
        self.assertFalse(np.array_equal(seeded_pixels(41), seeded_pixels(42)))

    def test_circles_with_fixed_synthetic_jitter(self):
        rng = np.random.default_rng(87)
        t = np.linspace(0, 2 * math.pi, 100)
        pts = np.c_[180 + 85*np.cos(t), 190 + 85*np.sin(t)]
        for trial in range(10):
            with self.subTest(trial=trial):
                jitter = rng.normal(0, 1.8, pts.shape)
                self.assertEqual(smart.recognize(pts + jitter)["kind"], "circle")

    @unittest.expectedFailure
    def test_line_survives_dense_sampling_and_small_jitter(self):
        rng = np.random.default_rng(87)
        pts = np.c_[np.linspace(30, 310, 100), np.linspace(40, 170, 100)]
        hits = sum(smart.recognize(pts + rng.normal(0, 1.8, pts.shape))["kind"] == "line"
                   for _ in range(10))
        self.assertGreaterEqual(hits, 9, f"Only {hits}/10 synthetic straight lines recognized")


if __name__ == "__main__":
    unittest.main()
