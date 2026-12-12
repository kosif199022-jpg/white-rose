import json,cv2,numpy as np,subprocess as sp
from pathlib import Path
g=json.load(open('gait.json'))
assert len(g)==24 and all(abs(x['left']+x['right'])<1e-8 for x in g)
for file,n in [('lift.dat',101),('stride.dat',101),('ruby.dat',92),('micro.json',384),('newneck.json',92)]:
 a=np.loadtxt(file) if file.endswith('.dat') else np.array(json.load(open(file)))
 assert len(a)==n and np.isfinite(a).all()
s=np.loadtxt('stride.dat')
assert np.allclose(s[0],[0,0]) and np.allclose(s[-1],[1,0]) and np.all(np.diff(s[:,0])>=0)
star=json.load(open('star.json'))
assert len(star)==72 and all(r['gap']>=0 for r in star)
assert [i for i,x in enumerate(star) if x['gap']==0][:3]==[30,42,48]
for file,count in [("flight.dat",3024),("dusk.dat",96),("bells.dat",14),("wings.dat",82)]:
 rows=np.loadtxt(file);assert len(rows)==count and np.isfinite(rows).all()
flight=np.loadtxt("flight.dat").reshape(21,144,7)
assert (flight[:,:,0]==np.arange(144)).all() and (flight[:,:,1]==np.arange(21)[:,None]).all()
p='StarParcel-V6.mp4'
cap=cv2.VideoCapture(p);deltas=[];last=None;n=0
while True:
 ok,b=cap.read()
 if not ok:break
 b=cv2.resize(b,(480,270),interpolation=cv2.INTER_AREA)
 if last is not None:deltas.append(float(cv2.absdiff(b,last).mean()))
 last=b;n+=1
assert n==528 and min(deltas)>0
data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))
v,a=data['streams'][:2]
def ends(s):return np.array([float(s['start_time']),float(s['start_time'])+float(s['duration'])])
diff=ends(a)-ends(v)
assert abs(diff).max()<.025
json.dump(dict(opencv=cv2.__version__,frames=n,minimum_adjacent_mean_abs_diff_480x270=min(deltas),stream_edge_deltas_seconds=diff.tolist(),step_events_seconds=[0,.5,1,1.5],planned_blinks_frames=[65,209,284],motion_tables_valid=True,star_contacts=[342,354,360],visual_review_required=True),open('motion-report.json','w'),indent=2)
