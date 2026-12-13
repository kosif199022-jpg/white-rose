"""Pinned Nim, D and OCaml workers for a fixed closed two-cubic ink leaf."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from .language_workers import _environment

NAMES = ("Nim", "D", "OCaml")
PINS = {
    "Nim": ("2.2.4", ("nim-2.2.4", "bin", "nim")),
    "D": ("2.111.0", ("dmd2", "linux", "bin64", "dmd")),
    "OCaml": ("4.13.1", ("ocaml-4.13.1","usr","bin","ocamlopt.opt")),
}

# Both kernels use fixed-point de Casteljau. The oracle uses the independent
# Bernstein basis; exact bit-for-bit integer agreement is required.
NIM = """
import std/json

proc cubic(a,b,c,d,i: int): int =
  let u = 16-i
  let lo = u*a+i*b
  let md = u*b+i*c
  let hi = u*c+i*d
  result = u*(u*lo+i*md)+i*(u*md+i*hi)

var p: seq[array[2,int]]
for i in 0..16:
  p.add([cubic(12,29,59,87,i), cubic(70,14,14,24,i)])
for i in 1..16:
  p.add([cubic(87,83,37,12,i), cubic(24,66,92,70,i)])
echo $(%p)
"""
DMD = """
import std.stdio : writeln, write;

int cubic(int a,int b,int c,int d,int i) {
    int u=16-i;
    auto lo=u*a+i*b, md=u*b+i*c, hi=u*c+i*d;
    return u*(u*lo+i*md)+i*(u*md+i*hi);
}
void main() {
    write("[");
    foreach (i; 0..17) {
        if (i) write(",");
        write("[",cubic(12,29,59,87,i),",",cubic(70,14,14,24,i),"]");
    }
    foreach (i; 1..17)
        write(",[",cubic(87,83,37,12,i),",",cubic(24,66,92,70,i),"]");
    writeln("]");
}
"""

OCAML = """
let cubic a b c d i =
  let u = 16 - i in
  let lo = u*a+i*b and md = u*b+i*c and hi = u*c+i*d in
  u*(u*lo+i*md)+i*(u*md+i*hi)
let () =
  print_string "[";
  for i=0 to 16 do
    if i>0 then print_string ",";
    Printf.printf "[%d,%d]" (cubic 12 29 59 87 i) (cubic 70 14 14 24 i)
  done;
  for i=1 to 16 do
    Printf.printf ",[%d,%d]" (cubic 87 83 37 12 i) (cubic 24 66 92 70 i)
  done;
  print_endline "]"
"""
SOURCE = {"Nim":("nim",NIM),"D":("d",DMD),"OCaml":("ml",OCAML)}


def oracle():
    p = []
    for start, controls in ((0, ((12, 29, 59, 87), (70, 14, 14, 24))),
                            (1, ((87, 83, 37, 12), (24, 66, 92, 70)))):
        for i in range(start, 17):
            u = 16-i
            p.append([u**3*a + 3*u*u*i*b + 3*u*i*i*c + i**3*d
                      for a,b,c,d in controls])
    return p


def parse_geometry(raw):
    if len(raw)>16_384:
        raise ValueError("oversized native compiler geometry")
    rows = json.loads(raw)
    if (not isinstance(rows,list) or len(rows)!=33 or any(
            not isinstance(row,list) or len(row)!=2 or any(type(v) is not int for v in row)
            for row in rows) or rows!=oracle()):
        raise ValueError("native compiler geometry disagrees with Bernstein oracle")
    return [[x/409600, y/409600] for x,y in rows]


def geometry(name, root, profiles):
    """Return normalized points plus native proof; caller renders them."""
    if name not in PINS:
        raise ValueError("unknown fixed compiler worker")
    if profiles is None:
        raise FileNotFoundError("trusted compiler profile required")
    root = Path(root).resolve()
    base = Path(profiles).resolve()
    # Publishable probes are Linux-only until other native layouts are tested.
    if os.name!="posix":
        raise FileNotFoundError("current pinned compiler profiles use Linux executables")
    version, rel = PINS[name]
    exe = base.joinpath(*rel).resolve()
    if not exe.is_relative_to(base) or not exe.is_file():
        raise FileNotFoundError("missing trusted pinned compiler "+name)
    target = root/"ink-leaf"
    suffix, text = SOURCE[name]
    src = root/("inkleaf."+suffix)
    src.write_text(text,encoding="ascii")
    env = dict(_environment(),HOME=str(root),XDG_CACHE_HOME=str(root/"cache"))
    # Do not source user config from HOME; install configuration for D's
    # standard library resides beside the trusted pinned compiler.
    if name=="OCaml":
        env["OCAMLLIB"] = str(base/"ocaml-4.13.1"/"usr"/"lib"/"ocaml")
    opts = dict(cwd=root,env=env,capture_output=True,check=True)
    version_flag = "-version" if name=="OCaml" else "--version"
    stamp = subprocess.run([str(exe),version_flag],timeout=15,**opts).stdout
    line = stamp.decode("utf8",errors="replace").splitlines()[0][:200]
    if not re.search(r"(?<![\d.])v?"+re.escape(version)+r"(?![\d.])",line):
        raise ValueError("mismatched pinned compiler "+name)
    args = (["c","--skipUserCfg:on","--skipParentCfg:on","--skipProjCfg:on",
             "--hints:off","--warnings:off","--nimcache:"+str(root/"nimcache"),
             "--out:"+str(target),str(src)] if name=="Nim"
            else ["-quiet","-of="+str(target),str(src)] if name=="D"
            else ["-o",str(target),str(src)])
    subprocess.run([str(exe),*args],timeout=100,**opts)
    with target.open("rb") as compiled:
        binary_sha = hashlib.file_digest(compiled,"sha256").hexdigest()
    raw = subprocess.run([str(target)],timeout=15,**opts).stdout
    points = parse_geometry(raw)
    return points, dict(executed=name,version=version,backend="pinned original native compiler",
                         geometry_sha256=hashlib.sha256(raw).hexdigest(),
                         compiled_sha256=binary_sha,fallback=False)
