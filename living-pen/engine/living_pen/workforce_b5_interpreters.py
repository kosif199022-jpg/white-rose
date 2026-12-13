"""Bounded native interpreter Bézier crossover into the Living Pen renderer."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from .language_workers import _environment

NAMES = ("mruby", "Clojure", "Racket", "Fennel", "Forth", "MoonScript", "Janet")
FENNEL_SHA256 = "7edd9c6b0bb055e29434e655766100609c255be021336f5bb2b572672c55cc10"
MOONSCRIPT_SHA256 = "b98e58f4657ffc2e730904da0b4034796ff16f08e4e6c47c681905fd56509037"
MOON_DRIVER = """
local m=require("moonscript.base")
if arg[1]=="--version" then require("moonscript.version").print_version()
else assert(m.loadfile(arg[1]))() end
"""
SOURCES = {
    "MoonScript": ("curve.moon", """
blend = (a,b,i) -> a*(16-i)+b*i
curve = (a,b,c,d,i) ->
  ab, bc, cd=blend(a,b,i),blend(b,c,i),blend(c,d,i)
  blend(blend(ab,bc,i),blend(bc,cd,i),i)
rows=[string.format("[%d,%d]",curve(10,25,75,90,i),curve(12,70,70,12,i)) for i=0,16]
print "["..table.concat(rows,",").."]"
"""),
    "Janet": ("curve.janet", """
(defn blend [a b i] (+ (* a (- 16 i)) (* b i)))
(defn curve [a b c d i]
  (let [ab (blend a b i) bc (blend b c i) cd (blend c d i)]
    (blend (blend ab bc i) (blend bc cd i) i)))
(def rows (seq [i :range [0 17]]
  (string "[" (curve 10 25 75 90 i) "," (curve 12 70 70 12 i) "]")))
(print "[" (string/join rows ",") "]")
"""),
    "mruby": ("curve.rb", """
def blend(a,b,i); a*(16-i) + b*i; end
def curve(a,b,c,d,i)
  ab,bc,cd=blend(a,b,i),blend(b,c,i),blend(c,d,i)
  blend(blend(ab,bc,i),blend(bc,cd,i),i)
end
rows=(0..16).map {|i| "[#{curve(10,25,75,90,i)},#{curve(12,70,70,12,i)}]"}
puts "[" + rows.join(",") + "]"
"""),
    "Clojure": ("curve.clj", """
