import unittest
from white_rose import stylecard

CARD = {"name": "dawn-paint", "category": "painting",
        "palette": ["#102030", "#f2c14e", "#ffffff"],
        "motion": "slow drift", "camera": "push-in",
        "sound": "soft piano", "typography": "amiri bold",
        "do": ["warm light"], "dont": ["neon"]}

def bundle(**over):
    data = {"film": {"name": "dawn"}, "licence": "mixed: code MIT, docs CC BY-NC 4.0",
            "source": {"link_mode": "model-only"},
            "card": dict(CARD), "status": "completed",
            "accepted": []}
    data.update(over)
    return data

class StylecardTests(unittest.TestCase):
    def test_compile_measures_contrast(self):
        out = stylecard.stylecard_compile(CARD)
        self.assertGreater(out["max_contrast"], 3.0)
        self.assertEqual(len(out["brief"]), 6)
        self.assertTrue(out["sha256"])
    def test_deterministic(self):
        self.assertEqual(stylecard.stylecard_compile(CARD)["sha256"],
                         stylecard.stylecard_compile(CARD)["sha256"])
    def test_copied_prompt_refused(self):
        bad = dict(CARD, prompt="copied style prompt")
        with self.assertRaises(ValueError):
            stylecard.stylecard_compile(bad)
    def test_bad_palette_refused(self):
        with self.assertRaises(ValueError):
            stylecard.stylecard_compile(dict(CARD, palette=["red"]))
    def test_handler_measure_ships(self):
        report = stylecard.HANDLERS["film.stylecard"](bundle())
        self.assertTrue(report["ok"], report["text"])
        self.assertEqual(report["mode"], "measure")
    def test_link_mode_required(self):
        report = stylecard.HANDLERS["film.stylecard"](
            bundle(source={"link_mode": "embedded"}))
        self.assertFalse(report["ok"])
    def test_do_dont_overlap_blocks(self):
        card = dict(CARD, do=["warm"], dont=["Warm"])
        report = stylecard.HANDLERS["film.stylecard"](bundle(card=card))
        self.assertFalse(report["ok"])
    def test_coverage_six(self):
        self.assertEqual(stylecard.stylecard_coverage()["enforced"], 6)

if __name__ == "__main__":
    unittest.main()
