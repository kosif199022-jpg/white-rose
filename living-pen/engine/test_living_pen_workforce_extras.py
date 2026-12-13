from pathlib import Path
import shutil
import csv
import tempfile
import unittest

from living_pen import workforce_proof as proof, workforce_extras as extra

class Extensions(unittest.TestCase):
    def test_coverage_matrix_has_no_fake_executables(self):
        rows={r["name"]:r for r in proof.inventory()["entries"]}
        for name in ("TypeScript","METAFONT","MetaPost","Rough.js","Perfect Freehand","resvg"):
            self.assertTrue(rows[name]["registered_probe"])
        for name in ("JoSTC","LayerInbetween","SketchiMo","Meander"):
            self.assertEqual(rows[name]["execution_route"],"research-reference")
            self.assertFalse(rows[name]["registered_probe"])

    def test_missing_optional_profile_is_not_a_pass(self):
        with tempfile.TemporaryDirectory() as d:
            p=proof.qualify(["resvg","TypeScript"],out=Path(d)/"r",approved=True)
            self.assertEqual(p["summary"]["unavailable"],2)
            self.assertNotIn("verified_png",p["summary"])
            with (Path(d)/"r"/"verification.csv").open(encoding="utf-8-sig") as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),p["candidate_count"])
            self.assertTrue(any(r["name"]=="Meander" and r["verification"]=="reference_only" for r in rows))

    @unittest.skipUnless(shutil.which("mpost") and shutil.which("mf"),"TeX drawing tools unavailable")
    def test_native_siblings_render_through_living_pen(self):
        with tempfile.TemporaryDirectory() as d:
            p=proof.qualify(["MetaPost","METAFONT"],out=Path(d)/"r",approved=True)
            self.assertEqual(p["summary"]["verified_png"],2)

    def test_wrong_shape_cannot_become_verified(self):
        with self.assertRaises(ValueError):
            extra.verify_curve([[0,0] for _ in range(17)])

    def test_next_native_workers_are_qualified_only_with_runtimes(self):
        names=("CoffeeScript","LiveScript","Zig","Taichi","Bullet","Skia","GLSL")
        rows={r["name"]:r for r in proof.inventory()["entries"]}
        for name in names:
            self.assertTrue(rows[name]["registered_probe"], name)
        with tempfile.TemporaryDirectory() as d:
            p=proof.qualify(names,out=Path(d)/"r",extension_profiles=Path(d)/"absent",approved=True)
            report={r["name"]:r for r in p["entries"]}
            for name in ("CoffeeScript","LiveScript","Taichi","Bullet","Skia","GLSL"):
                self.assertEqual(report[name]["verification"],"unavailable",name)

    def test_native_glsl_checks_pixels_and_swatch(self):
        from io import BytesIO
        from PIL import Image
        png=BytesIO()
        Image.new("RGB",(96,96),"white").save(png,"PNG")
        with self.assertRaises(ValueError):
            extra.validate_raster(png.getvalue(),96,96)

    def test_parallel_probes_have_unique_catalogue_entries(self):
        rows=proof.inventory()["entries"]
        names=[r["name"] for r in rows if r["registered_probe"]]
        self.assertEqual(sorted(names), sorted(set(proof.PROBES)))
        self.assertEqual(len(proof.PROBES),len(set(proof.PROBES)))
        self.assertEqual(len(rows),173)
        for name in ("Futhark","Julia","Dr.Jit","NVIDIA Warp","Grease Pencil","Godot",
                     "GDScript","OCaml","Nim","D","HLSL","WGSL","Typst","CeTZ",
                     "Asymptote","p5.js","Atrament"):
            self.assertIn(name,names)
