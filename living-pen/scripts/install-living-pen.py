#!/usr/bin/env python3
"""Install the verified Living Pen Studio dependencies into a local venv."""

import argparse
import base64
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import venv

ROOT=Path(__file__).resolve().parents[1]
ENV=ROOT/".venv"
LAUNCH=ROOT/"scripts"/"start-studio.py"
PY=ENV/("Scripts/python.exe" if os.name=="nt" else "bin/python")


def verify():
    def rpc(i, method, params=None):
        return dict(jsonrpc="2.0",id=i,method=method,params=params or {})
    scene=dict(version=1,width=48,height=48,fps=12,frames=12,layers=[
        dict(id="paper",strokes=[dict(id="ink",points=[[4,16],[23,38],[44,12]],color=[169,32,55])])])
    requests=[rpc(1,"initialize",{"protocolVersion":"2025-06-18","capabilities":{},
                                  "clientInfo":{"name":"living-pen-installer","version":"1"}}),
              dict(jsonrpc="2.0",method="notifications/initialized"),
              rpc(2,"tools/list"),
              rpc(3,"tools/call",dict(name="living_pen_render_frame",
                                     arguments=dict(scene=scene,format="png",frame=0))),
              rpc(4,"tools/call",dict(name="living_pen_pro_draw",arguments=dict(document=dict(
                  width=48,height=48,layers=[dict(ops=[dict(op="stroke",brush="ink_pen",points=[[4,16],[23,38],[44,12]])])]))))]
    encoded="".join(json.dumps(r)+"\n" for r in requests)
    run=subprocess.run([str(PY),str(LAUNCH),"--mcp"],input=encoded,encoding="utf-8",
                       capture_output=True,check=True,timeout=90)
    replies={r["id"]:r["result"] for r in map(json.loads,run.stdout.splitlines())}
    needed={"living_pen_status","living_pen_sample","living_pen_render_frame","living_pen_pro_brushes",
            "living_pen_pro_sample","living_pen_pro_draw","living_pen_pro_recognize","living_pen_pro_advise"}
    if not needed <= {t["name"] for t in replies[2]["tools"]} or "tools" not in replies[1]["capabilities"]:
        raise RuntimeError("MCP handshake failed")
    for i in (3,4):
        result=replies[i]["content"][0]
        if result["type"]!="image" or not base64.b64decode(result["data"],validate=True).startswith(b"\x89PNG\r\n\x1a\n"):
            raise RuntimeError("the installed engine did not produce a PNG")
    status=json.loads(subprocess.check_output([str(PY),str(LAUNCH),"--doctor"],encoding="utf-8",timeout=30))
    if (status["numpy"],status["pillow"]) != ("2.5.5","13.0.0"):
        raise RuntimeError("The installed dependency versions do not match the lock")
    return status


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true",help="verify only, no network or writes")
    p.add_argument("--wheelhouse",type=Path,help="install offline using existing wheels in this folder")
    a=p.parse_args()
    if sys.version_info<(3,12):
      p.error("Python 3.12+ is required")
    if (a.check and a.wheelhouse) or (a.wheelhouse is not None and not a.wheelhouse.is_dir()):
      p.error("provide an existing wheelhouse only when installing")
    if not a.check:
        if not PY.is_file():
            # This is the only environment the installer creates or updates.
            venv.EnvBuilder(with_pip=True).create(ENV)
        wheel_args=["--no-index","--find-links",str(a.wheelhouse.absolute())] if a.wheelhouse else []
        subprocess.run([str(PY),"-I","-m","pip","--isolated","--disable-pip-version-check",
                        "install","--only-binary=:all:",*wheel_args,"-r",str(ROOT/"requirements-studio.lock")],
                       check=True,timeout=360)
    elif not PY.is_file():
        p.error("Living Pen is not installed yet")
    runtime=verify()
    command=[str(PY),str(LAUNCH),"--mcp"]
    quote = subprocess.list2cmdline if os.name=="nt" else shlex.join
    info=dict(ok=True,studio=quote(command[:-1]),mcp={"mcpServers":{"living-pen":{"command":command[0],"args":command[1:]}}},
              codex=quote(["codex","mcp","add","living-pen","--",*command]),
              claude_code=quote(["claude","mcp","add","--transport","stdio","living-pen","--",*command]),
              runtime=runtime,smoke_test="MCP initialize + list + scene PNG + Pro drawing PNG passed")
    print(json.dumps(info,ensure_ascii=True,indent=2))


if __name__=="__main__":
    try:
        main()
    except (OSError,subprocess.SubprocessError,KeyError,ValueError,RuntimeError) as exc:
        print(f"Living Pen setup did not complete: {exc}",file=sys.stderr)
        raise SystemExit(1) from exc
