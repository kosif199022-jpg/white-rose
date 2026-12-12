import numpy as np,cv2,ctypes as ct
from math import sin,cos
from PIL import Image
cv2.setNumThreads(1)
water=ct.CDLL('./water.so').surface
water.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,ct.c_double];water.restype=None
ph=np.load('physics.npz')
wings=np.loadtxt('wings.dat').reshape(2,41,3)[:,:,1:]
flight=np.loadtxt('flight.dat').reshape(21,144,7)
dusk=np.loadtxt('dusk.dat')
def pool(im,t,k):
 top=683 if k==7 else 734
 left=850 if k==7 else 0
 a=np.array(im.crop((left,top,1920,1080)))
 out=np.empty_like(a)
 water(a.ctypes.data,out.ctypes.data,a.shape[1],a.shape[0],t)
 if k==0:
  for i in range(4):
   age=round(24*t)-12*i
   if not 0<=age<17:continue
   z=i*.5+.25;s=1.49/(1-.161*z)
   x=int(527+(-25 if i%2==0 else 20)*s+64*z);y=int(544+182*s)-top
   yy,xx=np.ogrid[-44:45,-221:222];r=np.hypot(xx,5*yy)
   p=ph['rings'][age][np.minimum(199,(r*.92).astype(int))]
   sl=out[y-44:y+45,x-221:x+222]
   if sl.shape[:2]==p.shape:sl[:]=np.clip(sl.astype(float)+p[:,:,None]*[34,75,110],0,255)
 im.paste(Image.fromarray(out),(left,top))
def flock(im,n,px,py):
 j=n-384
 buf=np.zeros((1080,1920,3),np.uint8)
 def lines(v,col,w=1,fill=False):
  pts=np.int32(v)
  if fill:cv2.fillPoly(buf,[pts],col,cv2.LINE_AA)
  else:cv2.polylines(buf,[pts],False,col,w,cv2.LINE_AA)
 for idx in reversed(range(21)):
  _,_,x,y,r,f,bank=flight[idx,j]
  if r<2:continue
  if j<48:x+=px;y+=py
  c=cos(bank);s=sin(bank);angle=.67+.62*f
  def project(v):
   a,b=v.T
   z=a*sin(angle)
   X=side*a*cos(angle);Y=b-.42*z
   mag=r/(1-.16*z)
   return np.column_stack([x+mag*(X*c-Y*s),y+mag*(X*s+Y*c)])
  for side in [-1,1]:
   for outline in wings:
    lines(project(outline),(242,111,14),fill=True)
    lines(project(outline*.91),(255,196,53),fill=True)
    lines(project(outline*.74),(255,220,105),fill=True)
    lines(project(outline),(255,248,201),max(1,int(.017*r)))
    if r>28:
     for v in outline[8:34:5]:
      lines(project(np.array([[0,0],v*.5+[.01,-.015],v*.94])),(255,251,194),max(1,int(.012*r)))
      u=project(np.array([v*.825]))[0]
      cv2.circle(buf,tuple(u.astype(int)),max(1,int(.024*r)),(255,250,216),-1,cv2.LINE_AA)
   lines(project(np.array([[0,-.17],[.04,-.33],[.14,-.44]])),(255,223,120),max(1,int(.015*r)))
  lines([[x+s*r*.22,y-c*r*.22],[x-s*r*.36,y+c*r*.36]],(255,246,184),max(1,int(.064*r)))
 glow=cv2.resize(buf,(480,270),interpolation=cv2.INTER_AREA)
 halo=cv2.GaussianBlur(glow,(0,0),3)
 halo=cv2.addWeighted(halo,1,cv2.GaussianBlur(halo,(0,0),13),1.4,0)
 if j>=48:
  ref=cv2.flip(halo[45:165],0)
  ref=cv2.resize(ref,(1920,420));refl=np.empty_like(ref)
  water(ref.ctypes.data,refl.ctypes.data,1920,420,n/24)
  buf[660:,810:]=cv2.addWeighted(buf[660:,810:],1,refl[:,810:],float(ph['reflect'])*2,0)
  buf=cv2.convertScaleAbs(buf,alpha=.65+.35*ph['fog'][j-48])
 base=cv2.addWeighted(np.asarray(im),1,cv2.resize(halo,(1920,1080)),.72,0)
 return Image.fromarray(cv2.addWeighted(base,1,buf,.92,0))
