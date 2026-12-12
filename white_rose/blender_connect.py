"""خطوة صفر لربط وكيل الذكاء بـ Blender مع اختبار اتصال (film.blender_connect).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
drkhaledalrefay-coder/code-animation-film-skill (MIT، متحقق 2026-12-12 عند
الالتزام 7400701): الخطوة صفر قبل أي فيلم ثلاثي الأبعاد بالكود هي ربط
Blender واختبار الاتصال، عبر Blender MCP أولًا أو تشغيل Blender بلا واجهة
بديلًا. لم يُنسخ كود؛ سكربت الفحص ``_blender_connect_check.py`` مكتوب من
الصفر.

ما يفعله:
- يحدد ملف Blender: مسار مطلق في الطلب، ثم ``BLENDER``، ثم PATH، ثم
  مسارات التثبيت المعروفة على ويندوز وماك ولينكس.
- ``run_test: true`` يشغّل ``blender -b --factory-startup`` مع سكربت الفحص
  (إصدار، محركات، إنشاء مجسم وحذفه، ورندر 32×32 اختياري) بمهلة محددة.
- ``mcp`` يفحص منفذ Blender MCP على الجهاز المحلي فقط (عبر
  ``film.blendermcp``)، ويعيد أوامر التسجيل للأداة التي يستعملها الوكيل.
- جسر الملفات (صندوق وارد يشغّل بايثون) مذكور كبديل معلن فقط ولا يُشغَّل
  هنا أبدًا، حسب مهارة الوردة: تنفيذ ملفات من مجلد وارد خطر بلا مراجعة.

حد صريح: لا يثبّت Blender ولا الإضافة ولا خادم MCP، ولا يفتح اتصالًا خارج
الجهاز. غياب Blender يُبلَّغ كما هو، ولا يُدّعى أن مشهدًا بُني.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .blendermcp import blendermcp_probe

CAPABILITY = "film.blender_connect"
CHECK_SCRIPT = Path(__file__).resolve().parent / "_blender_connect_check.py"
SOURCE_NOTE = {
    "studied": "https://github.com/drkhaledalrefay-coder/code-animation-film-skill/tree/74007016051542dd0c6ce48a13b9ca82af51bf41",
    "licence_checked": "2026-12-12: MIT",
    "copied": "nothing; the check script and this contract are White Rose's own",
}
KNOWN_PATHS = {
    "win32": [r"C:\Program Files\Blender Foundation\Blender {v}\blender.exe"],
    "darwin": ["/Applications/Blender.app/Contents/MacOS/Blender"],
    "linux": ["/usr/bin/blender", "/usr/local/bin/blender", "/snap/bin/blender",
              "/opt/blender/blender"],
}
_VERSIONS = ("5.2", "5.1", "5.0", "4.5", "4.4", "4.3", "4.2")
MCP_REGISTER = {
    "claude_code": "claude mcp add blender -s user -- uvx mcp-for-blender",
    "gemini_cli": "gemini mcp add blender uvx mcp-for-blender",
    "vscode_copilot": "add a server named blender to .vscode/mcp.json with command uvx and args [\"mcp-for-blender\"]",
    "note": "the MCP server and its Blender add-on are third-party (GPL-3.0-or-later from 2.4.0); the owner installs them with their own consent, White Rose never does",
}


def _candidates(explicit):
    if explicit is not None:
        if not isinstance(explicit, str) or not Path(explicit).is_absolute():
            raise ValueError("blender must be an absolute path to the Blender program")
        return [("payload", explicit)]
    out = []
    env = os.environ.get("BLENDER")
    if env:
        out.append(("BLENDER", env))
    which = shutil.which("blender")
    if which:
        out.append(("PATH", which))
    plat = "win32" if sys.platform.startswith("win") else ("darwin" if sys.platform == "darwin" else "linux")
    for pattern in KNOWN_PATHS[plat]:
        for v in (_VERSIONS if "{v}" in pattern else (None,)):
            out.append(("known_path", pattern.format(v=v) if v else pattern))
    return out


def locate(explicit=None):
    tried = []
    for origin, path in _candidates(explicit):
        p = Path(path)
        tried.append(path)
        if p.is_file() and os.access(p, os.X_OK):
            return {"found": True, "path": str(p), "origin": origin, "tried": tried}
    return {"found": False, "path": None, "origin": None, "tried": tried}


def run_check(blender, render=False, timeout=120):
    with tempfile.TemporaryDirectory(prefix="wr-blender-connect-") as tmp:
        out = Path(tmp) / "report.json"
        cmd = [blender, "-b", "--factory-startup", "--python-exit-code", "1",
               "--python", str(CHECK_SCRIPT), "--", str(out)] + (["render"] if render else [])
        try:
            run = subprocess.run(cmd, capture_output=True, timeout=timeout, cwd=tmp)
        except subprocess.TimeoutExpired:
            return {"ran": True, "ok": False, "error": f"timed out after {timeout}s"}
        except OSError as error:
            return {"ran": False, "ok": False, "error": f"{type(error).__name__}: {error}"[:300]}
        if not out.is_file():
            tail = run.stderr.decode("utf-8", "replace")[-400:]
            return {"ran": True, "ok": False, "exit_code": run.returncode,
                    "error": "no report written: " + tail}
        report = json.loads(out.read_text(encoding="utf-8"))
        report.update(ran=True, exit_code=run.returncode)
        report["ok"] = bool(report.get("ok")) and run.returncode == 0
        return report


def connect(payload):
    allowed = {"mode", "blender", "run_test", "render", "port", "timeout"}
    if not isinstance(payload, dict) or set(payload) - allowed:
        raise ValueError("payload accepts mode?, blender?, run_test?, render?, port?, timeout?")
    mode = payload.get("mode", "auto")
    if mode not in ("auto", "mcp", "headless"):
        raise ValueError("mode must be auto, mcp or headless")
    run_test = payload.get("run_test", False)
    render = payload.get("render", False)
    if not isinstance(run_test, bool) or not isinstance(render, bool):
        raise ValueError("run_test and render must be true or false")
    port = payload.get("port", 9876)
    timeout = payload.get("timeout", 120)
    if type(timeout) is not int or not 10 <= timeout <= 600:
        raise ValueError("timeout must be an integer 10..600 seconds")

    steps = []
    explicit = payload.get("blender")
    found = locate(explicit)
    # Only the host's configuration can authorize an executable, not a tool payload.
    trusted = locate() if explicit is not None and run_test and mode != "mcp" else found
    if explicit is not None and run_test and mode != "mcp" and (
        not trusted["found"] or not found["found"] or
        Path(trusted["path"]).resolve() != Path(found["path"]).resolve()
    ):
        raise ValueError("set BLENDER in the host environment to select the program to run")
    steps.append({"id": "blender-found", "state": "pass" if found["found"] else "fail",
                  "detail": found["path"] or "Blender not found; set BLENDER or pass blender"})
    check = None
    if mode in ("auto", "headless"):
        if not run_test:
            steps.append({"id": "headless-test", "state": "skipped",
                          "detail": "set run_test: true to start Blender in the background for a real check"})
        elif not found["found"]:
            steps.append({"id": "headless-test", "state": "skipped", "detail": "no Blender to run"})
        else:
            check = run_check(found["path"], render=render, timeout=timeout)
            steps.append({"id": "headless-test", "state": "pass" if check["ok"] else "fail",
                          "detail": check.get("blender_version") or check.get("error")})
    mcp = None
    if mode in ("auto", "mcp"):
        mcp = blendermcp_probe("127.0.0.1", port)
        steps.append({"id": "mcp-port", "state": "unverified" if mcp["answering"] else "fail",
                      "detail": f"localhost:{mcp['port']} " + ("TCP answering; Blender MCP not verified" if mcp["answering"]
                                                               else "not answering; start the add-on's server in Blender")})
    steps.append({"id": "file-bridge", "state": "not_started",
                  "detail": "declared fallback only; White Rose never runs Python files from an inbox folder"})

    headless_ok = check is not None and check["ok"]
    ready = headless_ok
    route = "headless" if ready else None
    if ready:
        verdict = "ready: build may start after the storyboard is approved"
    elif mcp and mcp["answering"]:
        verdict = "not_verified: TCP port is open; verify Blender MCP in its client"
    elif found["found"] and not run_test and mode != "mcp":
        verdict = "not_tested: Blender was found but not run; rerun with run_test: true"
    else:
        verdict = "not_ready: do not build a 3D film yet"
    return {"ready": ready, "route": route, "verdict": verdict, "mode": mode,
            "steps": steps, "blender": found, "check": check, "mcp": mcp,
            "mcp_register": MCP_REGISTER,
            "next": ("film.blendermcp compiles the allowed MCP tools; film.cinema / render.film_render build the film"
                     if ready else "install Blender (owner's choice), then rerun this check"),
            "source": SOURCE_NOTE}


HANDLERS = {CAPABILITY: connect}
INFO = {
    CAPABILITY: ("الخطوة صفر قبل فيلم Blender بالكود: إيجاد Blender واختبار اتصال حقيقي بلا واجهة (إنشاء مجسم ورندر صغير اختياري) وفحص منفذ Blender MCP المحلي، مع أوامر التسجيل لكل أداة ذكاء؛ جسر الملفات معلن ولا يُشغَّل",
                 "mode? (auto|mcp|headless), blender? (absolute path), run_test?, render?, port?, timeout?"),
}
