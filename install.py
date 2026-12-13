#!/usr/bin/env python3
"""Check the local runtime; never download or install dependencies."""
import sys
# The installer prints Arabic examples even when Windows redirects stdout.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if sys.version_info < (3,10):
    raise SystemExit("White Rose requires Python 3.10 or later")
try:
    from PIL import Image, ImageDraw, ImageFont, features  # noqa: F401
except (ImportError, OSError):
    raise SystemExit(
        "White Rose requires a working Pillow installation for this Python.\n"
        "Install Pillow in this environment, then rerun install.py:\n"
        f'  "{sys.executable}" -m pip install Pillow\n'
        "No packages were downloaded or installed by this check."
    ) from None
from white_rose.core import HANDLERS
print(f"White Rose is ready to start locally: {len(HANDLERS)} capabilities registered (not production verified).")
print("python -m white_rose capabilities")
print('python -m white_rose plan "اعمل مشهد مطر بكلمات على الشاشة"')

print("First creative request: python start.py")
