import contextlib
import io
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "install.py"


class PillowPreflightTest(unittest.TestCase):
    def _run(self, pillow_issue=None, core_issue=None):
        orig = __import__
        seen = []

        def hooked(name, *args, **kwargs):
            seen.append(name)
            if name == "PIL":
                if pillow_issue:
                    raise pillow_issue
                return type("Pillow", (), dict.fromkeys(("Image", "ImageDraw", "ImageFont", "features"), object()))
            if name == "white_rose.core":
                if core_issue:
                    raise core_issue
                return type("Core", (), {"HANDLERS": {"demo": object()}})
            return orig(name, *args, **kwargs)

        stream = io.StringIO()
        with patch("builtins.__import__", side_effect=hooked), contextlib.redirect_stdout(stream):
            try:
                runpy.run_path(str(SCRIPT))
            except Exception as exc:
                return seen, stream.getvalue(), exc
            except SystemExit as exc:
                return seen, stream.getvalue(), exc
        return seen, stream.getvalue(), None

    def test_pillow_missing_or_broken_keeps_install_read_only(self):
        for err in (ModuleNotFoundError("PIL"), ImportError("binary load"), OSError("DLL")):
            with self.subTest(err=err):
                seen, std, err = self._run(err)
                self.assertIsInstance(err, SystemExit)
                self.assertIn("-m pip install Pillow", str(err))
                self.assertIn("No packages were downloaded", str(err))
                self.assertNotIn("white_rose.core", seen)
                self.assertNotIn("ready", std)

    def test_ready_only_after_core_import(self):
        seen, std, err = self._run()
        self.assertIsNone(err)
        self.assertLess(seen.index("PIL"),seen.index("white_rose.core"))
        self.assertIn("1 capabilities registered (not production verified)",std)

    def test_core_failure_is_not_relabelled_as_pillow(self):
        wanted=ValueError("bad registry")
        _, std, err = self._run(core_issue=wanted)
        self.assertIs(err,wanted)
        self.assertNotIn("ready",std)
