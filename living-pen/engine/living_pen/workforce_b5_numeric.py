"""Fixed numeric worker probes: native Halide, J, and Uiua ink geometry."""
import hashlib
from importlib.metadata import distributions
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from .language_workers import _environment

NAMES = ("Halide","J","Uiua")
HALIDE_VERSION = "22.1.0"
J_VERSION = "9.6.3"
UIUA_VERSION = "0.19.1"

HALIDE = """
import json,sys
sys.path.insert(0,sys.argv[1])
import halide as h
import numpy as np
i=h.Var("i")
t=h.cast(h.Int(32),i)
u=16-t
f=h.Func("points")
f[i]=(10*u*u*u+75*u*u*t+225*u*t*t+90*t*t*t,
      12*u*u*u+210*u*u*t+210*u*t*t+12*t*t*t)
f.vectorize(i,8,h.TailStrategy.GuardWithIf)
f.compile_jit(h.get_host_target())
print(json.dumps([np.array(a).tolist() for a in f.realize([17])]))
"""

J = """
((1!:2)&2) ": (9!:14) ''
T =: i.17
U =: 16 - T
A =: U ^ 3
B =: T * U ^ 2
C =: U * T ^ 2
D =: T ^ 3
X =: (10*A) + (75*B) + (225*C) + 90*D
Y =: (12*A) + (210*B) + (210*C) + 12*D
((1!:2)&2) ": X
((1!:2)&2) ": Y
(2!:55) 0
"""

UIUA = """
T ← ⇡17
U ← - T 16
A ← ⁿ3 U
B ← × T ⁿ2 U
C ← × U ⁿ2 T
D ← ⁿ3 T
X ← + (×10 A) + (×75 B) + (×225 C) ×90 D
Y ← + (×12 A) + (×210 B) + (×210 C) ×12 D
&p X
&p Y
"""


def oracle():
    # de Casteljau in integers, independently of each native Bernstein kernel.
    def point(knots,t):
        u=16-t
        for _ in range(3):
            knots=[u*a+t*b for a,b in zip(knots,knots[1:])]
        return knots[0]
    return [[point([10,25,75,90],i),point([12,70,70,12],i)] for i in range(17)]


def validate(raw):
    if (not isinstance(raw,list) or len(raw)!=17 or
            any(not isinstance(p,list) or len(p)!=2 or any(type(c) is not int for c in p) for p in raw)
            or raw != oracle()):
        raise ValueError("native samples disagree with exact independent Bézier oracle")
    return [[round(v / 409600, 12) for v in pt] for pt in raw]


def _text_rows(text, wrapped=False):
    rows = []
    pattern = r"\[(\d+(?: +\d+)*)\]" if wrapped else r"(\d+(?: +\d+)*)"
    for line in text.splitlines():
        token = re.fullmatch(pattern, line.strip())
        if token is None:
            raise ValueError("invalid native numeric row")
        rows.append([int(x) for x in token.group(1).split()])
    if len(rows) != 2 or any(len(r) != 17 for r in rows):
        raise ValueError("expected two fixed numeric coordinate arrays")
    return rows


def geometry(name, root, profiles):
    """Run original code in the explicitly selected profile and return checked samples."""
    if name not in NAMES:
        raise ValueError("unknown fixed numeric probe")
    if profiles is None:
        raise FileNotFoundError("pass the trusted b5-numeric profile parent")
    base = Path(profiles).resolve()/"b5-numeric"
    root = Path(root).resolve()
    env = dict(_environment(), HOME=str(root), XDG_CONFIG_HOME=str(root/"config"),
               XDG_CACHE_HOME=str(root/"cache"), HL_NUM_THREADS="1")

    def call(args):
        proc = subprocess.run(args, cwd=root, env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=45, check=True)
        if len(proc.stdout) > 8192 or len(proc.stderr) > 8192:
            raise ValueError("oversized native receipt")
        return proc.stdout.decode("utf8","strict").strip()

    if name == "Halide":
        lib = base/"halide-python"
        installed = {p.metadata["Name"].lower().replace("_","-"):p.version
                     for p in distributions(path=[str(lib)])}
        for package in ("halide","halide-bin","halide-runtime"):
            if package not in installed:
                raise FileNotFoundError("optional Halide compiler profile unavailable")
            if installed[package] != HALIDE_VERSION:
                raise ValueError("Halide profile distribution version mismatch")
        source = root/"geometry.py"
        source.write_text(HALIDE,encoding="ascii")
        rows = json.loads(call([sys.executable,"-IS",str(source),str(lib)]))
        version,backend=HALIDE_VERSION,"Halide native CPU JIT (vectorized int32)"
    elif name == "J":
        exe = base/"bin"/"j64"/("jconsole.exe" if os.name=="nt" else "jconsole")
        if not exe.is_file():
            raise FileNotFoundError("official pinned J j64 runtime unavailable")
        source=root/"geometry.ijs"
        source.write_text(J,encoding="ascii")
        lines=call([str(exe),"-jprofile",str(source)]).splitlines()
        if not lines or not lines[0].startswith("j"+J_VERSION+"/j64/"):
            raise ValueError("unexpected J runtime version")
        rows=_text_rows("\n".join(lines[1:]))
        version,backend=J_VERSION,"J 64-bit native array runtime"
    else:
        exe = base/"bin"/("uiua.exe" if os.name=="nt" else "uiua")
        if not exe.is_file():
            raise FileNotFoundError("official pinned Uiua runtime unavailable")
        if call([str(exe),"--version"]) != "uiua "+UIUA_VERSION:
            raise ValueError("unexpected Uiua runtime version")
        source=root/"geometry.ua"
        source.write_text(UIUA,encoding="utf8")
        rows=_text_rows(call([str(exe),"run",str(source)]),wrapped=True)
        version,backend=UIUA_VERSION,"Uiua native array runtime"
    if not isinstance(rows,list) or len(rows)!=2 or any(not isinstance(r,list) or len(r)!=17 for r in rows):
        raise ValueError("invalid native coordinate array shape")
    points=validate([list(p) for p in zip(*rows)])
    return points,dict(executed=name,version=version,backend=backend,points=len(points),fallback=False,
        geometry_sha256=hashlib.sha256(json.dumps(points,separators=(",",":")).encode()).hexdigest(),
        program_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
