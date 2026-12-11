import tempfile
import unittest
from pathlib import Path
from living_pen import workforce_visual_web as web

class VisualWeb(unittest.TestCase):
    def test_missing_pin_cannot_qualify(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                web.render_p5({}, Path(d), Path(d))

    def test_rejects_empty_canvas(self):
        from io import BytesIO
        from PIL import Image

        image=BytesIO()
        Image.new("RGB",(96,96),(255,255,255)).save(image,"PNG")
        packet=dict(width=96,height=96,background=[255,255,255],paths=[
            dict(points=[[12000,12000],[33000,42000]])])
        with self.assertRaisesRegex(ValueError,"missing rendered marks"):
            web.validate_raster(image.getvalue(),packet)
