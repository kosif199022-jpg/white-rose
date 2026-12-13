"""نسخة القلم الحي الكاملة في living-pen/ تبقى مرجعًا خارج النواة.

يتحقق أن ملف التثبيت موجود، وأن وحدات white_rose لا تستورد من
المجلد ولا تضيفه لمسار البحث، وأن أرشيف الإصدار لا يضمّه.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class LivingPenCopyTests(unittest.TestCase):
    def test_pin_file_names_commit(self):
        text = (ROOT / "living-pen" / "IMPORT.md").read_text(
            encoding="utf-8")
        self.assertRegex(text, r"`[0-9a-f]{40}`")

    def test_core_never_imports_copy(self):
        bad = re.compile(
            r"^\s*(from|import)\s+(living_pen|magic_pen|film_check)\b"
            r"|living-pen[/\\]engine", re.M)
        for path in sorted((ROOT / "white_rose").rglob("*.py")):
            src = path.read_text(encoding="utf-8")
            self.assertIsNone(bad.search(src), path.name)

    def test_release_archive_excludes_copy(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "build_release", ROOT / "tools" / "build_release.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertFalse(mod._included("living-pen/README.md"))
        self.assertFalse(
            mod._included("living-pen/engine/film_check.py"))


if __name__ == "__main__":
    unittest.main()
