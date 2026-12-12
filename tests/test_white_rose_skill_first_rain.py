from pathlib import Path
import re
import unittest


class WhiteRoseSkillTests(unittest.TestCase):
    def test_native_entry_points_exist_and_external_bridge_is_not_shipped(self):
        root = Path(__file__).resolve().parents[1]
        skill = root / "skills" / "white-rose" / "SKILL.md"
        body = skill.read_text(encoding="utf-8")
        self.assertTrue(body.startswith("---\nname: white-rose\n"))
        links = re.findall(r"\]\(\.\./\.\./docs/([A-Z-]+[.]md)\)", body)
        self.assertEqual(len(links), 8)
        for name in links:
            self.assertTrue((root / "docs" / name).is_file(), name)
        vendor = root / "vendor" / "code-animation-film"
        self.assertTrue((vendor / "LICENSE").is_file())
        self.assertFalse((vendor / "scripts" / "bridge.py").exists())
        self.assertFalse((vendor / "scripts" / "setup_blender_connection.ps1").exists())
