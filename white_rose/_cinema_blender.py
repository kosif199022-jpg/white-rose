"""Built-in Blender proof scene. No external asset loads or user Python."""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

def main(work):
    data=json.loads((work/"camera.json").read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine="CYCLES"
    s.cycles.device="CPU"
    s.cycles.samples=16
    s.cycles.use_denoising=False
    s.render.threads_mode="FIXED"
    s.render.threads=4
    s.render.resolution_x=216
    s.render.resolution_y=384
    s.render.resolution_percentage=100
    s.render.fps=data["fps"]
    s.frame_start,s.frame_end=1,data["frames"]
    s.render.image_settings.file_format="PNG"
    s.render.filepath=str(work/"frame")
    s.world=bpy.data.worlds.new("Midnight blue")
    s.world.use_nodes=True
    s.world.node_tree.nodes["Background"].inputs[0].default_value=(.045,.085,.17,1)
    s.world.node_tree.nodes["Background"].inputs[1].default_value=.25

    def mat(name,rgb,metal=0,em=0):
        m=bpy.data.materials.new(name)
        m.use_nodes=True
        p=m.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=(*rgb,1)
        p.inputs["Metallic"].default_value=metal
        if em:
            p.inputs["Emission Color"].default_value=(*rgb,1)
            p.inputs["Emission Strength"].default_value=em
        return m

    gold=mat("Warm bronze",(.32,.15,.045),.65)
    blue=mat("Slate",(.036,.072,.14),.15)
    flame=mat("Amber luminous core",(1,.27,.035),0,5)
    ceramic=mat("Celadon",(.065,.23,.24),.25)
    def block(name,pos,scale,m):
        bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
        o=bpy.context.object
        o.name=name; o.dimensions=scale
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        o.data.materials.append(m)
        bevel=o.modifiers.new("Soft corners","BEVEL");bevel.width=.045;bevel.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
        return o
    block("Ground",(0,0,-.13),(50,50,.24),blue)
    block("Stage",(0,0,.19),(2.6,2.3,.36),ceramic)
    block("Lamp foot",(0,0,.48),(.91,.91,.18),gold)
    block("Lamp crown",(0,0,2.12),(.97,.97,.14),gold)
    for x in (-.34,.34):
        for y in (-.34,.34): block("Lantern frame",(x,y,1.3),(.055,.055,1.7),gold)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.25,location=(0,0,1.18))
    orb=bpy.context.object;orb.name="Light core";orb.scale.z=2.3;orb.data.materials.append(flame)
    for i in range(5):
        block("Set depth marker",(-3.5+i*1.74,3.4+i*.34,.55),(1.04,.85,1.1+.38*(i%3)),ceramic)
    for x in (-2.1,2.15): block("Foreground silhouette",(x,-2,.23),(.7,.65,.54),blue)
    def light(name,loc,target,color,w):
        d=bpy.data.lights.new(name,"AREA");d.energy=w;d.color=color;d.shape="DISK";d.size=4
        o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc
        o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    light("Warm broad key",(-3,-3,5),(0,0,1),(1,.67,.44),560)
    light("Cool separation",(1,4,4),(0,0,1),(.29,.52,1),920)
    c=bpy.data.objects.new("White Rose shot camera",bpy.data.cameras.new("44mm lens"));s.collection.objects.link(c);s.camera=c;c.data.lens=data["lens_mm"]
    c.rotation_mode="QUATERNION"
    for p in data["poses"]:
        c.location=p["position"]
        c.rotation_quaternion=(Vector(p["aim"])-c.location).to_track_quat("-Z","Y")
        c.keyframe_insert("location",frame=p["frame"]);c.keyframe_insert("rotation_quaternion",frame=p["frame"])
    bpy.ops.render.render(animation=True)

if __name__=="__main__": main(Path(sys.argv[sys.argv.index("--")+1]))
