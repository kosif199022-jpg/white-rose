import unittest
from pathlib import Path
from white_rose.japan_pixel import compile_scene
from white_rose.produce import read_obj

class PixelRoute(unittest.TestCase):
    def fixture(self):
        return read_obj(Path(__file__).parents[1]/"examples/japan-night-train.json",200000)
    def test_layer_timing(self):
        w,h,n,fps,_,layers=compile_scene(self.fixture())
        self.assertEqual((w,h,n,fps),(72,128,60,20))
        self.assertEqual(len(layers),7)
        self.assertEqual(layers[1][1][-1][0],-8)
        self.assertEqual(layers[5][1][-1][0],92)
    def test_rejects_bad_shape_and_odd_size(self):
        x=self.fixture()
        x["layers"][0]["shapes"].append(["script",0])
        with self.assertRaises(ValueError):compile_scene(x)
        x=self.fixture()
        x["width"]=73
        with self.assertRaises(ValueError):compile_scene(x)

if __name__=="__main__": unittest.main()
