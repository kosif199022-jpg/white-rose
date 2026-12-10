"""Optional pinned native Rapier backend for the seven-technique ink shot."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

MODULE_SHA256="84b8a4425c8930a627451178c1bb01586ba6c47d93f6f25c80f7af0ca7f1760f"
VERSION="0.19.2"


def simulate(module, target):
    if type(target) is not int or not 12<=target<=35:
        raise ValueError("Rapier needs a valid contact frame")
    module=Path(module).resolve(strict=True)
    if not module.is_file() or module.suffix.lower()!=".cjs":
        raise ValueError("use the pinned Rapier CJS runtime file")
    with module.open("rb") as source:
        data=source.read(5_000_001)
    if len(data)>5_000_000 or hashlib.sha256(data).hexdigest()!=MODULE_SHA256:
        raise ValueError("Rapier runtime hash does not match the pinned release")
    node=shutil.which("node")
    if not node:
        raise ValueError("native Rapier mode needs Node")
    worker=Path(__file__).with_name("workers")/"creative_rapier.cjs"
    env={k:v for k,v in os.environ.items() if k.upper() not in {"NODE_OPTIONS","NODE_PATH"}}
    with tempfile.TemporaryDirectory(prefix="white-rose-rapier-") as d:
        local=Path(d)/"rapier.cjs"
        local.write_bytes(data)
        try:
            run=subprocess.run([node,str(worker),str(local),str(target)],cwd=d,env=env,
                               stdin=subprocess.DEVNULL,capture_output=True,check=True,timeout=25)
        except (OSError,subprocess.SubprocessError) as exc:
            raise ValueError("pinned Rapier runtime failed to complete") from exc
    track=json.loads(run.stdout)
    y,hits=track["y"],track["contacts"]
    if (track["version"]!=VERSION or track["substeps_per_frame"]!=10 or len(y)!=48
            or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=279.6 for v in y)
            or not isinstance(hits,list) or not hits or hits[0]!=target
            or any(type(i) is not int or not 1<=i<len(y) for i in hits)
            or hits!=sorted(set(hits)) or min(y[target+1:target+5])>=y[target]):
        raise ValueError("Rapier contact proof failed")
    return y,hits,{"engine":"rapier3d_wasm","version":VERSION,"module_sha256":MODULE_SHA256,
                   "substeps_per_frame":10,"observed_first_contact_frame":hits[0],
                   "max_penetration_px":round(max(0.,max(y)-279),6)}
