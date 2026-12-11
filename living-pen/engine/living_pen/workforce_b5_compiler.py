"""Pinned Kotlin, Scala and Haxe geometry compilers.

Compile fixed de Casteljau leaf programs, run their actual target artifacts
and compare the resulting integer vertices against the Bernstein oracle.
"""
from pathlib import Path
import hashlib
import os
import re
import shutil
import subprocess

from .language_workers import _environment
from .workforce_compiler_native import parse_geometry

PINS = {
    "Kotlin": ("2.1.20", ("kotlin-2.1.20", "kotlinc", "bin", "kotlinc")),
    "Scala": ("2.13.17", ("scala-2.13.17", "bin", "scalac")),
    "Haxe": ("4.3.7", ("haxe-4.3.7", "haxe")),
}
NAMES = tuple(PINS)

KOTLIN = """
fun cubic(a:Int,b:Int,c:Int,d:Int,i:Int):Int {
  val u=16-i
  val p=u*a+i*b; val q=u*b+i*c; val r=u*c+i*d
  return u*(u*p+i*q)+i*(u*q+i*r)
}
fun main() {
  val p=mutableListOf<String>()
  for(i in 0..16) p.add("[${cubic(12,29,59,87,i)},${cubic(70,14,14,24,i)}]")
  for(i in 1..16) p.add("[${cubic(87,83,37,12,i)},${cubic(24,66,92,70,i)}]")
  println(p.joinToString(",", "[", "]"))
}
"""
SCALA = """
object InkLeaf {
  def cubic(a: Int,b: Int,c: Int,d: Int,i: Int): Int = {
    val u = 16-i
    val p = u*a+i*b; val q = u*b+i*c; val r = u*c+i*d
    u*(u*p+i*q)+i*(u*q+i*r)
  }
  def main(args: Array[String]): Unit = {
    val x=(0 to 16).map(i=>s"[${cubic(12,29,59,87,i)},${cubic(70,14,14,24,i)}]")
    val y=(1 to 16).map(i=>s"[${cubic(87,83,37,12,i)},${cubic(24,66,92,70,i)}]")
    println((x ++ y).mkString("[",",","]"))
  }
}
"""
HAXE = """
class InkLeaf {
  static function cubic(a:Int,b:Int,c:Int,d:Int,i:Int):Int {
    final u=16-i;
    final p=u*a+i*b; final q=u*b+i*c; final r=u*c+i*d;
    return u*(u*p+i*q)+i*(u*q+i*r);
  }
  static function main():Void {
    final points = [];
    for (i in 0...17) points.push([cubic(12,29,59,87,i),cubic(70,14,14,24,i)]);
    for (i in 1...17) points.push([cubic(87,83,37,12,i),cubic(24,66,92,70,i)]);
    js.Syntax.code("console.log({0})",haxe.Json.stringify(points));
  }
}
"""
SOURCES = {"Kotlin":("kt",KOTLIN),"Scala":("scala",SCALA),"Haxe":("hx",HAXE)}


def _require(program):
    executable=shutil.which(program)
    if not executable:
        raise FileNotFoundError("missing target runtime: "+program)
    return executable


def geometry(name, root, profiles):
    """Return normalized, oracle-verified points and evidence for one worker."""
    if name not in PINS:
        raise ValueError("unknown fixed batch-five compiler worker")
    if profiles is None or os.name != "posix":
        raise FileNotFoundError("trusted Linux compiler-b5-native profile required")
    root=Path(root).resolve()
    profile=(Path(profiles).resolve()/"compiler-b5-native").resolve()
    version, rel=PINS[name]
    exe=profile.joinpath(*rel).resolve()
    if not exe.is_relative_to(profile) or not exe.is_file():
        raise FileNotFoundError("missing pinned compiler: "+name)
    env=dict(_environment(), HOME=str(root), XDG_CACHE_HOME=str(root/"cache"))
    if name == "Haxe":
        env["HAXE_STD_PATH"]=str(exe.parent/"std")
    opts=dict(cwd=root,env=env,capture_output=True,check=True)
    version_flag="--version" if name=="Haxe" else "-version"
    stamp=subprocess.run([str(exe),version_flag],timeout=20,**opts)
    if not re.search(r"(?<![\d.])"+re.escape(version)+r"(?![\d.])",
                     (stamp.stdout+stamp.stderr).decode("utf8",errors="replace")):
        raise ValueError("mismatched pinned compiler "+name)
    suffix, code=SOURCES[name]
    src=root/("InkLeaf."+suffix)
    src.write_text(code,encoding="ascii")
    if name=="Kotlin":
        target=root/"ink-leaf.jar"
        cmd=[str(exe),str(src),"-include-runtime","-d",str(target)]
        runner=[_require("java"),"-jar",str(target)]
        backend="Kotlin compiler then JVM"
    elif name=="Scala":
        target=root/"InkLeaf.class"
        library=exe.parent.parent/"lib"/"scala-library.jar"
        if not library.is_file():
            raise FileNotFoundError("missing pinned Scala standard library")
        cmd=[str(exe),"-d",str(root),str(src)]
        runner=[_require("java"),"-cp",os.pathsep.join((str(root),str(library))),"InkLeaf"]
        backend="Scala compiler then JVM"
    else:
        target=root/"ink-leaf.js"
        cmd=[str(exe),"-cp",str(root),"-main","InkLeaf","-js",str(target)]
        runner=[_require("node"),str(target)]
        backend="Haxe compiler then JavaScript"
    subprocess.run(cmd,timeout=100,**opts)
    with target.open("rb") as artifact:
        binary_sha=hashlib.file_digest(artifact,"sha256").hexdigest()
    raw=subprocess.run(runner,timeout=20,**opts).stdout
    points=parse_geometry(raw)
    return points,dict(executed=name,version=version,backend=backend,
                       geometry_sha256=hashlib.sha256(raw).hexdigest(),
                       compiled_sha256=binary_sha,fallback=False)
