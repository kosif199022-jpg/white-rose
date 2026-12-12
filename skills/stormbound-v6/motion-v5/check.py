import hashlib,json,subprocess as sp,sys
from pathlib import Path
def check(path,frames,fps,expected=None):
 p=Path(path)
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 if expected and h!=expected:raise ValueError('SHA-256 mismatch')
 data=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(p)]))
 v,a=[next(s for s in data['streams'] if s['codec_type']==k) for k in ('video','audio')]
 from fractions import Fraction
 if (v['width'],v['height'],int(v['nb_read_frames']),Fraction(v['avg_frame_rate']))!=(1920,1080,frames,fps):raise ValueError('video format')
 if max(abs(float(a[k])-float(v[k])) for k in ('start_time','duration'))>.025:raise ValueError('A/V edges')
 sp.run(['ffmpeg','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True)
 print(json.dumps(dict(name=p.name,frames=frames,fps=fps,sha256=h,audio=a['codec_name'],duration=v['duration'])))
if __name__=='__main__':
 if len(sys.argv)==1:check('references/Stormbound-V6.mp4',420,48,json.load(open('references/V6-QA.json'))['red_rose']['sha256'])
 else:check(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
