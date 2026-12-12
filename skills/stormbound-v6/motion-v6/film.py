"""Run from skill root. Source artwork is in ."""
import numpy as np,ctypes as ct,subprocess as sp,random,wave,json
from math import *
from PIL import Image,ImageDraw
from scipy.signal import butter,sosfilt
from pathlib import Path
import tempfile,rig,os,fx
tmp=tempfile.TemporaryDirectory();base=Path(tmp.name)
sp.run(['g++','-O3','-std=c++17','-shared','-fPIC','mesh.cpp','-o',str(base/'mesh.so')],check=True)
draw=ct.CDLL(str(base/'mesh.so')).draw;draw.argtypes=[ct.c_void_p]*3+[ct.c_int]*6;draw.restype=None
W,H=1920,1080
fps=24;cuts=[0,48,96,132,204,240,312,432,528]
imgs=[]
for name,split in [('a',[0,536,1080,1619]),('b',[0,539,1079,1619])]:
 im=Image.open(''+name+'.png').convert('RGB')
 for a,b in zip(split,split[1:]):imgs.append(np.ascontiguousarray(im.crop((0,a+3,971,b-3)).resize((960,540))))
# depth anchors and camera tracks in normalized coordinates
poses=[(.25,.46,.14,.5),(.43,.46,.32,.6),(.5,.55,.43,.5),(.5,.5,.25,.42),(.36,.46,.28,.54),(.2,.52,.19,.5)]
y,x=np.mgrid[0:1:109j,0:1:193j]
def patch(X,Y,w,h):return np.exp(-((x-X)/w)**2-((y-Y)/h)**2)
def ease(t):return (1-cos(pi*max(0,min(1,t))))*.5
def glow(c):
 yy,xx=np.mgrid[-1:1:201j,-1:1:201j];g=Image.new('RGBA',(201,201),c);g.putalpha(Image.fromarray(np.uint8(210*np.exp(-5*(xx*xx+yy*yy)))));return g
gold=glow('#ffac2e');hot=glow('#fff9ce')
random.seed(8)
rain=[(random.random(),random.random(),random.random()) for i in range(470)]
paths=[np.array(l['points'])/[480,270] for arr in json.load(open('st.json')).values() for l in arr]
def light(g,X,Y,r,ratio=1):
 w,h=max(1,int(r)),max(1,int(r*ratio));m=g.resize((w,h),Image.Resampling.BILINEAR);im.paste(m,(int(X-w/2),int(Y-h/2)),m)
def jewel(X,Y,R,t,turn=None):
 light(gold,X,Y,7*R);light(hot,X,Y,4*R,.06)
 ang=t*3 if turn is None else turn;verts=[]
 for j in range(16):
  a=j*pi/8+(.3*sin(t*4) if turn is None else .14*turn);r=.43 if j%2 else (1 if j%4==0 else .76)
  verts.append((r*cos(a),r*sin(a),0))
 verts.extend([(0,0,.33),(0,0,-.33)])
 vs=[(X+R*(a*cos(ang)+c*sin(ang)),Y+R*b,c*cos(ang)-a*sin(ang)) for a,b,c in verts]
 faces=[(i,(i+1)%16,k) for k in (16,17) for i in range(16)]
 for f in sorted(faces,key=lambda f:sum(vs[i][2] for i in f)):
  l=.5+.5*cos(f[0]*2.7+ang*2)
  d.polygon([vs[i][:2] for i in f],(255,int(126+129*l),int(20+176*l)),outline='#ffe2a0')
 light(hot,X,Y,R*.65)
