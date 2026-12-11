import os
from pathlib import Path
import tempfile
import unittest

from living_pen import creative_pixelfx as fx
from living_pen.unified_scene import LivingPenScene


def scene():
    return LivingPenScene({
        "version":1,"width":240,"height":240,"fps":24,"frames":24,
        "background":[25,32,45],"layers":[{"id":"paper","strokes":[
            {"id":"left","points":[[20,35],[100,180]],"color":[255,238,213]},
            {"id":"right","points":[[125,75],[150,185]],"color":[252,233,222]},
        ]}]
    })


class PixelFXTest(unittest.TestCase):
    def test_invalid_effect_anchor_and_inputs_are_not_executed(self):
        s = scene()
        for kw in ({"effect":"../../payload"},{"stroke":"missing"},{"age":float("nan")},{"scale":5}):
            with self.assertRaises(ValueError):
                fx.render(s,0,"/unavailable",**kw)

    def test_profile_verifies_content(self):
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/"src"
            source.mkdir()
            for rel in fx._FILES:
                p=source/rel
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text("untrusted")
            with self.assertRaisesRegex(ValueError,"unrecognized"):
                fx.render(scene(),0,source)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_PIXELFX_PROFILE"),"pinned PixelFX profile unavailable")
    def test_native_three_effects_and_geometry_anchors(self):
        profile=os.environ["LIVING_PEN_PIXELFX_PROFILE"]
        s=scene()
        proof=set()
        for key in fx.EFFECTS:
            out,meta=fx.render(s,0,profile,effect=key,stroke="left")
            replay,_=fx.render(s,0,profile,effect=key,stroke="left")
            other,changed=fx.render(s,0,profile,effect=key,stroke="right")
            self.assertEqual(out.size,(240,240))
            self.assertEqual(out.tobytes(),replay.tobytes())
            self.assertNotEqual(out.tobytes(),other.tobytes())
            self.assertEqual(meta["anchor_xy"],[100,180])
            self.assertEqual(changed["anchor_xy"],[150,185])
            self.assertFalse(meta["fallback"])
            proof.add(out.tobytes())
        self.assertEqual(len(proof),3)
