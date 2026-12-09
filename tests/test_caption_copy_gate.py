import unittest
from white_rose.burn_captions import compile_ass

class CopyGate(unittest.TestCase):
    def test_production_reuses_arabic_copy_hints_but_does_not_rewrite(self):
        text="سلاـم عليكم"
        cue=[{"start_ms":400,"end_ms":1800,"text":text}]
        ass,report=compile_ass({"copy_check":"report"},cue,288,512,16,32)
        self.assertIn(text,ass)
        self.assertFalse(report["copy_check"]["ok"])
        self.assertTrue(any(f["code"]=="tatweel-in-source" for f in report["copy_check"]["findings"]))
        with self.assertRaisesRegex(ValueError,"Arabic copy check"):
            compile_ass({"copy_check":"strict"},cue,288,512,16,32)
