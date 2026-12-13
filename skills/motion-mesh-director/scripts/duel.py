"""Three trials. Coordinates in 1024 by 512 artwork units, frames zero based."""
from pathlib import Path
import ctypes as ct,subprocess as sp,sys,tempfile,wave,json
from math import sin,cos,exp,pi
import cv2 as cv,numpy as np
from scipy.signal import butter,sosfilt
from review_tools import flash_rate,video_luma,seek_gate
from chain_kit import fabrik
cv.setNumThreads(1)
W,H=1280,640
# plate, duration, focus, initial and final lens
EDL=[(3,32,520,220,1.04,1.31),(0,16,789,174,1.73,2.06),(0,44,542,248,1.17,1.04),
 (4,32,492,266,1.22,1.04),(1,48,520,228,1.08,1.17),
 (2,18,770,205,1.76,2.12),(2,46,508,245,1.22,1.04),(5,52,507,160,1.32,1.04)]
cuts=np.cumsum([0]+[a[1] for a in EDL]).tolist()
hits=[66,146,218]
def S(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def shot(n):
 if not 0<=n<cuts[-1]:raise ValueError(n)
 i=int(np.searchsorted(cuts,n,side='right'))-1
 return i,(n-cuts[i])/(EDL[i][1]-1)
def sheets(paths):
 frames=[]
 for p in paths:
  a=cv.imread(str(p))
  if a is None or abs(a.shape[0]/a.shape[1]-1.5)>.02:raise ValueError('need two 2:3 triptychs')
  for part in np.split(cv.resize(a,(1024,1536)),3):
   frames.append(np.ascontiguousarray(part[4:-4]))
 return frames
def score(path):
 R=48000;t=np.arange(cuts[-1]*2000)/R
 rng=np.random.default_rng(31)
 def noise(a,b):return sosfilt(butter(2,[a,b],fs=R,btype='band',output='sos'),rng.normal(size=len(t)))
 wind=noise(150,2800);bass=noise(35,175);sea=noise(650,7800)
 mix=.09*bass+.023*wind+.08*sea*np.exp(-((t-5.15)/1.12)**4)
 for i in range(24):
  d=np.maximum(0,t-i*.5)
  f=[73.416,58.27,87.307,65.406,73.416,98][i//4]
  mix+=.17*np.sin(2*pi*(49*d-2*np.exp(-22*d)))*np.exp(-10*d)*(d>0)
  for m in [1,1.5,2,2.995,4*2**((4 if i>=20 else 3)/12)]:
   mix+=.062*np.sin(2*pi*f*m*d+.09*np.sin(24*d))*(1-np.exp(-35*d))*np.exp(-d*(1.3 if i>=19 else 4))
 for i,h in enumerate(hits):
  d=t-h/24;u=np.maximum(d,0)
  mix+=.53*wind*np.exp(-((d+.12)/.13)**2)
  mix+=(d>=0)*np.exp(-4*u)*(.85*bass+.4*sea+.49*np.sin(2*pi*(43*u-4*np.exp(-21*u))))
  mix+=.11*np.sin(2*pi*(490+i*96)*u)*np.exp(-3*u)
 for start,f in [(1.28,86),(3.85,290),(7.13,69)]:
  d=t-start;env=np.exp(-((d-.4)/.32)**2)
  phase=2*pi*(f*d-.21*f*d*d+(.14 if f<100 else 1)*np.sin(11*d))
  mix+=env*(.28*bass+sum(.038*np.sin(phase*k+.36*wind) for k in range(1,9)))
 fade=np.clip((12-t)*1.6,0,1)*np.clip(t*23,0,1)
 a=np.stack([mix+.04*wind,mix+.04*np.roll(wind,571)],1)
 with wave.open(str(path),'wb') as w:
  w.setparams((2,2,R,0,'NONE',''));w.writeframes((np.tanh(a*1.6)*fade[:,None]*26300).astype('<i2').tobytes())
def renderer(plates,draw):
 y,x=np.mgrid[0:512:97j,0:1024:193j]
 def G(a,b,r,s):return np.exp(-((x-a)/r)**2-((y-b)/s)**2)
 def frame(n):
  i,u=shot(n);k,_,cx,cy,z0,z1=EDL[i];t=n/24
  dx=x*0;dy=y*0
  depth=.09*G(235,241,223,248)+.08*G(835,203,214,230)
  wavelet=np.sin(x*.032+14*t+y*.007)
  d=(n-hits[k])/24 if k<3 else 10
  strike=S((d+.38)/.32)-.72*S((d-.07)/.68)
  recoil=S(d/.17)-.56*S((d-.18)/.68)
  if k<3:
   a,b=[(511,259),(452,214),(521,227)][k]
   reach=-47+81*strike
   # IK proxy drives the elbow while the fist and shoulder share forward travel
   arm,_=fabrik([[a-260,b+39],[a-133,b+48],[a,b]],[a+min(-3,reach-32),b-13*strike])
   dx+=reach*G(a-40,b,135,100)+(strike*44-20)*G(207,228,184,216)
   dy+=(arm[1,1]-b-48)*.56*G(a-133,b,113,80)+(-17*strike+7*sin(6*t))*G(225,224,160,180)
   dy+=wavelet*11*G(60,115,141,88)
   lunge=sin(pi*u) if i in (1,5) else 1-S((d+.04)/.42)
   foe=G(824,198,211,192)
   dx+=(-61*lunge+48*recoil)*foe
   dy+=((48 if k==1 else -25)*lunge-37*recoil)*foe
   if k==0:dy+=35*sin(8*t)*G(804,308,94,64)
   if k==1:dy+=24*wavelet*G(495,455,600,72)+33*sin(7*t)*G(827,332,100,106)
   if k==2:
    dx-=52*lunge*G(650,355,93,96);dy+=31*sin(8*t)*G(909,287,97,90)
  elif k==3:
   a,b=212,220;dx+=65*u*u*G(a,b,140,142);dy-=20*u*G(a,b,136,149)
   dy+=9*wavelet*G(935,240,180,103)
  elif k==4:
   dy+=(128*S((u-.15)/.65)-64)*G(732,84,300,209)+19*wavelet*G(549,370,662,112)
   dx+=(87*u-43)*G(239,355,214,150);dy+=15*wavelet*G(90,240,122,100)
  else:
   dy+=14*wavelet*G(78,319,142,111)+6*sin(4*t)*G(468,181,146,211)
   dy+=8*sin(3*t)*G(772,157,152,174)
  z=z0+(z1-z0)*S(u)
  shake=exp(-max(0,d)*7)*(d>=0)
  X=(x+dx-cx)*z+cx+14*shake*sin(91*d)
  Y=(y+dy-cy)*z+cy+11*shake*cos(85*d)
  Z=1-depth
  V=np.ascontiguousarray(np.stack([(512+(X-512)/Z)*1.25,(256+(Y-256)/Z)*1.25,Z],2),np.float32)
  im=np.zeros((H,W,3),np.uint8);p=plates[k]
  draw(p.ctypes.data,im.ctypes.data,V.ctypes.data,p.shape[1],p.shape[0],W,H,193,97)
  def anchor(ax,ay):return V[round(ay*96/512),round(ax*192/1024),:2].astype(float)
  fx=np.zeros_like(im);rng=np.random.default_rng(363+i)
  blue=k in (1,4);color=(255,245,160) if blue else (45,166,255)
  for j in range(150 if blue else 75):
   xx,yy,s=rng.random(3);q=s*1.4+.35
   px=int((xx*W+t*q*(-237 if blue else 87))%W);py=int((yy*H-114*t*q+21*sin(t*5+j))%H)
   cv.line(fx,(px,py),(px-int(q*6),py+int(q*4)),color,1+int(s**7*3),cv.LINE_AA)
  if k<3 and i not in (1,5):
   start=anchor(a,b);end=anchor(*[(752,229),(622,142),(694,202)][k])
   o=start+(end-start)*S((d+.31)/.31)
   if -.36<d<.27:
    for j in range(4):
     r=np.linspace(0,1,60)
     arc=start+(o-start)*r[:,None]
     arc[:,1]+=np.sin(pi*r)*(14+j*7)*np.sin(r*12+j*1.6+32*t)
     cv.polylines(fx,[arc.astype(np.int32)],False,(163,247,255),2,cv.LINE_AA)
   if 0<=d<.83:
    r=int(415*(1-exp(-3*d)))
    cv.ellipse(fx,tuple(o.astype(int)),(int(.49*r),r),-19,0,360,color,max(1,int(8-12*d)),cv.LINE_AA)
    for j in range(145):
     theta,s=rng.uniform(0,2*pi),rng.uniform(200,1200)
     vel=np.array([cos(theta),sin(theta)])*s
     loc=o+vel*d+[0,415*d*d]
     cv.line(fx,tuple(loc.astype(int)),tuple((loc+vel*.023).astype(int)),color,2,cv.LINE_AA)
   cv.circle(fx,tuple(o.astype(int)),int(6+51*exp(-(d/.09)**2)),(205,255,255),-1)
  if k==3:
   o=anchor(a,b)
   for j in range(8):
    angle=(t*310+j*45)%360
    cv.ellipse(fx,tuple(o.astype(int)),(int(170-60*u),int(142-55*u)),angle,0,31,color,3,cv.LINE_AA)
  small=cv.resize(fx,(320,160),interpolation=cv.INTER_AREA)
  glow=cv.GaussianBlur(small,(0,0),3)
  cv.addWeighted(im,1,cv.resize(glow,(W,H)),2.2,0,dst=im)
  cv.addWeighted(im,1,fx,.84,0,dst=im)
  gain=min(1,(n+1)/6,(288-n)/13)
  return cv.convertScaleAbs(im,alpha=gain,beta=63*exp(-(d/.079)**2))
 return frame
def main(first,second,out):
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp);lib=root/'mesh.so'
  sp.run(['g++','-O3','-std=c++17','-shared','-fPIC',str(Path(__file__).with_name('mesh.cpp')),'-o',str(lib)],check=True)
  draw=ct.CDLL(str(lib)).draw;draw.argtypes=[ct.c_void_p]*3+[ct.c_int]*6;draw.restype=None
  render=renderer(sheets([first,second]),draw)
  score(root/'score.wav')
  p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x640','-r','24','-i','-','-i',str(root/'score.wav'),'-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-af','loudnorm=I=-16:TP=-2.5:LRA=7,aresample=48000','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',out],stdin=sp.PIPE)
  for n in range(cuts[-1]):p.stdin.write(render(n).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('encode')
  report={'seek':seek_gate(render,hits+cuts[1:-1]),'flash':flash_rate(*video_luma(out)),'hits':hits,'cuts':cuts,'method':'2.5D projected textured mesh'}
  Path(out+'.json').write_text(json.dumps(report,indent=2))
  if not all(report[k]['passed'] for k in ('flash','seek')):raise ValueError(report)
if __name__=='__main__':main(*sys.argv[1:])
