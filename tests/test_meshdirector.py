import unittest
from white_rose import meshdirector
class MeshdirectorTests(unittest.TestCase):
    def test_demo_ok(self):
        self.assertTrue(meshdirector.HANDLERS['film.meshdirector']({})['ok'])
    def test_tamper_blocks(self):
        b=meshdirector.meshdirector_demo_bundle(); b['curve_lock']='0'*64
        self.assertFalse(meshdirector.HANDLERS['film.meshdirector']({'bundle':b})['ok'])
    def test_rain_lut(self):
        self.assertEqual(meshdirector.meshdirector_rain_field(2,8,7),meshdirector.meshdirector_rain_field(2,8,7))
        self.assertTrue(meshdirector.meshdirector_validate_cube(meshdirector.meshdirector_cube_text())['ok'])
if __name__=='__main__': unittest.main()
