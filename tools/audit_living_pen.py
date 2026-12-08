"""Record the tracked component inventory and statically inspect Python definitions."""
import ast
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

def audit(repo):
    def git(*args):
        return subprocess.check_output(["git","-C",str(repo),*args])
    pin=git("rev-parse","HEAD").decode().strip()
    names=git("ls-tree","-r","--name-only","-z",pin).decode("utf-8","replace").strip("\0").split("\0")
    entries=[]
    totals=Counter()
    unparsed=[]
    for name in names:
        path=Path(name)
        group="/".join(path.parts[:2]) if path.parts[0] in {"engine","teach","deep"} and len(path.parts)>2 else (path.parts[0] if len(path.parts)>1 else "root")
        totals[group]+=1
        if path.suffix!=".py":
            continue
        rec={"path":name,"group":group,"test":path.name.startswith("test_")}
        content=repo/name
        try:
            if content.is_symlink() or content.stat().st_size>2_000_000:
                raise ValueError("nonregular or oversized source")
            root=ast.parse(content.read_bytes(),filename=name)
        except (OSError,ValueError,SyntaxError) as e:
            rec["unparsed"]=type(e).__name__; unparsed.append(name)
        else:
            rec["functions"]=[n.name for n in root.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
            rec["classes"]=[n.name for n in root.body if isinstance(n,ast.ClassDef)]
            rec["has_module_description"]=ast.get_docstring(root) is not None
        entries.append(rec)
    return {"repository":"kosif199022-jpg/living-pen","commit":pin,"tracked_paths":len(names),
            "counts_by_group":dict(sorted(totals.items())),"filetypes":dict(Counter(Path(x).suffix.lower() or "none" for x in names).most_common()),
            "python_modules":len(entries),"python_unparsed":unparsed,"python":entries,
            "scope":"Tracked path inventory and static Python declarations only. Not code execution or an all-file semantic review."}

if __name__=="__main__":
    report=audit(Path(sys.argv[1]).resolve())
    Path(sys.argv[2]).write_text(json.dumps(report,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
