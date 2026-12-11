"""Run fixed artistic worker probes and prove that Living Pen consumed the outputs."""

import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from . import (compiled_curve, frame_exchange, global_drawing, go_physics,
               language_lab, language_workers, nadesiko_worker, unified_scene,
               workforce_catalog, workforce_extras, workforce_batch3,
               workforce_numeric_native, workforce_numeric_cli, workforce_three_native,
               workforce_compiler_native, workforce_shader_native, workforce_typeset,
               workforce_asymptote, workforce_visual_web, workforce_atrament,
               workforce_b5_shader, workforce_b5_osl, workforce_b5_compiler,
               workforce_b5_interpreters, workforce_b5_geometry, workforce_b5_logo,
               workforce_b5_art, workforce_b5_numeric, workforce_wake_cgal,
               workforce_wake_mypaint, workforce_dec4_lang, workforce_dec4_vector,
               workforce_dec4_art, workforce_dec4_regional, workforce_dec4_batch6, workforce_dec4_batch7,
               workforce_dec5_bqn, workforce_dec5_enoki, workforce_dec5_regional, workforce_dec5_ezhil,
               workforce_dec5_geogram, workforce_dec6_apl, workforce_dec6_geometry,
               workforce_dec6_odin, workforce_dec6_penrose, workforce_dec6_visual,
               workforce_dec7_seexpr, workforce_dec7_tldraw, workforce_dec7_tic80,
               workforce_dec7_basic256)

SCHEMA = "living-pen.workforce-proof.v1"
HERE = Path(__file__).resolve().parent
DEC5_STROKES = {
    name: module.geometry
    for module in (workforce_dec5_bqn, workforce_dec5_enoki, workforce_dec5_regional, workforce_dec5_geogram)
    for name in module.NAMES
}
DEC6_STROKES = {
    name: module.geometry
    for module in (workforce_dec6_odin, workforce_dec6_geometry, workforce_dec6_penrose)
    for name in module.NAMES
}
DEC7_STROKES = {
    name: module.geometry
    for module in (workforce_dec7_seexpr, workforce_dec7_basic256)
    for name in module.NAMES
}
PROBES = ("Python","JavaScript","Ruby","Wenyan","Lua","HSP","Paper.js","Nadesiko",
          "Java","Go","C","C++","Tonyu","Blender","FFmpeg")+workforce_extras.PNG_PROBES+workforce_extras.RENDER_TOOLS
NATIVE_CURVES = {**dict.fromkeys(workforce_numeric_native.NUMERIC_PROBES,workforce_numeric_native.geometry),
                 **dict.fromkeys(workforce_numeric_cli.NUMERIC_CLI_PROBES,workforce_numeric_cli.geometry),
                 **dict.fromkeys(workforce_three_native.GEOMETRY,workforce_three_native.geometry)}
EXTENSION_GEOMETRY = {
    **dict.fromkeys(workforce_dec6_apl.NAMES,workforce_dec6_apl.geometry),
    **dict.fromkeys(workforce_b5_shader.GEOMETRY,workforce_b5_shader.geometry),
    **dict.fromkeys(workforce_b5_osl.GEOMETRY,workforce_b5_osl.geometry),
    **dict.fromkeys(workforce_b5_compiler.NAMES,workforce_b5_compiler.geometry),
    **dict.fromkeys(workforce_b5_interpreters.NAMES,workforce_b5_interpreters.geometry),
    **dict.fromkeys(workforce_b5_geometry.NAMES,workforce_b5_geometry.geometry),
    **dict.fromkeys(workforce_b5_logo.NAMES,workforce_b5_logo.geometry),
    **dict.fromkeys(workforce_b5_numeric.NAMES,workforce_b5_numeric.geometry),
    **dict.fromkeys(workforce_wake_cgal.NAMES,workforce_wake_cgal.geometry),
    **dict.fromkeys(workforce_dec4_lang.NAMES,workforce_dec4_lang.geometry),
    **dict.fromkeys(workforce_dec4_regional.NAMES,workforce_dec4_regional.geometry),
}
WEB_RASTERS = {'p5.js':workforce_visual_web.render_p5, 'Atrament':workforce_atrament.render_atrament,
               'Excalidraw':workforce_dec6_visual.render, 'tldraw':workforce_dec7_tldraw.render}