p=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(base/'v.mp4')],stdin=sp.PIPE)
imgs[0]=np.array(Image.open('forest.png').convert('RGB').resize((960,540)))
imgs.append(np.array(Image.open('palm.png').convert('RGB')))
poses.append((.24,.4,.22,.35))
imgs.append(np.array(Image.open('home.png').convert('RGB')))
poses.append((.16,.42,.28,.45))
motion=json.load(open('star.json'))
for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
 dep=patch(*poses[k])
 for n in range(a,b):
  t=n/24;u=(n-a)/(b-a-1);q=ease(u)
  if os.getenv('TEST') and n not in [1,13,22,340,380,385,390,398,410,425,432,439,459,480,510]:continue
  z=1-.115*dep-.025*y
  zoom=[1.025,1.1,1.08,1.24,1.19,1.17,1.038,1.06][k] +[.024,.11,.21,-.155,-.10,-.095,.066,0][k]*q
  dx=(q-.5)*[.015,-.055,.018,.04,-.045,.064,.01,0][k]
  if k==7:zoom,dx,sun=fx.dusk[n-a]
  dy=(.002 if k==0 else .014)*sin(t*3)*dep
  if k==4:dy+=.017*q*patch(.48,.66,.11,.05)-.012*q*patch(.4,.19,.14,.06)
  if k==1:dy+=.009*sin(t*4)*patch(.52,.8,.2,.2)
  if k==0:dy+=.007*np.sin(180*y+20*t+9*x)*np.clip((y-.7)*3,0,1)
  Z=z+.08*dep
  mx,my,mz=rig.facial(k,min(1,(n-a)/71) if k==6 else u,x,y)
  
  if k==6 and n>=384:
   release=ease((n-384)/26)
   hand=patch(.704,.62,.218,.19)
   fingers=patch(.811,.555,.075,.099)
   my+=.055*release*fingers-.039*release*hand
   mx+=.027*release*fingers
   my-=.025*release*patch(.24,.31,.19,.20)
   my-=.008*release*patch(.255,.304,.015,.018)
  if k==7:
   mx-=.017*q*dep
   my+=.012*sin(4*u)*dep
  dy+=my;Z+=mz
  V=np.ascontiguousarray(np.stack([W*(.5+((x-.5)*zoom+mx+dx*(1+dep*.55))/Z),H*(.5+((y-.5)*zoom+dy)/Z),Z],axis=2),dtype=np.float32)
  buf=np.zeros((H,W,3),np.uint8);texture=rig.blink(imgs[k],k,u);draw(texture.ctypes.data,buf.ctypes.data,V.ctypes.data,texture.shape[1],texture.shape[0],W,H,193,109)
  im=Image.fromarray(buf);d=ImageDraw.Draw(im,'RGBA')
  if k in (0,7):fx.pool(im,t,k)
  if k==0:rig.actor(im,t,draw)
  for j,(xx,yy,f) in enumerate(rain):
   speed=float(fx.ph['speed'][j])
   X=(xx-t*.049*(f+1))%1*W;Y=(yy+t*(.43+.256*speed))%1*H
   d.line((X,Y,X-4*f,Y+5*speed+12*f),(184,226,254,int((15+f*48)*(1-.85*ease((t-15)/6)))),1+(j%13==0))
  if k==0:
   for j in range(34):
    r=(t*1.6+rain[j][2])%1;X=rain[j][0]*W;Y=H*(.74+.26*rain[j][1])
    d.ellipse((X-65*r,Y-9*r,X+65*r,Y+9*r),(0,0,0,0),(163,221,255,int(120*(1-r))),2)
  if k==1:light(gold,1100+25*rig.lift[round(u*100)],805-150*rig.lift[round(u*100)],190+280*q,.45)
  if k==6:
   row=motion[min(71,n-a)]
   px,py=V[68,134,:2]
   gap=row['gap'];power=row['flash']
   sx,sy=px+row['drift'],py-90-gap
   light(gold,px,py,220+225*exp(-gap/120)+135*power,.24)
   light(hot,px,py-4,65+power*265,.15)
   # Mask the second bounce of light by the warm skin albedo.
   skin=np.array(im.crop((245,150,715,670)),dtype=np.float32)
   yy,xx=np.ogrid[150:670,245:715]
   fall=np.exp(-((xx-655)**2+(yy-sy)**2)/133000)*np.clip((skin[:,:,0]-skin[:,:,2])/65,0,1)
   skin+=fall[:,:,None]*np.array([46,28,8])*(.45+power)
   im.paste(Image.fromarray(np.clip(skin,0,255).astype('uint8')),(245,150))
   eyeX,eyeY=V[33,49,:2]
   light(hot,eyeX,eyeY,23+22*power)
   size=90*(1-ease((n-382)/12))
   if size>1:jewel(sx,sy,size,t,row['yaw'])
   if n>=384:im=fx.flock(im,n,px,py);d=ImageDraw.Draw(im,'RGBA')
   for i in range(52):
    age=(n-a-30)/24
    if 0<age<.85:
     vx=sin(i*17)*440;vy=145+(i*29)%350
     xx=px+vx*age;yy=py-vy*age+360*age*age
     if yy<py:d.ellipse((xx-3,yy-3,xx+3,yy+3),(255,213,103,int(230*(1-age/.85))))
  if k==2:
   light(gold,980,505,360+1400*q,.125);light(hot,980,505,100+600*q,.25)
  if k==7:
   lamp=Image.new('RGBA',(301,301),(255,171,65))
   lamp.putalpha(Image.fromarray(np.uint8(fx.ph['halo']*sun*175)))
   wx,wy=V[55,153,:2]
   light(lamp,wx,wy,580)
   im=fx.flock(im,n,0,0);d=ImageDraw.Draw(im,'RGBA')
  if 3<=k<=6:
   for j,pts in enumerate(paths):
    f=(t*.56+j*.618)%1;h=f*(len(pts)-1);m=int(h);X,Y=pts[m]*(1-h+m)+pts[min(m+1,len(pts)-1)]*(h-m)
    X=(X-.5)*W*(.1+f)+[960,1540,1330,1320][k-3];Y=(1-f)*H*.87+130*(Y-.5)
    if k==3:Y*=.62
    if k>3 and X<980:continue
    r=1+j%5;d.ellipse((X-r,Y-r,X+r,Y+r),(255,208,96,int(235*sin(f*pi))))
  if k==3:
   h=ease(u*1.42);light(gold,960,515,700-350*q,.36);jewel(960+170*sin(6*u)*h,492-286*h,6+140*h,t)
  if k==4:light(gold,1400,270,710+100*sin(6*t))
  if k==5:jewel(1250+180*q+60*sin(5*u),352-185*q+28*sin(t*5),138-63*q,t*.64)
  pulse=exp(-((t-5.5)/.17)**2)
  if pulse>.001:im=Image.blend(im,Image.new('RGB',im.size,'#fff3cf'),pulse*.96)
  if t>21.4:im=Image.blend(im,Image.new('RGB',im.size),ease((t-21.4)/.6))
  if os.getenv("TEST"):im.resize((480,270)).save(f"pre/{n:03}.jpg",quality=94)
  p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