(require 'clojure.string)
(defn blend [a b i] (+ (* a (- 16 i)) (* b i)))
(defn curve [a b c d i]
  (let [ab (blend a b i), bc (blend b c i), cd (blend c d i)]
    (blend (blend ab bc i) (blend bc cd i) i)))
(println (str "[" (clojure.string/join "," (for [i (range 17)]
    (str "[" (curve 10 25 75 90 i) "," (curve 12 70 70 12 i) "]"))) "]"))
"""),
    "Racket": ("curve.rkt", """
#lang racket/base
(define (blend a b i) (+ (* a (- 16 i)) (* b i)))
(define (curve a b c d i)
  (let ([ab (blend a b i)] [bc (blend b c i)] [cd (blend c d i)])
    (blend (blend ab bc i) (blend bc cd i) i)))
(display "[")
(for ([i (in-range 17)])
  (when (> i 0) (display ","))
  (printf "[~a,~a]" (curve 10 25 75 90 i) (curve 12 70 70 12 i)))
(displayln "]")
""".lstrip()),
    "Fennel": ("curve.fnl", """
(fn blend [a b i] (+ (* a (- 16 i)) (* b i)))
(fn curve [a b c d i]
  (let [ab (blend a b i) bc (blend b c i) cd (blend c d i)]
    (blend (blend ab bc i) (blend bc cd i) i)))
(local rows [])
(for [i 0 16]
  (table.insert rows (string.format "[%d,%d]" (curve 10 25 75 90 i) (curve 12 70 70 12 i))))
(print (.. "[" (table.concat rows ",") "]"))
"""),
    "Forth": ("curve.fs", """
: pen-mix { a b j -- v }  a 16 j - *  b j * + ;
: pen-curve { a b c d j -- v }
    a b j pen-mix  b c j pen-mix  j pen-mix
    b c j pen-mix  c d j pen-mix  j pen-mix
    j pen-mix ;
: pen-test
  91 emit
  17 0 do
    i 0> if 44 emit then
    91 emit
    10 25 75 90 i pen-curve .
    44 emit
    12 70 70 12 i pen-curve .
    93 emit
  loop
  93 emit cr ;
pen-test bye
"""),
}


def validate(raw):
    if len(raw) > 16384:
        raise ValueError("oversized interpreter reply")
    values = json.loads(raw)
    # Independent Bernstein basis, while the workers use three lerp stages.
    targets=[]
    for i in range(17):
        u=16-i
        targets.append([u**3*a+3*u*u*i*b+3*u*i*i*c+i**3*d
                        for a,b,c,d in ((10,25,75,90),(12,70,70,12))])
    if (not isinstance(values,list) or len(values)!=17 or
        any(not isinstance(row,list) or len(row)!=2 or any(type(x) is not int for x in row)
            for row in values) or values!=targets):
        raise ValueError("original interpreter reply disagrees with curve oracle")
    return [[x/409600 for x in pair] for pair in values]


def profile_command(name, base, env):
    d=base/"distro"
    if name=="Janet":
        return [str(d/"janet/janet-v1.42.1-linux/bin/janet")],["--version"],"1.42.1","1.42.1"
    if name=="MoonScript":
        src=d/"moon/moonscript-0.6.0"
        with (base/"debs/moonscript-v0.6.0.tar.gz").open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=MOONSCRIPT_SHA256:
                raise ValueError("incorrect pinned MoonScript archive")
        if not (src/"moonscript/base.lua").is_file():
            raise FileNotFoundError("pinned MoonScript distribution not found")
        path=d/"moon/usr/lib/x86_64-linux-gnu/lua/5.4"
        if not (path/"lpeg.so").is_file():
            raise FileNotFoundError("Lua 5.4 LPeg not found")
        env.update(LUA_PATH=f"{src}/?.lua;{src}/?/init.lua",LUA_CPATH=f"{path}/?.so")
        # The release tag is v0.6.0; its generated version module still reports 0.5.0.
        return [str(d/"lua5.4/usr/bin/lua5.4"),"-e",MOON_DRIVER,"-"],["--version"],"v0.6.0 source tag","MoonScript version 0.5.0"
    if name=="mruby":
        return [str(d/"mruby/usr/bin/mruby")],["--version"],"3.3.0","mruby 3.3.0"
    if name=="Racket":
        prefix=d/"racket"
        return [str(prefix/"usr/bin/racket"),"-X",str(prefix/"usr/share/racket/collects")],["--version"],"8.16","Racket v8.16"
    if name=="Clojure":
        java=shutil.which("java")
        if not java:
            raise FileNotFoundError("Java runtime for Clojure not available")
        jars=d/"clojure/usr/share/java"
        paths=[jars/x for x in ("clojure-1.12.0.jar","spec.alpha.jar","core.specs.alpha.jar","jsr166y.jar")]
        if not all(x.is_file() for x in paths):
            raise FileNotFoundError("pinned Clojure jars not all present")
        return [java,"-cp",os.pathsep.join(map(str,paths)),"clojure.main"],["-e","(println (clojure-version))"],"1.12.0","1.12.0"
    if name=="Fennel":
        src=base/"fennel-1.5.3.lua"
        with src.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=FENNEL_SHA256:
                raise ValueError("incorrect pinned Fennel source")
        return [str(d/"lua5.4/usr/bin/lua5.4"),str(src)],["--version"],"1.5.3","Fennel 1.5.3"
    if name=="Forth":
        prefix=d/"forth"
        folders=[prefix/"usr/lib/x86_64-linux-gnu/gforth/0.7.3",prefix/"usr/share/gforth/0.7.3"]
        if not all(p.is_dir() for p in folders):
            raise FileNotFoundError("pinned Gforth image and libraries not found")
        env["GFORTHPATH"]=os.pathsep.join(map(str,folders))
        return [str(prefix/"usr/bin/gforth")],["--version"],"0.7.3","gforth 0.7.3"
    raise ValueError("unknown fixed interpreter")


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown fixed interpreter")
    if profiles is None:
        raise FileNotFoundError("trusted interpreter profile required")
    base=Path(profiles).resolve()/"interpreters-native"
    root=Path(root).resolve()
    env=dict(_environment(),HOME=str(root),XDG_CACHE_HOME=str(root/"cache"),XDG_CONFIG_HOME=str(root/"config"))
    cmd, flags, version, expected=profile_command(name,base,env)
    if not Path(cmd[0]).is_file():
        raise FileNotFoundError("pinned interpreter executable not available: "+name)

    def invoke(args):
        result=subprocess.run(args,cwd=root,env=env,stdin=subprocess.DEVNULL,
                              capture_output=True,timeout=35)
        if result.returncode:
            diagnostics=result.stderr.decode("utf8",errors="replace").strip().splitlines()
            raise ValueError(f"{name} native execution failed: "+(diagnostics[-1][:180] if diagnostics else "no diagnostic"))
        return result

    stamp=invoke([*cmd,*flags])
    if expected.lower().encode() not in (stamp.stdout+stamp.stderr).lower():
        raise ValueError(f"{name} profile version mismatch")
    filename,source=SOURCES[name]
    path=root/filename
    with path.open("x",encoding="ascii") as f:
        f.write(source)
    raw=invoke([*cmd,str(path)]).stdout
    points=validate(raw)
    return points,dict(executed=name,version=version,backend="pinned original interpreter",
        source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        geometry_sha256=hashlib.sha256(raw).hexdigest(),points=len(points),fallback=False)
