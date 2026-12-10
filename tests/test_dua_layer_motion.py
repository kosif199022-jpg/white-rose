import shutil
import unittest

from test_dua_background import ff
import test_dua_layers as fixtures
from white_rose.dua_layers import GateError, _motion, render


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class LayerMotionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures.OverlayTest.setUpClass.__func__(cls)

    def test_rendered_plate_follows_measured_positions_and_stops(self):
        path=self.root/"measured.mp4"
        keys=[{"frame":1,"x":0,"y":0},{"frame":5,"x":40,"y":20},
              {"frame":9,"x":80,"y":40}]
        proof=render(self.track,[{"path":self.red,"start_frame":1,"end_frame":11,"motion":keys}],path)
        self.assertEqual(proof["layers"][0]["motion"],keys)
        self.assertTrue(proof["audio_unchanged"])
        width,height=220,150
        a=ff("-i",path,"-vf",f"crop={width}:{height}:0:0",
             "-f","rawvideo","-pix_fmt","rgb24","-")
        size=width*height*3
        self.assertEqual(len(a),12*size)
        for i in range(12):
            frame=a[i*size:(i+1)*size]
            pts=[(p%width,p//width) for p in range(width*height)
                 if frame[3*p]>160 and frame[3*p+2]<70]
            if i in (0,11):
                self.assertFalse(pts)
            else:
                self.assertGreater(len(pts),9000)
                self.assertAlmostEqual(min(x for x,y in pts),min((i-1)*10,80),delta=1)
                self.assertAlmostEqual(min(y for x,y in pts),min((i-1)*5,40),delta=1)

    def test_rejects_implicit_or_ambiguous_keyframes(self):
        for bad in ([],[{"frame":1,"x":9999,"y":0}],
                    [{"frame":2,"x":0,"y":0}],
                    [{"frame":1,"x":0,"y":0},{"frame":1,"x":20,"y":4}],
                    [{"frame":1,"x":0,"y":0},{"frame":10,"x":20,"y":4}]):
            with self.subTest(bad=bad),self.assertRaises(GateError):
                _motion(bad,1,10,25)
