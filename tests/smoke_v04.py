import base64
import json
import math
import unittest
from pathlib import Path

from white_rose.core import execute, HANDLERS

def run(name, payload):
    return execute(name,payload)["result"]

class DrawingSmoke(unittest.TestCase):
    def test_pressure_paint(self):
        d={"width":64,"height":64,"seed":17,"strokes":[
            {"brush":"ink","points":[[5,12,.2],[33,15,.5],[53,49,1]],"radius":5,"end":1},
            {"brush":"wash","color":"#7755a2","points":[[10,35,.8],[22,46,.9]],"radius":8,"start":.5},
            {"brush":"chalk","points":[[20,54,.7],[40,45,.65]],"radius":3,"start":.6}]}
        a=run("visual.pressure_png",d)
        b=run("visual.pressure_png",d|{"progress":.42})
        self.assertNotEqual(a["sha256"],b["sha256"])
        self.assertEqual(a,run("visual.pressure_png",d))
        self.assertEqual(run("render.png_integrity",a)["width"],64)
        self.assertEqual(base64.b64decode(a["png_base64"])[:8],b"\x89PNG\r\n\x1a\n")

    def test_ik(self):
        cfg={"root":[0,0],"target":[6,0],"length_a":5,"length_b":4}
        pose=run("rig.two_bone",cfg)
        self.assertAlmostEqual(math.dist(pose["joint"],cfg["root"]),5)
        self.assertAlmostEqual(math.dist(pose["tip"],pose["joint"]),4)
        self.assertEqual(pose["tip"],[6,0])
        short=run("rig.two_bone",cfg|{"target":[10,0]})
        self.assertFalse(short["reached"])
        self.assertEqual(short["tip"],[9,0])
        self.assertEqual(short["target_error"],1)

    def test_bezier(self):
        b=run("visual.bezier",{"points":[[0,0],[0,1],[2,1],[2,0]],"samples":3})
        self.assertEqual(b["points"],[[0,0],[1,.75],[2,0]])

    def test_rain(self):
        d={"seed":2,"count":3,"frames":4}
        rain=run("fx.rain_paths",d)
        self.assertEqual(rain,run("fx.rain_paths",d))
        self.assertEqual(len(rain["frames"]),4)
        self.assertNotEqual(rain["frames"][0],rain["frames"][3])

    def test_contract(self):
        m=json.loads(Path("docs/capabilities.v0.4.json").read_text())
        self.assertTrue({r["id"] for r in m} <= set(HANDLERS))
        latest=json.loads(Path("docs/capabilities.v0.6.10.json").read_text())
        self.assertEqual(set(HANDLERS),{r["id"] for r in latest})
        self.assertEqual(len(m),40)

if __name__=="__main__":
    unittest.main()
