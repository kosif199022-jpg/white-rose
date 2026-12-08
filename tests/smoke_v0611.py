import copy
import unittest
from white_rose import drawing
import importlib.util

class RepaintTests(unittest.TestCase):
    def fit(self, *a, **kw):
        self.assertIsNotNone(importlib.util.find_spec("white_rose.repaint"),"inverse drawing module missing")
        from white_rose.repaint import fit
        return fit(*a,**kw)

    @staticmethod
    def reference():
        return bytes(c for y in range(48) for x in range(48) for c in
                     ((165,48,60) if (x-23)**2+(y-24)**2<144 else (240,226,201)))

    def test_monotone_fitter_matches_exact_replay(self):
        ref=self.reference()
        scene,report=self.fit(ref,48,48,max_strokes=21)
        levels=[report["initial_sse"]]+[p["sse"] for p in report["passes"]]
        self.assertEqual(len(levels),4)
        self.assertGreaterEqual(sum(a>b for a,b in zip(levels,levels[1:])),2)
        self.assertLess(levels[-1],levels[0]*.5)
        render=drawing.paint(drawing.ink_schema(scene))
        self.assertEqual(sum((a-b)**2 for a,b in zip(ref,render)),levels[-1])
        self.assertEqual(len(scene["strokes"]),report["strokes"])
        self.assertEqual((scene,report),self.fit(ref,48,48,max_strokes=21))

    def test_scene_can_be_edited_and_has_no_reference_payload(self):
        scene,_=self.fit(self.reference(),48,48,max_strokes=12)
        new=copy.deepcopy(scene)
        new["strokes"][-1]["color"]="#0055ff"
        self.assertNotEqual(drawing.paint(drawing.ink_schema(scene)),drawing.paint(drawing.ink_schema(new)))
        self.assertEqual(set(scene),{"width","height","background","paper_grain","strokes","stroke_schedule"})

    def test_flat_reference_and_input_bounds(self):
        scene,res=self.fit(bytes([120]*32*32*3),32,32,max_strokes=12)
        self.assertEqual(res["final_sse"],0)
        self.assertEqual(res["strokes"],0)
        self.assertEqual(drawing.paint(drawing.ink_schema(scene)),bytes([120]*32*32*3))
        with self.assertRaises(ValueError): self.fit(b"",200,200,max_strokes=12)
        with self.assertRaises(ValueError): self.fit(self.reference(),48,48,max_strokes=101)
