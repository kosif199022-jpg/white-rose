import os
import tempfile
import unittest
from pathlib import Path
from living_pen import frame_exchange, unified_scene, workforce_typeset as typeset

SPEC=dict(version=1,width=96,height=96,fps=12,frames=12,background=[245,238,221],layers=[
    dict(id="ink",strokes=[dict(id="probe",points=[[9,55],[43,28],[83,59]],color=[130,27,55],radius=2.5,travel=[9,0])])])

class TypesetTests(unittest.TestCase):
    def test_missing_profiles(self):
        with tempfile.TemporaryDirectory() as d:
            packet=frame_exchange.make_packet(unified_scene.LivingPenScene(SPEC),7)
            with self.assertRaises(FileNotFoundError):
                typeset.render("Typst",packet,Path(d),None)

    def test_blank_image_cannot_verify(self):
        from PIL import Image
        from io import BytesIO
        packet=frame_exchange.make_packet(unified_scene.LivingPenScene(SPEC),7)
        image=BytesIO()
        Image.new("RGB",(96,96),(245,238,221)).save(image,format="PNG")
        with self.assertRaises(ValueError):
            typeset.validate_image(image.getvalue(),packet)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TYPESET_PROFILE"), "optional isolated typesetting profile")
    def test_native_tools_render_actual_living_pen_geometry(self):
        import hashlib
        profile=Path(os.environ["LIVING_PEN_TYPESET_PROFILE"])
        scene=unified_scene.LivingPenScene(SPEC)
        before=frame_exchange.make_packet(scene,0)
        after=frame_exchange.make_packet(scene,7)
        for name in typeset.NAMES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                earlier,later=(Path(d)/stem for stem in ("earlier","later"))
                earlier.mkdir()
                later.mkdir()
                one,_=typeset.render(name,before,earlier,profile)
                two,_=typeset.render(name,after,later,profile)
                self.assertNotEqual(hashlib.sha256(one).digest(),hashlib.sha256(two).digest())