EXTERNAL_RASTERS = workforce_typeset.NAMES + ('Asymptote','libmypaint','Anti-Grain Geometry','Pyxel','LÖVE','TIC-80') + tuple(WEB_RASTERS)
PROBES += (tuple(NATIVE_CURVES) + tuple(workforce_three_native.RENDER) + workforce_compiler_native.NAMES
           + workforce_shader_native.GEOMETRY + tuple(EXTENSION_GEOMETRY) + EXTERNAL_RASTERS + workforce_b5_art.NAMES + ("CFDG",) + workforce_dec4_batch6.NAMES + workforce_dec4_batch7.NAMES + tuple(DEC5_STROKES) + tuple(DEC6_STROKES) + tuple(DEC7_STROKES))
TOOLS = ('FFmpeg','Blender') + workforce_extras.RENDER_TOOLS + tuple(workforce_three_native.RENDER) + EXTERNAL_RASTERS + workforce_b5_art.NAMES
GLOBAL = {"Wenyan":"wenyan","Lua":"lua","HSP":"hsp","Paper.js":"paper"}
SPEC = dict(version=1,width=96,height=96,fps=12,frames=12,background=[245,238,221],layers=[
    dict(id="ink",strokes=[dict(id="probe",points=[[9,55],[43,28],[83,59]],color=[130,27,55],travel=[9,0])])])