if os.getenv("TEST"):quit()
R=48000;N=22*R;T=np.arange(N)/R;rng=np.random.default_rng(4)
def noise(lo,hi):return sosfilt(butter(2,[lo,hi],fs=R,btype='band',output='sos'),rng.normal(size=N))
wind=noise(250,7900)*.025+noise(45,155)*(.4*np.exp(-((T-1)/1.4)**2)+.16)
mix=wind+noise(180,4100)*(.19*np.exp(-((T-5.5)/.29)**2)+.1*np.exp(-((T-.56)/.13)**2))
for j in range(4):
 tau=T-j*.5
 mix+=noise(180,3900)*(.14*np.exp(-((tau-.054)/.06)**2))+.13*np.sin(2*pi*83*tau)*np.exp(-((tau-.045)/.04)**2)
for t,key in [(0,38),(2,34),(4,36),(5.5,41),(8.5,36),(10,38),(12.9,33),(14.25,38),(16,43),(18,33),(20,38)]:
 for j,v in enumerate([0,7,15 if key==38 else 16,26,31,36]):
  x=np.maximum(0,T-t-j*.14);f=440*2**((key+v-69)/12);mix+=.108*(1-np.exp(-x*9))*np.exp(-x*(.88+j*.18))*np.sin(2*pi*f*x+.12*np.sin(9*x))
for i,v in enumerate([74,77,81,86,89,93,98,101,93,89,86]):
 x=np.maximum(0,T-5.5-.143*i);mix+=.08*np.sin(2*pi*440*2**((v-69)/12)*x)*np.exp(-2.6*x)
for onset,gain in [(14.25,.13),(14.75,.058),(15,.029)]:
 x=np.maximum(0,T-onset)
 for f in [587.33,880,1174.66,1760]:
  mix+=gain*(1-np.exp(-x*190))*np.sin(2*pi*x*f)*np.exp(-x*(2.4+f/1500))
side=np.zeros_like(T)
for onset,key,level,pan in np.loadtxt('bells.dat'):
 x=np.maximum(0,T-onset);f=440*2**((key-69)/12)
 chime=level*(1-np.exp(-100*x))*np.exp(-2.4*x)*(np.sin(2*pi*f*x)+.33*np.sin(4.02*pi*f*x))
 mix+=chime;side+=pan*chime*.54
mix+=noise(320,1800)*.077*np.exp(-((T-16.3)/.5)**2)
side*=np.minimum(1,(22-T)*1.8)
mix*=np.minimum(1,T*9)*np.minimum(1,(22-T)*1.8)
with wave.open(str(base/'a.wav'),'w') as f:
 f.setparams((2,2,R,0,'NONE',''));f.writeframes(np.int16(np.stack([mix-side,mix+side+.6*(np.roll(wind,410)-wind)],1).clip(-.7,.7)*43000).tobytes())
sp.run(['ffmpeg','-y','-loglevel','error','-i',str(base/'v.mp4'),'-i',str(base/'a.wav'),'-map','0:v','-map','1:a','-c:v','copy','-af','volume=1.42dB','-c:a','aac','-b:a','192k','-movflags','+faststart','StarParcel-V6.mp4'],check=True)
