import unittest,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import duel
class Trials(unittest.TestCase):
 def test_schedule(self):
  self.assertEqual(duel.cuts[-1],288)
  for i,f in enumerate(duel.cuts[:-1]):
   self.assertEqual(duel.shot(f),(i,0))
   self.assertEqual(duel.shot(duel.cuts[i+1]-1),(i,1))
 def test_bounds(self):
  for n in (-1,288):
   with self.assertRaises(ValueError):duel.shot(n)
 def test_events(self):
  self.assertEqual([duel.EDL[duel.shot(n)[0]][0] for n in duel.hits],[0,1,2])
 def test_bad_plate(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'square.png'
   duel.cv.imwrite(str(p),duel.np.zeros((64,64,3),duel.np.uint8))
   with self.assertRaises(ValueError):duel.sheets([p])
