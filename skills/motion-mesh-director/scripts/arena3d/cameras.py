"""Add a reverse view and inspection lens to the editable project."""
import bpy as b
from mathutils import Vector
s=b.context.scene
master=s.camera
for name,p,d in [('Reverse angle',(3.55,5.6,3.8),(.45,0,1.85)),('Wide stage',(0,-11,3.4),(.4,0,1.48))]:
 c=b.data.objects.new(name,master.data.copy());s.collection.objects.link(c);c.location=p;c.rotation_euler=(Vector(d)-c.location).to_track_quat('-Z','Y').to_euler()
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.shading.color_type='MATERIAL'
  area.spaces.active.overlay.show_overlays=False
s.frame_set(49)
b.ops.wm.save_as_mainfile(filepath=b.path.abspath('//Trials-Editable.blend'),compress=True)
