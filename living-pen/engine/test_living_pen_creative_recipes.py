import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_pen import creative_recipes as c, unified_scene


def fixture():
    return {"version":1,"width":96,"height":96,"fps":12,"frames":24,"layers":[
        {"id":"study","strokes":[
            {"id":"red","points":[[24,55],[42,26],[61,49],[78,58]],"color":[132,40,45]},
            {"id":"branch","points":[[27,65],[44,50],[70,67]],"color":[45,86,58]},
        ]}
    ]}


class CreativeRecipes(unittest.TestCase):
    def test_timing_is_bounded_and_keeps_only_data(self):
        plan={"duration_s":4,"content":{"scenes":[
            {"start":0,"end":2,"beats":[1,2],"text":"ignored"},
            {"start":2,"end":4,"beats":[3],"script":"ignored"},
        ]}}
        self.assertEqual(c.shotcraft_cues(plan,24),[0,6,12,17])
        plan["content"]["scenes"][1]["start"]=1
        with self.assertRaises(ValueError): c.shotcraft_cues(plan,24)

    def test_preset_changes_frames_not_source_or_ids(self):
        original=fixture()
        spec,scene,cues=c.compose(original,"ink-wash","stroke-segment-build")
        self.assertEqual(cues,[])
        self.assertEqual(original,fixture())
        self.assertEqual(spec["paper"],"washi")
        self.assertEqual(set(scene.reveals),{"red","branch"})
        a,marks0=scene.render_frame(0)
        b,marks1=scene.render_frame(23)
        self.assertEqual(marks0,0)
        self.assertGreater(marks1,20)
        self.assertFalse((a==b).all())

    def test_untrusted_profile_rejected(self):
        with TemporaryDirectory() as d:
            Path(d,"lemo-ink.js").write_text("throw new Error('not a trusted profile')")
            with self.assertRaises(ValueError): c.load_pinned(d,"lemo-ink.js")

    @unittest.skipUnless(os.getenv("LIVING_PEN_CREATIVE_RECIPES_PROFILE"),"verified upstream profile optional")
    def test_native_brush_and_catalogues(self):
        profile=os.environ["LIVING_PEN_CREATIVE_RECIPES_PROFILE"]
        book=c.catalog(profile)
        self.assertEqual(len(book["lemo"]),99)
        self.assertEqual(len(book["shotcraft"]),124)
        self.assertEqual(sum(len(x["variants"]) for x in book["shotcraft"]),150)
        scene=unified_scene.LivingPenScene(fixture())
        a,p=c.lemo_brush(scene,12,profile)
        b,q=c.lemo_brush(scene,12,profile)
        self.assertEqual(a.tobytes(),b.tobytes())
        self.assertEqual(p["geometry_sha256"],q["geometry_sha256"])
        self.assertEqual(p["paths"],2)
        self.assertGreater(p["samples"],40)
        self.assertFalse(p["upstream_demo_compositor"])
        f=io.BytesIO(); a.save(f,format="PNG")
        self.assertTrue(f.getvalue().startswith(b"\x89PNG\r\n\x1a\n"))
