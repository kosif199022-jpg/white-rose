#!/usr/bin/env python3
"""Start the standalone stdlib runtime; no downloads or elevated permissions."""
import sys
if sys.version_info < (3,10):
    raise SystemExit("White Rose requires Python 3.10 or later")
from white_rose.core import HANDLERS
print(f"White Rose is ready to start locally: {len(HANDLERS)} capabilities registered (not production verified).")
print("python -m white_rose capabilities")
print('python -m white_rose plan "اعمل مشهد مطر بكلمات على الشاشة"')

print("First creative request: python start.py")
