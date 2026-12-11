import unittest, hashlib, json
from unittest.mock import patch
from living_pen.native_wave2 import *
class Wave2Tests(unittest.TestCase):
    def fixtures(self):
        rows={}
        for n,s in SPECS.items():
            v=[i/15 for i in range(16)]
            rows[n]={'lesson':n,'language':s[0],'channel':s[3],'frames':16,'values':v,'native_execution':True,'fallback':False,'curve_sha256':hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()}
        return rows
    def test_unique(self):
        self.assertEqual(len({s[0] for s in SPECS.values()}),7)
        self.assertEqual(len({s[3] for s in SPECS.values()}),7)
    def test_bounds(self):
        for n in (0,721,True):
            with self.assertRaises(ValueError):run('dust',n)
    def test_missing(self):
        with patch('living_pen.native_wave2.shutil.which',return_value=None):
            with self.assertRaises(RuntimeError):run('dust')
    def test_scene(self):
        r=self.fixtures()
        for i in range(16):self.assertGreater(len(compile_plan(**scene(r,i))['strokes']),10)
    def test_ablation(self):
        r=self.fixtures();a=compile_plan(**scene(r,9))
        for n in SPECS:self.assertNotEqual(a,compile_plan(**scene(r,9,n)))
    def test_corrupt(self):
        r=self.fixtures();r['dust']['values'][2]=.9
        with self.assertRaises(ValueError):scene(r,9)
