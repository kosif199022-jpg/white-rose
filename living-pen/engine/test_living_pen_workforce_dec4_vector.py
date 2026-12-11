import os
from pathlib import Path
import re
import tempfile
import unittest

from living_pen import frame_exchange, unified_scene
from living_pen import workforce_dec4_vector as worker
from living_pen import workforce_proof as proof


class NativeVectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scene=unified_scene.LivingPenScene(proof.SPEC)

    def test_missing_profiles_no_fallback(self):
        packet=frame_exchange.make_packet(self.scene,7)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                worker.cfdg_plan("CFDG",d,d)
            with self.assertRaises(FileNotFoundError):
                worker.render_agg(packet,d,d)

    def test_wrong_native_outputs_rejected(self):
        with self.assertRaisesRegex(ValueError, "canvas"):
            worker.parse_cfdg(b'<svg xmlns="http://www.w3.org/2000/svg" width="127px" height="128px"/>')
        packet=frame_exchange.make_packet(self.scene,7)
        with self.assertRaisesRegex(ValueError, "missing native AGG marks"):
            worker._agg_validate(bytes(packet["background"])*(96*96),packet)
        packet["paths"][0]["points"][0]=[-1,40000]
        with self.assertRaisesRegex(ValueError, "exceeds the fixed canvas"):
            worker._agg_input(packet)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_VECTOR_PROFILE"),"optional signed Debian vector tools")
    def test_native_geometry_and_raster(self):
        profiles=Path(os.environ["LIVING_PEN_TEST_VECTOR_PROFILE"]).resolve()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            spec,meta=worker.cfdg_plan("CFDG",root,profiles)
            self.assertEqual(meta["petals"],8)
            self.assertFalse(meta["fallback"])
            receipt=proof.write_png(spec,root/"flower.png")
            self.assertEqual((receipt["width"],receipt["height"]),(256,256))
            svg=(root/"bloom.svg").read_bytes()
            # Corrupt one decimal center without changing its canvas or shape count.
            changed=re.sub(rb" 102\.15542\s+64\)", b" 101.15542 64)",svg,count=1)
            self.assertNotEqual(svg,changed)
            with self.assertRaisesRegex(ValueError,"affine oracle"):
                worker.parse_cfdg(changed)
            first=frame_exchange.make_packet(self.scene,1)
            last=frame_exchange.make_packet(self.scene,7)
            original,version=worker.render_agg(first,root,profiles)
            second=root/"second"
            second.mkdir()
            movement,_=worker.render_agg(last,second,profiles)
            self.assertEqual(version,"2.7.0")
            self.assertNotEqual(original,movement)
