from unittest.mock import patch
from white_rose import studio_ready as p
from white_rose.max_job import prepare
job={'scene':'balcony.max','sequence':'preview.png','width':720,'height':1280,'fps':24,'start_frame':18,'end_frame':18}
r=prepare(job)
assert r['frame_count_target']==1 and r['type'].endswith('not_executed')
assert r['argv_preview']==["3dsmaxcmd.exe","-outputName:render/preview.png","-w:720","-h:1280","-frames:18-18","balcony.max"]
for n in ("../project.max","CON.max","https://bad.max","example.max --yes"):
 try:prepare(job|{"scene":n})
 except ValueError: pass
 else: raise AssertionError(n)
with patch.object(p.platform,"system",return_value="Linux"):
 a=p.prepare("بأقصى قوة 3ds Max بدل Blender","auto")
 assert "render-max" in a["intent"] and "render-3d" not in a["intent"]
 assert next(x["state"] for x in a["required_tools"] if x["id"]=="3dsmax")=="requires_compatible_windows_host"
 b=p.prepare("رندر 3ds Max على Autodesk APS","pro")
 assert "render-max-aps" in b["intent"] and "render-max" not in b["intent"]
 assert "3dsmax-aps" in b["missing_or_unverified"]
 c=p.prepare("3ds Max بدل Blender","mobile")
 assert "render-max" in c["laptop_or_cloud_needed"]
print("Max route, native host guard and APS planning checks passed")
