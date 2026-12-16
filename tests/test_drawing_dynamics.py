import base64
import hashlib
import io
import math
import unittest
import xml.etree.ElementTree as ET
from PIL import Image
from white_rose import core, agent_index

class DrawingDynamicsTests(unittest.TestCase):
    def execute(self,name,payload):
        return core.execute(name,payload)["result"]
    def test_curves(self):
        for kind,changes in [("C",0),("S",1)]:
            r=self.execute("visual.action_line",{"kind":kind})
            self.assertEqual(r["curvature_sign_changes"],changes)
            self.assertTrue(r["matches_requested_curve"])
            self.assertEqual(len(r["points"]),61)
            self.assertGreater(r["length"],400)
            ET.fromstring(r["svg"])
    def test_squash_area_and_features(self):
        for stretch in [0.5,2.0]:
            r=self.execute("motion.area_preserving_squash",{"peak_stretch":stretch})
            self.assertLess(r["max_area_relative_error"],1e-12)
            self.assertEqual(r["frames"][0]["radii"],[60,60])
            self.assertAlmostEqual(r["frames"][12]["radii"][1],60*stretch)
            for f in r["frames"]:
                x,y=f["features"]["left_eye"]
                self.assertAlmostEqual(x/f["radii"][0],-1/3)
                self.assertAlmostEqual(y/f["radii"][1],-1/6)
    def test_sphere_real_png(self):
        p={"size":128,"rgb":[100,150,200],"light":[-1,-1,1]}
        r=self.execute("visual.value_sphere",p)
        b=base64.b64decode(r["png_base64"])
        self.assertEqual(hashlib.sha256(b).hexdigest(),r["png_sha256"])
        self.assertEqual(Image.open(io.BytesIO(b)).size,(128,128))
        self.assertGreater(r["value_span"],0.8)
        self.assertEqual(r["png_sha256"],self.execute("visual.value_sphere",p)["png_sha256"])
        self.assertNotEqual(r["png_sha256"],self.execute("visual.value_sphere",{**p,"light":[1,1,1]})["png_sha256"])
    def test_invalid(self):
        for name,p in [("visual.action_line",{"samples":0}),("motion.area_preserving_squash",{"peak_stretch":0}),("visual.value_sphere",{"light":[0,0,0]}),("motion.area_preserving_squash",{"features":{"eye":[100,100]}})]:
            with self.assertRaises(ValueError):self.execute(name,p)
    def test_registry(self):
        for name in ("visual.action_line","motion.area_preserving_squash","visual.value_sphere"):
            self.assertEqual(agent_index.describe(name)["module"],"white_rose.drawing_dynamics")
        self.assertEqual(len(core.HANDLERS), 446)

if __name__=="__main__":
    unittest.main()
