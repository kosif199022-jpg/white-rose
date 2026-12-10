"""Build a fixed OpenSCAD mesh and render its studio orbit in Blender."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import tempfile

from .local_edit import run_tool
from .native_cad import TEMPLATE

FINISHES={"brass","copper","ceramic"}


def _settings(spec,width,height,frames):
    if not isinstance(spec,dict) or set(spec)!={"petals","finish","arc_deg"}:
        raise ValueError("CAD orbit needs petals, finish and arc_deg")
    petals,finish,arc=spec["petals"],spec["finish"],spec["arc_deg"]
    if (type(petals) is not int or (petals!=0 and not 4<=petals<=14) or
            not isinstance(finish,str) or finish not in FINISHES or
            type(arc) is not int or not 24<=arc<=84):
        raise ValueError("CAD orbit needs a valid petal count, fixed finish and 24–84 degree arc")
    if width>480 or height>720 or not 12<=frames<=72 or width*height*frames>14_000_000:
        raise ValueError("CAD orbit exceeds the native preview budget")
    return petals,finish,arc


def _mesh_info(path):
    with path.open("rb") as f:
        data=f.read(400_085)
    if not 84<=len(data)<=400_084:
        raise ValueError("CAD orbit mesh exceeds its STL byte budget")
    count=struct.unpack_from("<I",data,80)[0]
    if not 50<=count<=8000 or len(data)!=84+50*count:
        raise ValueError("CAD orbit needs a complete bounded binary STL")
    low=[float("inf")]*3
    high=[-float("inf")]*3
    volume6=0.
    for rec in struct.iter_unpack("<12fH",memoryview(data)[84:]):
        if not all(math.isfinite(x) for x in rec[:12]):
            raise ValueError("CAD orbit mesh has nonfinite coordinates")
        a,b,c=rec[3:6],rec[6:9],rec[9:12]
        for p in (a,b,c):
            for k,v in enumerate(p):
                low[k]=min(low[k],v)
                high[k]=max(high[k],v)
        cross=(b[1]*c[2]-b[2]*c[1],b[2]*c[0]-b[0]*c[2],b[0]*c[1]-b[1]*c[0])
        volume6+=sum(x*y for x,y in zip(a,cross))
    volume=abs(volume6)/6
    if (min(low[:2]) < -30.01 or max(high[:2]) > 30.01 or
            any(not 58<=b-a<=60.02 for a,b in zip(low[:2],high[:2])) or
            abs(low[2])>.001 or abs(high[2]-3)>.001 or not 4300<=volume<=8600):
        raise ValueError("CAD orbit model dimensions or volume failed validation")
    return {"triangles":count,"bounds":[low,high],"volume":round(volume,5),
            "sha256":hashlib.sha256(data).hexdigest()}


def _build_mesh(openscad,folder,petals):
    model=folder/"medallion.scad"
    shutil.copyfile(TEMPLATE,model)
    mesh=folder/"medallion.stl"
    run_tool(openscad,["--export-format","binstl","-o",str(mesh),
                       "-D","flat=false","-D",f"petals={petals}",str(model)],cwd=str(folder),timeout=25)
    return _mesh_info(mesh)


def render(spec,dest,*,width,height,frames,fps,ff):
    petals,finish,arc=_settings(spec,width,height,frames)
    cad,blender=(shutil.which(name) for name in ("openscad","blender"))
    if not cad or not blender:
        raise ValueError("CAD orbit needs local OpenSCAD and Blender")
    version=run_tool(blender,["--version"],stdout=True,timeout=12).decode().splitlines()[0]
    if not version.startswith(("Blender 4.","Blender 5.")):
        raise ValueError("CAD orbit needs Blender 4 or 5")
    with tempfile.TemporaryDirectory(prefix="cad-orbit-",dir=Path(dest).parent) as temp:
        work=Path(temp)
        mesh=_build_mesh(cad,work,petals)
        size=width,height
        (work/"scene.json").write_text(json.dumps({"width":size[0],"height":size[1],"frames":frames,
                                                   "finish":finish,"arc":arc}),encoding="ascii")
        worker=Path(__file__).with_name("_cad_orbit_blender.py")
        run_tool(blender,["-b","--factory-startup","--disable-autoexec","-t","3","--python-exit-code","9",
                          "--python",str(worker),"--",temp],cwd=temp,timeout=330)
        expected=[work/f"cad{i:04d}.png" for i in range(1,frames+1)]
        if not all(f.is_file() and f.stat().st_size>100 for f in expected):
            raise ValueError("CAD orbit render did not return every frame")
        hashes={hashlib.sha256(f.read_bytes()).digest() for f in expected}
        if len(hashes)<max(3,frames//2):
            raise ValueError("CAD orbit output does not show a changing viewpoint")
        run_tool(ff,["-v","error","-nostdin","-filter_threads","2","-framerate",str(fps),"-start_number","1",
                     "-i",str(work/"cad%04d.png"),"-frames:v",str(frames),
                     "-vf","nlmeans=s=2.2:p=5:r=9","-c:v","libx264","-threads","2",
                     "-pix_fmt","yuv420p","-crf","17","-an",str(dest)],timeout=45)
    return {"geometry":"OpenSCAD binary STL","renderer":version,"mesh":mesh,"finish":finish,
            "arc_degrees":arc,"frames":frames,"distinct_rendered_frames":len(hashes)}
