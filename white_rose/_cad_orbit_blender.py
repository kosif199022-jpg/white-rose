"""Bundled headless lighting and orbit, opening only the validated model."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def main(work):
    data=json.loads((work/"scene.json").read_text(encoding="ascii"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=24
    scene.cycles.use_denoising=False
    scene.cycles.sample_clamp_indirect=1.5
    scene.cycles.use_animated_seed=False
    scene.render.threads_mode="FIXED"
    scene.render.threads=3
    scene.render.resolution_x=data["width"]
    scene.render.resolution_y=data["height"]
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.world=bpy.data.worlds.new("After-hours studio")
    scene.world.use_nodes=True
    back=scene.world.node_tree.nodes["Background"]
    back.inputs[0].default_value=(.13,.17,.26,1)
    back.inputs[1].default_value=.27

    def material(name,rgb,metal,rough):
        m=bpy.data.materials.new(name)
        m.use_nodes=True
        bsdf=m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value=(*rgb,1)
        bsdf.inputs["Metallic"].default_value=metal
        bsdf.inputs["Roughness"].default_value=rough
        return m

    opts={"brass":((.57,.30,.075),.77,.28),"copper":((.58,.18,.086),.78,.30),
          "ceramic":((.036,.26,.22),.13,.26)}
    face=material(data["finish"],*opts[data["finish"]])
    slate=material("Blue-black display stone",(.021,.042,.072),.22,.49)
    ground=material("Midnight",(.018,.027,.048),.08,.76)
    bpy.ops.wm.stl_import(filepath=str(work/"medallion.stl"))
    disc=bpy.context.selected_objects[0]
    disc.data.materials.append(face)
    disc.scale=(.039,.039,.039)
    disc.rotation_euler=(math.pi/2,0,0)
    disc.location=(0,0,1.48)

    def cylinder(name,z,radius,depth,mat):
        bpy.ops.mesh.primitive_cylinder_add(vertices=80,radius=radius,depth=depth,location=(0,0,z))
        ob=bpy.context.object
        ob.name=name
        ob.data.materials.append(mat)
        bevel=ob.modifiers.new("Chamfer","BEVEL")
        bevel.width=.021
        bevel.segments=3
        ob.modifiers.new("Smooth bevel normals","WEIGHTED_NORMAL")

    cylinder("Main display plinth",.095,1.43,.19,slate)
    cylinder("Plinth shoulder",.222,1.25,.064,face)
    cylinder("Medallion saddle",.268,.82,.038,slate)
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(ground)

    def lamp(name,pos,target,color,power,size):
        d=bpy.data.lights.new(name,"AREA")
        d.energy=power
        d.color=color
        d.size=size
        o=bpy.data.objects.new(name,d)
        scene.collection.objects.link(o)
        o.location=pos
        o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()

    target=Vector((0,0,1.32))
    lamp("Silk key",(-3.6,-4.5,5.4),target,(1,.83,.60),1000,4.2)
    lamp("Slim edge",(3.0,2.8,4.25),target,(.46,.68,1),1150,2.9)
    lamp("Bounce",(3.4,-3.8,2.9),target,(1,.95,.84),180,2.65)
    d=bpy.data.cameras.new("Studio orbit lens")
    c=bpy.data.objects.new("Studio orbit camera",d)
    scene.collection.objects.link(c)
    scene.camera=c
    d.lens=54
    d.sensor_fit="HORIZONTAL"
    for i in range(data["frames"]):
        t=i/(data["frames"]-1)
        u=t*t*(3-2*t)
        a=math.radians((u-.5)*data["arc"])
        r=5.8 if data["width"]<=data["height"] else 5.8*data["width"]/data["height"]
        c.location=(r*math.sin(a),-r*math.cos(a),2.43+.24*u)
        c.rotation_euler=(target-c.location).to_track_quat("-Z","Y").to_euler()
        scene.frame_set(i+1)
        scene.render.filepath=str(work/f"cad{i+1:04d}.png")
        bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]))
