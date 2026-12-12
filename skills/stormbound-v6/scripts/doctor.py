"""Read-only dependency and asset check. Does not install or execute a renderer."""
import importlib,platform,shutil,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
print(platform.platform(),sys.version.split()[0])
tools={n:shutil.which(n) for n in ['ffmpeg','ffprobe','g++','c++','sh','ruby','cnako3','node']}
for n,p in tools.items():print(n,p or 'missing')
modules={}
for name in ('numpy','PIL','scipy','cv2'):
 try:modules[name]=importlib.import_module(name).__version__
 except Exception as err:modules[name]=None;print(name,str(err))
print(modules)
for route,commands,libs,paths in [
 ('master-check',['ffmpeg','ffprobe'],[],['references/Stormbound-V6.mp4','references/V6-QA.json']),
 ('forest',['ffmpeg','g++'],['numpy','PIL','scipy'],['example/a.png','example/b.png','example/st.json','scripts/mesh.cpp']),
 ('roar-rebuild',['sh','ffmpeg','ffprobe','c++'],['numpy','cv2'],['references/Stormbound-V6.mp4','references/V6-QA.json']+['references/Roar/'+p for p in ['render.sh','raster.cpp','movie6.py','shot.dat','rain.npz','neck.json','tonyu.json','grade.cube']])]:
 missing=[c for c in commands if not tools[c]]+[m for m in libs if not modules[m]]+[p for p in paths if not (root/p).is_file()]
 if route=='roar-rebuild' and len(list((root/'references/Roar/generated_images').glob('*.png')))!=2:missing.append('two PNG textures')
 print(route,missing or 'dependencies detected; run a real test')
print('free GiB',round(shutil.disk_usage(root).free/2**30,2))
