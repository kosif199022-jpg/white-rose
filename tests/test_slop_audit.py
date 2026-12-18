import unittest
from white_rose import core, agent_index

SLOP = '''<div class="bg-gradient-to-r from-purple-500 to-blue-500 shadow-[0_0_20px_rgba(139,92,246,0.5)]">
<h1 class="font-black bg-clip-text text-transparent">Supercharge your workflow ✨</h1>
<span class="uppercase tracking-widest">NAVIGATION</span><p class="mt-[13px] animate-pulse transition-all">Welcome back, Damir! 👋</p>
<span>New ✨</span></div>'''
CLEAN = '<main class="p-6"><h1 class="text-2xl font-medium">Invoices</h1><p class="text-neutral-600">Paid this month</p></main>'
AR = '<div class="ml-4 tracking-wide"><h1>تجربة ثورية مع التطبيق, جربها?</h1><p>٣ طلبات و 3 مهام</p></div>'


def run(src, **kw):
    return core.execute("design.slop_audit", {"source": src, **kw})["result"]


class SlopAuditTests(unittest.TestCase):
    def test_heavy_slop(self):
        r = run(SLOP); ids = {s["sign"] for s in r["signs"]}
        for want in ("gradient_purple", "gradient_text", "glow_shadow", "heavy_heading", "uppercase_tracked",
                     "emoji_icon", "arbitrary_px", "hype_copy_en", "pulse_motion", "transition_all", "greeting_title", "new_badge"):
            self.assertIn(want, ids)
        self.assertEqual(r["slop_level"], "heavy"); self.assertIn("unslop", r["credit"])
        self.assertFalse(any(s["group"] == "rtl" for s in r["signs"]))

    def test_clean_screen(self):
        r = run(CLEAN)
        self.assertEqual(r["signs"], []); self.assertEqual(r["slop_level"], "none")

    def test_arabic_rules(self):
        ids = {s["sign"] for s in run(AR)["signs"]}
        for want in ("ar_hype", "ar_physical_props", "ar_latin_punct", "ar_missing_dir", "ar_mixed_digits", "ar_tracking"):
            self.assertIn(want, ids)
        ok = run('<html lang="ar" dir="rtl"><h1 class="ms-4">الفواتير</h1><p>٣ طلبات</p></html>')
        self.assertEqual(ok["signs"], [])

    def test_locations_and_bounds(self):
        r = run(SLOP, max_per_sign=1)
        self.assertTrue(all(len(s["where"]) <= 1 for s in r["signs"]))
        self.assertEqual([w["line"] for s in r["signs"] if s["sign"] == "arbitrary_px" for w in s["where"]], [3])
        for bad in ({"source": ""}, {"source": "x", "max_per_sign": 0}):
            with self.assertRaises(ValueError):
                core.execute("design.slop_audit", bad)

    def test_registration(self):
        self.assertEqual(agent_index.describe("design.slop_audit")["module"], "white_rose.slop_audit")


if __name__ == "__main__":
    unittest.main()
