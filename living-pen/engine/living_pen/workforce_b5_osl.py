"""Execute a fixed, compiled OSL shader in Blender Cycles and validate pixels."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

from .language_workers import _environment
from .workforce_shader_native import verify_curve

GEOMETRY = ("OSL",)
BLENDER_VERSION = "4.3.2"
PROFILE_COMPONENT = "blender-4.3.2-linux-x64"

OSL = """
shader living_pen_osl(float sample_index=0, output color coordinates=0)
{
    float t = sample_index / 16.0;
    vector a = mix(vector(.10,.12,0), vector(.30,.78,0),t);
    vector b = mix(vector(.30,.78,0), vector(.73,.68,0),t);
    vector c = mix(vector(.73,.68,0), vector(.90,.12,0),t);
    vector q = mix(mix(a,b,t),mix(b,c,t),t);
    coordinates = color(q[0],q[1],0.75);
}
"""

RUN = """
import bpy
import json
from pathlib import Path
from mathutils import Vector
if not bpy.app.build_options.cycles_osl:
    raise RuntimeError("must use an OSL-enabled Blender build")

root=Path.cwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.shading_system=True
scene.cycles.samples=4
scene.cycles.use_adaptive_sampling=False
scene.cycles.use_denoising=False
scene.render.resolution_x=17
scene.render.resolution_y=4
scene.cycles.pixel_filter_type="BOX"
scene.cycles.filter_width=0.01
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="OPEN_EXR"
scene.render.image_settings.color_mode="RGB"
scene.render.image_settings.color_depth="32"
scene.render.filepath=str(root/"geometry.exr")
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new("Probe world")
scene.world.color=(0,0,0)
camera=bpy.data.objects.new("Probe camera",bpy.data.cameras.new("Orthographic"))
scene.collection.objects.link(camera)
scene.camera=camera
camera.data.type="ORTHO"
camera.data.ortho_scale=17
camera.location=(0,0,4)
camera.rotation_euler=(Vector((0,0,0))-camera.location).to_track_quat("-Z","Y").to_euler()

for i in range(17):
    bpy.ops.mesh.primitive_plane_add(size=1,location=(i-8,0,0))
    obj=bpy.context.object
    obj.scale.y=5
    mat=bpy.data.materials.new(f"Sample {i}")
    mat.use_nodes=True
    obj.data.materials.append(mat)
    g=mat.node_tree
    g.nodes.clear()
    script=g.nodes.new("ShaderNodeScript")
    script.mode="EXTERNAL"
    script.filepath=str(root/"curve.osl")
    if not script.inputs.get("sample_index") or not script.outputs.get("coordinates"):
        bpy.context.view_layer.objects.active = obj
        with bpy.context.temp_override(node=script):
            bpy.ops.node.shader_script_update()
    if not script.inputs.get("sample_index") or not script.outputs.get("coordinates"):
        raise RuntimeError("OSL compiler failed to expose shader sockets")
    script.inputs["sample_index"].default_value=float(i)
    emission=g.nodes.new("ShaderNodeEmission")
    out=g.nodes.new("ShaderNodeOutputMaterial")
    g.links.new(script.outputs["coordinates"], emission.inputs["Color"])
    g.links.new(emission.outputs["Emission"],out.inputs["Surface"])
bpy.ops.render.render(write_still=True)
exr=bpy.data.images.load(str(root/"geometry.exr"),check_existing=False)
if tuple(exr.size)!=(17,4):
    raise RuntimeError("unexpected OSL readback size")
rgba=list(exr.pixels[:])
(root/"coords.json").write_text(json.dumps([rgba[i:i+3] for i in range(68,136,4)],allow_nan=False))
"""


def geometry(name, root, profiles):
    if name not in GEOMETRY:
        raise ValueError("unknown fixed OSL shader")
    if profiles is None:
        raise FileNotFoundError("trusted OSL profile required")
    compiler=Path(profiles).resolve()/"osl-native"/PROFILE_COMPONENT/"blender"
    if not compiler.is_file() or not os.access(compiler,os.X_OK):
        raise FileNotFoundError("OSL-enabled Blender not installed in the isolated shader profile")
    root=Path(root).resolve()
    common=dict(cwd=root,env=dict(_environment(),HOME=str(root),XDG_CACHE_HOME=str(root/"cache")),
                check=True,capture_output=True,timeout=75)
    version=subprocess.run([str(compiler),"--version"],**common).stdout.decode("utf8").splitlines()[0]
    if version != f"Blender {BLENDER_VERSION}":
        raise ValueError(f"expected Blender {BLENDER_VERSION} with Cycles OSL")
    source=root/"curve.osl"
    source.write_text(OSL,encoding="ascii")
    worker=root/"render_osl.py"
    worker.write_text(RUN,encoding="utf8")
    subprocess.run([str(compiler),"-b","--factory-startup","--disable-autoexec","-t","1",
                    "--python-exit-code","1","--python",str(worker)],**common)
    raw=(root/"coords.json").read_bytes()
    if len(raw)>8192:
        raise ValueError("oversized OSL readback")
    values=json.loads(raw)
    if not isinstance(values,list) or any(not isinstance(p,list) or len(p)!=3 or
                                          abs(p[2]-0.75)>0.001 for p in values):
        raise ValueError("OSL emission marker was not rendered correctly")
    points=verify_curve([[x*100,y*100] for x,y,_ in values])
    return points,dict(executed=name,version=f"Blender {BLENDER_VERSION} Cycles OSL",
        backend="Cycles OSL CPU",points=len(points),fallback=False,
        shader_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        geometry_sha256=hashlib.sha256(json.dumps(points,separators=(",",":")).encode()).hexdigest(),
        readback_sha256=hashlib.sha256(raw).hexdigest())
