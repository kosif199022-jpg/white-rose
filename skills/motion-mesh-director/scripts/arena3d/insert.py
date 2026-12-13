import bpy as b
from mathutils import Vector
from math import *
s=b.context.scene;cam=s.camera
for f in list(range(85,108))+list(range(169,190)):
 s.frame_set(f)
 if f<108:
  t=(f-85)/22
  w=b.data.objects['Tide'];w.location=(5.9-1.78*t,0,-1.1+3.24*sin(pi*t));w.rotation_euler.y=.89-1.46*t
  for name in ('location','rotation_euler'):w.keyframe_insert(data_path=name,frame=f)
  target=Vector((6.67-1.38*t,0,1.16))
  cam.location=target+Vector((-3.3+3*t,-9.72,2.18-1.36*t))
 else:
  t=(f-169)/20
  target=b.data.objects['Ember'].location+Vector((-.39,0,.05))
  cam.location=target+Vector((-3.74+.86*t,-2.17-.27*t,.41))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 for name in ('location','rotation_euler'):cam.keyframe_insert(data_path=name,frame=f)
s.frame_set(49)
b.ops.wm.save_as_mainfile(filepath=b.path.abspath('//Arena-3D.blend'),compress=True)
