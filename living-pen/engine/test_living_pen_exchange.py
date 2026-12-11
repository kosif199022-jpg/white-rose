import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree
from living_pen.unified_scene import LivingPenScene
from living_pen import frame_exchange as ex

SCENE = dict(version=1, width=160, height=120, fps=12, frames=12, rain=1,
             layers=[dict(id="ink", strokes=[
                 dict(id="قلم", points=[[10, 50], [40, 30], [70, 60]], color=[200, 0, 0], travel=[30, 0])])])

class ExchangeTest(unittest.TestCase):
    def test_persistent_ids_movement_and_effect_disclosure(self):
        s = LivingPenScene(SCENE)
        a, b = ex.make_packet(s, 0), ex.make_packet(s, 11)
        self.assertEqual(a["schema"], "living-pen.stroke-frame.v1")
        self.assertEqual(a["paths"][0]["id"], "قلم")
        self.assertEqual(a["paths"][0]["layer"], "ink")
        self.assertEqual(b["paths"][0]["points"][0][0] - a["paths"][0]["points"][0][0], 30000)
        self.assertIn("rain", a["approximations"])
        self.assertNotIn("toon_finish", a["approximations"])
        with self.assertRaises(ValueError):
            ex.make_packet(s, 12)

    def test_svg_is_static_and_preserves_appearance_metadata(self):
        p = ex.make_packet(LivingPenScene(SCENE), 0)
        svg = ElementTree.fromstring(ex.svg_bytes(p))
        ns = "{http://www.w3.org/2000/svg}"
        self.assertEqual(svg.attrib["viewBox"], "0 0 160 120")
        line = svg.find(f"{ns}g/{ns}polyline")
        self.assertEqual(line.attrib["stroke"], "#c80000")
        self.assertEqual(line.attrib["data-stroke"], "قلم")
        self.assertNotIn("href", ex.svg_bytes(p).decode())

    def test_explicit_output_approval_no_overwrite_and_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            o=Path(d)/"frame.json"
            with self.assertRaises(PermissionError):
                ex.export(LivingPenScene(SCENE), 0, o)
            self.assertFalse(o.exists())
            a=ex.export(LivingPenScene(SCENE), 0, o, approved=True)
            self.assertEqual(a["paths"], 1)
            self.assertEqual(len(a["sha256"]), 64)
            self.assertEqual(json.loads(o.read_bytes())["schema"], "living-pen.stroke-frame.v1")
            with self.assertRaises(FileExistsError):
                ex.export(LivingPenScene(SCENE), 0, o, approved=True)

    @unittest.skipUnless(shutil.which("node"), "native Node not installed")
    def test_native_node_echoes_browser_canvas_geometry(self):
        p=ex.make_packet(LivingPenScene(SCENE), 0)
        script=Path(__file__).parent/"living_pen"/"workers"/"stroke-frame.cjs"
        pr=subprocess.run(["node",str(script)], input=ex.json_bytes(p), capture_output=True, check=True, timeout=10)
        self.assertEqual(json.loads(pr.stdout),{"width":160,"height":120,"strokes":1,"firstPoint":[10,50]})
        p["paths"][0]["points"][0][0]="<script>"
        pr=subprocess.run(["node",str(script)],input=ex.json_bytes(p),capture_output=True,timeout=10)
        self.assertNotEqual(pr.returncode,0)

    @unittest.skipUnless(shutil.which("blender"), "native Blender not installed")
    def test_blender_creates_and_reopens_editable_curve(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            spec=d/"frame.json"
            out=d/"frame.blend"
            ex.export(LivingPenScene(SCENE), 0, spec, approved=True)
            tool=Path(__file__).parent/"living_pen"/"workers"/"stroke-frame-blender.py"
            command=["blender","-b","--factory-startup","--disable-autoexec","--python-exit-code",
                     "1","--python",str(tool),"--",str(spec),str(out),"--approve-write"]
            subprocess.run(command,capture_output=True,check=True,timeout=45)
            probe=("import bpy; o=list(bpy.context.scene.objects); "
                   "assert len(o)==1 and o[0].type=='CURVE' and "
                   "len(o[0].data.splines[0].points)>2 and "
                   "o[0]['living_pen_stroke_id']=='قلم'")
            subprocess.run(["blender","-b","--disable-autoexec",str(out),"--python-exit-code",
                            "1","--python-expr",probe],capture_output=True,check=True,timeout=45)
            before=out.read_bytes()
            refused=subprocess.run(command,capture_output=True,timeout=45)
            self.assertNotEqual(refused.returncode,0)
            self.assertEqual(out.read_bytes(),before)
