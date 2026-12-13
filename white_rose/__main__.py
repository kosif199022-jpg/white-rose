import argparse
import json
from pathlib import Path
import sys

from . import agent_index, core


def main():
    # CLI JSON is UTF-8 on every platform, including redirected Windows pipes.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    p=argparse.ArgumentParser(prog="white_rose")
    sub=p.add_subparsers(dest="mode",required=True)
    sub.add_parser("capabilities")
    sub.add_parser("doctor")
    plan=sub.add_parser("plan");plan.add_argument("task");plan.add_argument("--available",nargs="*")
    run=sub.add_parser("run");run.add_argument("capability");run.add_argument("input",type=Path)
    desc=sub.add_parser("describe");desc.add_argument("capability")
    idx=sub.add_parser("index");idx.add_argument("--write",action="store_true",
        help="write capabilities.json in the White Rose folder instead of printing")
    a=p.parse_args()
    try:
        if a.mode=="capabilities": result=core.capabilities()
        elif a.mode=="doctor":
            result={"python":sys.version.split()[0],"registered":len(core.HANDLERS),
                    "runtime_requires_external_repo":False,"depth":"installation_smoke_only",
                    **agent_index.doctor()}
        elif a.mode=="describe": result=agent_index.describe(a.capability)
        elif a.mode=="index":
            text=agent_index.render()
            if not a.write:
                sys.stdout.write(text);return
            target=agent_index.ROOT/agent_index.INDEX_FILE
            with target.open("w",encoding="utf-8",newline="\n") as f: f.write(text)
            result={"written":str(target),"count":len(core.HANDLERS)}
        elif a.mode=="plan": result=core.plan(a.task,a.available)
        else:
            with a.input.open("rb") as f: raw=f.read(2_000_001)
            if len(raw)>2_000_000: raise ValueError("input file exceeds 2 MB")
            result=core.execute(a.capability,json.loads(raw))
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError) as e:
        p.exit(2,f"white_rose: {e}\n")

if __name__=="__main__": main()