SOURCE_PINS = {
    "prior_bounded_geometry":"https://github.com/kosif199022-jpg/golden-dragon-alloy-private/pull/115",
    "prior_academy":"https://github.com/kosif199022-jpg/golden-dragon-alloy-private/pull/120",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory():
    current = workforce_catalog.inventory()
    return dict(schema=SCHEMA,candidate_count=current["count"],prior_sources=SOURCE_PINS,
                mode="inventory-only",
                entries=[dict(x,verification="probe_available" if x["name"] in PROBES else
                              "reference_only" if x["proposed_job"]=="research methods" else "not_qualified",
                              execution_route="fixed-probe" if x["name"] in PROBES else
                              "research-reference" if x["proposed_job"]=="research methods" else "no-validated-adapter",
                              registered_probe=x["name"] in PROBES) for x in current["entries"]],
                warning="A catalogue row, installed binary, or prior historical run is not qualification.")


def write_png(spec, path):
    from io import BytesIO
    from PIL import Image
    from .render import render_spec, png_bytes
    rgb=render_spec(spec)
    raw=png_bytes(rgb)
    with Image.open(BytesIO(raw)) as im:
        im.verify()
    # A PNG of only its uniform background must not qualify the worker.
    if rgb.shape!=(256,256,3) or (rgb != rgb[0,0]).any(axis=2).sum() < 12:
        raise ValueError("empty or invalid Living Pen render")
    with path.open("xb") as f:
        f.write(raw)
    return dict(artifact=path.name,artifact_sha256=digest(raw),width=256,height=256)


def plan_points(points):
    from .description_plan import compile_plan
    return compile_plan(256,256,{},[dict(points=points,width=4,rgb=[133,32,62])])


def graph(values):
    lo,hi=min(values),max(values)
    if not hi>lo:
        raise ValueError("constant channel")
    return [[.10+.80*i/(len(values)-1),.83-.66*(x-lo)/(hi-lo)] for i,x in enumerate(values)]


def binary(name):
    command=shutil.which(name)
    if not command:
        raise FileNotFoundError(name+" not found")
    return str(Path(command).resolve())


def command(args, root, seconds=30):
    return subprocess.run(args,cwd=root,env=language_workers._environment(),
                          check=True,capture_output=True,timeout=seconds).stdout


def c_curve(name, root):
    cc=binary("gcc" if name=="C" else "g++")
    ext="c" if name=="C" else "cpp"
    src=root/f"geometry.{ext}"
    out=root/("curve.exe" if os.name=="nt" else "curve")
    # Original fixed oracle shared with the WASM worker; no executable text
    # from CLI input, reports, or profiles.
    driver=r'''
#include <stdio.h>
int main(void) {
  const int n=16;
  putchar('[');
  for(int i=0; i<=n; i++) {
    if(i) putchar(',');
    printf("[%d,%d]",curve(1,2,8,9,i,n),curve(8,0,0,8,i,n));
  }
  puts("]"); return 0;
}
'''
    src.write_text(compiled_curve.SOURCE+driver,encoding="ascii")
    command([cc,"-std=c99" if name=="C" else "-std=c++17","-O2","-Wall",str(src),"-o",str(out)],root)
    raw=command([str(out)],root)
    if len(raw)>16384:
        raise ValueError("oversized compiler output")
    points=compiled_curve.validate(json.loads(raw),16)
    version=command([cc,"--version"],root).decode("utf8").splitlines()[0][:120]
    return points,dict(executed=name,backend="host-compiler",version=version,native=True,fallback=False)


def global_version(key, profiles_root, temporary):
    """Qualify exact tested optional profiles, not package names alone."""
    profile=Path(profiles_root).resolve()/global_drawing.PROFILES[key][0]
    if key in ("wenyan","paper"):
        name,version=("@wenyan/core","0.3.4") if key=="wenyan" else ("paper","0.12.18")
        info=json.loads((profile/"node_modules"/name/"package.json").read_text(encoding="utf-8"))
        if (info.get("name"),info.get("version"))!=(name,version):
            raise ValueError("optional Node profile version differs from tested " + name + " " + version)
        return version
    if key=="lua":
        exe=profile/("Scripts/python.exe" if os.name=="nt" else "bin/python")
        if not exe.is_file():
            raise FileNotFoundError("Lua profile interpreter not found")
        src="from importlib.metadata import version; from lupa import lua54; print(version('lupa')); print(lua54.LUA_VERSION)"
        version=command([str(exe),"-I","-c",src],temporary).decode().splitlines()
        if version!=["2.6","(5, 4)"]:
            raise ValueError("Lua qualification requires Lupa 2.6 and its Lua 5.4 VM")
        return "Lua 5.4 via Lupa 2.6"
    return None


def plan_strokes(strokes, ink=False):
    from .description_plan import compile_plan
    palette=([38,34,40],) if ink else ([133,32,62],[28,64,110],[46,94,52],[150,92,20])
    return compile_plan(256,256,{},[dict(points=s,width=2 if ink else 3,rgb=palette[i%len(palette)]) for i,s in enumerate(strokes)])


def run_png(name, root, *, profiles_root, nadesiko_dir, tonyu_dir, extension_profiles):
    if name in DEC7_STROKES:
        strokes,meta=DEC7_STROKES[name](name,root,extension_profiles)
        return plan_strokes(strokes),meta
    if name in DEC6_STROKES:
        strokes,meta=DEC6_STROKES[name](name,root,extension_profiles)
        return plan_strokes(strokes),meta
    if name in DEC5_STROKES:
        strokes,meta=DEC5_STROKES[name](name,root,extension_profiles)
        return plan_strokes(strokes),meta
    if name in workforce_dec4_batch6.NAMES:
        strokes,meta=workforce_dec4_batch6.strokes(name,root,extension_profiles)
        return plan_strokes(strokes,ink=name=="Shan Shui"),meta
    if name == "Ezhil" and sys.platform.startswith("linux"):
        strokes,meta=workforce_dec5_ezhil.geometry(name,root,extension_profiles)
        return plan_strokes(strokes),meta
    if name in workforce_dec4_batch7.NAMES:
        strokes,meta=workforce_dec4_batch7.geometry(name,root,extension_profiles)
        return plan_strokes(strokes),meta
    if name=="CFDG":
        return workforce_dec4_vector.cfdg_plan(name,root,extension_profiles)
    if name in workforce_compiler_native.NAMES:
        compiler_profile=Path(extension_profiles)/"compiler-native" if extension_profiles else None
        points,meta=workforce_compiler_native.geometry(name,root,compiler_profile)
        return plan_points(points),meta
    if name in EXTENSION_GEOMETRY:
        points,meta=EXTENSION_GEOMETRY[name](name,root,extension_profiles)
        return plan_points(points),meta
    if name in workforce_shader_native.GEOMETRY:
        points,meta=workforce_shader_native.geometry(name,root,extension_profiles)
        return plan_points(points),meta
    if name in NATIVE_CURVES:
        raw,version=NATIVE_CURVES[name](name,root,extension_profiles)
        points=workforce_extras.verify_curve(raw)
        return plan_points(points),dict(executed=name,version=version,points=len(points),
            geometry_sha256=digest(json.dumps(points,separators=(",",":")).encode()),fallback=False)
    if name in workforce_extras.PNG_PROBES:
        points,m=workforce_extras.native_geometry(name,root,extension_profiles)
        return plan_points(points),m
    if name in ("Python","JavaScript","Ruby"):
        worker=name.lower()
        spec,m=language_workers.plan(8,worker,256)
        if m["executed"] != worker or m["fallback"]:
            raise FileNotFoundError(f"{name} did not execute natively; fallback rejected")
        evidence={k:m[k] for k in ("executed","version","fallback","geometry_sha256")}
        if name=="Python":
            evidence["version"]=sys.version.split()[0]
        return spec,evidence
    if name in GLOBAL:
        if profiles_root is None:
            raise FileNotFoundError("pass a trusted, explicitly selected --profiles-root")
        key=GLOBAL[name]
        if key=="hsp" and os.name!="nt":
            raise FileNotFoundError("the current HSP profile uses Windows executables")
        version=global_version(key,profiles_root,root)
        points,m=global_drawing.native(key,profiles_root)
        return plan_points(points),dict(m,executed=name,version=version)
    if name=="Nadesiko":
        if nadesiko_dir is None:
            raise FileNotFoundError("pass a trusted --nadesiko-dir")
        spec,m=nadesiko_worker.plan(24,256,"nadesiko",nadesiko_dir)
        if m["executed"]!="nadesiko" or m["fallback"]:
            raise FileNotFoundError("pinned Nadesiko failed or was unavailable; fallback rejected")
        return spec,{k:m[k] for k in ("executed","version","fallback","points","geometry_sha256")}
    if name in ("C","C++"):
        points,m=c_curve(name,root)
        return plan_points(points),m
    if name=="Java":
        m=language_lab.run_lesson("splash",24)
        v=subprocess.run([binary("java"),"-version"],cwd=root,env=language_workers._environment(),
                         check=True,capture_output=True,encoding="utf8",timeout=15)
        version=(v.stderr or v.stdout).splitlines()[0][:120]
        return plan_points(graph(m["values"])),dict(executed=name,version=version,
                    backend="native source-launch",channel=m["channel"],
                    curve_sha256=m["curve_sha256"],fallback=False)
    if name=="Go":
        go=binary("go")
        candidate=subprocess.run([go,"version"],cwd=root,env=language_workers._environment(),
                                 capture_output=True,timeout=10)
        if candidate.returncode or not re.match(rb"^go version go\d+\.",candidate.stdout):
            raise FileNotFoundError("the executable named go is not the Go compiler")
        m,v=go_physics.native(approved=True)
        return plan_points(graph([r["cape"] for r in m["frames"]])),dict(
                    executed=name,version=v,backend="native Go dynamics",frames=len(m["frames"]),fallback=False)
    if name=="Tonyu":
        if tonyu_dir is None:
            raise FileNotFoundError("pass a trusted --tonyu-dir")
        from .tonyu_motion_probe import native_motion
        m=native_motion(tonyu_dir,approve_execute=True)
        return plan_points(graph([r["left"] for r in m["frames"]])),dict(
                    executed=name,backend="native Tonyu compiler",frames=len(m["frames"]),
                    compiler_commit=m["compiler_commit"],fallback=False)
    raise ValueError("no PNG adapter")


def run_tool(name, root, extension_profiles):
    if name in workforce_b5_art.NAMES:
        return workforce_b5_art.tool(name,root,extension_profiles)
    scene=unified_scene.LivingPenScene(SPEC)
    if name in workforce_three_native.RENDER:
        return workforce_three_native.tool(name,root,frame_exchange.make_packet(scene,7))
    if name in EXTERNAL_RASTERS:
        packet=frame_exchange.make_packet(scene,7)
        if name in workforce_typeset.NAMES+('Asymptote',):
            profile=Path(extension_profiles)/'typeset-native' if extension_profiles else None
            raw,v=(workforce_asymptote.render(packet,root,profile) if name=='Asymptote'
                   else workforce_typeset.render(name,packet,root,profile))
        elif name=='LÖVE':
            profile=Path(extension_profiles)/'love-native' if extension_profiles else None
            raw,v=workforce_dec4_art.render_love(packet,root,profile)
        elif name=='Pyxel':
            profile=Path(extension_profiles)/'pyxel-native' if extension_profiles else None
            raw,v=workforce_dec4_art.render_pyxel(packet,root,profile)
        elif name=='Anti-Grain Geometry':
            raw,v=workforce_dec4_vector.render_agg(packet,root,extension_profiles)
        elif name=='libmypaint':
            profile=Path(extension_profiles)/'libmypaint-native' if extension_profiles else None
            raw,v=workforce_wake_mypaint.render_libmypaint(packet,root,profile)
        elif name=='TIC-80':
            profile=Path(extension_profiles)/'tic80-native' if extension_profiles else None
            raw,v=workforce_dec7_tic80.render(packet,root,profile)
        else:
            profile_name={'Excalidraw':'excalidraw-native', 'tldraw':'tldraw-native'}.get(name,'web-native')
            profile=Path(extension_profiles)/profile_name if extension_profiles else None
            raw,v=WEB_RASTERS[name](packet,root,profile)
        out=root/({'Anti-Grain Geometry':'anti-grain-geometry.png','LÖVE':'love.png'}.get(name, name.lower()+'.png'))
        out.write_bytes(raw)
        return 'verified_raster',dict(executed=name,version=v,artifact=out.name,
                    artifact_sha256=digest(raw),input_sha256=digest(frame_exchange.json_bytes(packet)),fallback=False)
    if name in workforce_extras.RENDER_TOOLS:
        svg=frame_exchange.svg_bytes(frame_exchange.make_packet(scene,7))
        if name=="Skia":
            raw,v=workforce_batch3.python_script(name,workforce_batch3.SKIA,root,extension_profiles,data=svg)
            workforce_extras.validate_raster(raw,96,96)
        else:
            raw,v=workforce_extras.render_resvg(svg,root,extension_profiles,96,96)
        out=root/(name.lower()+".png")
        out.write_bytes(raw)
        return "verified_raster",dict(executed=name,version=v,artifact=out.name,
                                     artifact_sha256=digest(raw),input_sha256=digest(svg),fallback=False)
    if name=="FFmpeg":
        exe=binary("ffmpeg")
        binary("ffprobe")
        out=root/"ffmpeg.mp4"
        stats=unified_scene.export(scene,out,approved=True)
        if stats["frames"]!=12 or out.read_bytes()[4:8]!=b"ftyp":
            raise ValueError("wrong decoded frame count or container")
        version=command([exe,"-version"],root).decode("utf8").splitlines()[0][:120]
        return "verified_mp4",dict(executed=name,version=version,frames=12,artifact=out.name,
                                   artifact_sha256=digest(out.read_bytes()),fallback=False)
    if name=="Blender":
        exe=binary("blender")
        packet=root/"blender-input.json"; out=root/"blender.blend"
        packet.write_bytes(frame_exchange.json_bytes(frame_exchange.make_packet(scene,7)))
        command([exe,"-b","--factory-startup","--disable-autoexec","--python-exit-code","1",
                 "--python",str(HERE/"workers"/"stroke-frame-blender.py"),"--",str(packet),str(out),"--approve-write"],root,60)
        verify="import bpy; a=list(bpy.context.scene.objects); assert len(a)==1 and a[0].type=='CURVE' and a[0]['living_pen_stroke_id']=='probe'"
        command([exe,"-b","--disable-autoexec",str(out),"--python-exit-code","1","--python-expr",verify],root,40)
        version=command([exe,"--version"],root).decode("utf8").splitlines()[0][:120]
        return "verified_blend",dict(executed=name,version=version,curve_objects=1,artifact=out.name,
                                     artifact_sha256=digest(out.read_bytes()),fallback=False)
    raise ValueError("no tool adapter")


def qualify(only=None, *, out, approved=False, profiles_root=None, nadesiko_dir=None, tonyu_dir=None, extension_profiles=None):
    if approved is not True:
        raise PermissionError("--approve-run and --approve-write required")
    selected=set(PROBES if only is None else only)
    if not selected or selected-set(PROBES):
        raise ValueError("only named built-in probes may run")
    target=Path(out).absolute()
    target.mkdir(mode=0o700,exist_ok=False)
    p=inventory()
    p["mode"]="executed"
    for row in p["entries"]:
        name=row["name"]
        if name not in selected:
            if name in PROBES:
                row["verification"]="not_selected"
            continue
        import tempfile
        try:
            with tempfile.TemporaryDirectory(prefix="pen-qualification-") as tmp:
                if name in TOOLS:
                    verification,evidence=run_tool(name,Path(tmp),extension_profiles)
                    with (target/evidence["artifact"]).open("xb") as f:
                        f.write((Path(tmp)/evidence["artifact"]).read_bytes())
                else:
                    spec,meta=run_png(name,Path(tmp),profiles_root=profiles_root,
                                      nadesiko_dir=nadesiko_dir,tonyu_dir=tonyu_dir,extension_profiles=extension_profiles)
                    evidence=dict(meta,**write_png(spec,target/(name.lower().replace(".","-").replace("+","p").replace("#","sharp").replace(" ","-")+".png")))
                    verification="verified_png"
            row.update(verification=verification,**evidence)
        except FileNotFoundError as exc:
            row.update(verification="unavailable",reason=str(exc)[:220])
        except (OSError,ValueError,TypeError,RuntimeError,ImportError,subprocess.SubprocessError) as exc:
            row.update(verification="failed",reason=str(exc)[:220])
    keys={x["verification"] for x in p["entries"]}
    p["summary"]={k:sum(r["verification"]==k for r in p["entries"]) for k in sorted(keys)}
    with (target/"verification.json").open("x",encoding="utf-8") as f:
        json.dump(p,f,ensure_ascii=False,indent=2)
    fields=("name","proposed_job","execution_route","verification","version","reason","artifact","artifact_sha256")
    def spreadsheet_value(value):
        v=str(value) if value is not None else ""
        return "'" + v if v.lstrip().startswith(("=","+","-","@")) else v
    with (target/"verification.csv").open("x",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(fields)
        for row in p["entries"]:
            writer.writerow([spreadsheet_value(row.get(k)) for k in fields])
    return p


def register(actions):
    p=actions.add_parser("workforce-verify",help="inventory all candidates or run fixed native integration probes")
    p.add_argument("--out",type=Path,help="unused directory for receipts and artifacts")
    p.add_argument("--only",action="append",choices=PROBES)
    p.add_argument("--profiles-root",type=Path,help="trusted installed global worker profiles")
    p.add_argument("--nadesiko-dir",type=Path)
    p.add_argument("--tonyu-dir",type=Path)
    p.add_argument("--extension-profiles",type=Path,help="trusted isolated runtime profiles for additional probes")
    p.add_argument("--approve-run",action="store_true")
    p.add_argument("--approve-write",action="store_true")
    p.add_argument("--require-all",action="store_true",help="return nonzero if a selected probe is unavailable")

    def handle(a):
        try:
            r=inventory() if not a.out and not a.approve_run else qualify(a.only,out=a.out,
               approved=a.approve_run and a.approve_write,profiles_root=a.profiles_root,
               nadesiko_dir=a.nadesiko_dir,tonyu_dir=a.tonyu_dir,extension_profiles=a.extension_profiles)
            print(json.dumps(r,ensure_ascii=False))
            if any(x["verification"]=="failed" or (a.require_all and x["verification"]=="unavailable") for x in r["entries"]):
                return 1
            return 0
        except PermissionError as e:
            print(json.dumps({"error":str(e)}));return 3
        except (OSError,TypeError,ValueError) as e:
            print(json.dumps({"error":str(e)}));return 1

    p.set_defaults(ext_func=handle)
