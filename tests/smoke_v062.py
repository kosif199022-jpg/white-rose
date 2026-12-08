import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from white_rose.first_run import setup_report, LOCK
from white_rose import studio_ready

with patch.object(studio_ready.shutil,"which",return_value=None):
 r=setup_report("اعمل أنيمي ياباني", "pro","japanese-art")
 assert [x["id"] for x in r["pack_tools"]]==["pyxel","siv3d","nadesiko","tonyu","animeeffects","opentoonz","krita"]
 assert r["automated_install_supported"]==["pyxel"]
 assert r["install_requires_explicit_approval"]
 r=setup_report("اعمل معاينة", "mobile","japanese-art")
 assert r["pack_tools"]==[] and not r["automated_install_supported"]
lock=LOCK.read_text(encoding="utf-8")
assert lock.startswith("pyxel==3.0.6") and lock.count("--hash=sha256:")==7
for args in [[],["صورة","--mode","pro","--install-pyxel"]]:
 r=subprocess.run([sys.executable,"start.py",*args],input="",text=True,capture_output=True,check=False)
 assert r.returncode==3 and json.loads(r.stdout)["status"]=="approval_or_input_needed"
print("startup, explicit approval and Japanese art profile checks passed")
