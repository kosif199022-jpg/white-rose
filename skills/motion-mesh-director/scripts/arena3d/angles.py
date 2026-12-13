"""Run inside Blender after opening ThreeTrials.blend."""
import bpy as b, json
from mathutils import Vector
s=b.context.scene
rig=b.data.objects['Mahmoud'];assert rig.type=='ARMATURE' and len(rig.pose.bones)==8
assert not [o for o in s.objects if o.type=='MESH' and any(n.type=='TEX_IMAGE' for m in o.data.materials for n in m.node_tree.nodes)]
cam=b.data.objects.new('Reverse',s.camera.data.copy());s.collection.objects.link(cam)
checks={'bones':len(rig.pose.bones),'meshes':sum(o.type=='MESH' for o in s.objects),'angles':[]}
s.cycles.samples=6
for f in (49,133,217):
 s.frame_set(f)
 target=Vector((.45,0,1.5 if f==49 else 2.14))
 cam.location=target+Vector((3.1,5.6,2.1))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 s.camera=cam;s.render.filepath='//reverse%d.png'%f
 b.ops.render.render(write_still=True)
 checks['angles'].append(dict(frame=f,wrist=list(rig.pose.bones['Forearm-1'].tail),camera=list(cam.location)))
for n in rig.pose.bones:
 points=[]
 for f in (1,21,37,49,76,133,217):
  s.frame_set(f);points.append(n.tail.copy())
 assert max((p-points[0]).length for p in points)>.1
print(checks)
open('geometry.json','w').write(json.dumps(checks,indent=2))
