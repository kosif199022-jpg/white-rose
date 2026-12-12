import numpy as np,json,ctypes as ct
from PIL import Image,ImageDraw,ImageFilter
from math import *
from splash_sheet import crown,project_spray
from scipy.ndimage import map_coordinates
walk=np.loadtxt('stride.dat');lift=np.loadtxt('lift.dat')
neck=np.array(json.load(open('newneck.json')))
tonyu=json.load(open('gait.json'))
micro=json.load(open('micro.json'))
ruby=np.loadtxt('ruby.dat')
source=Image.open('a.png').convert('RGB').crop((140,0,340,480))
# Extract the two separate leg meshes, and the upper body with the box attached.
bounds=[[(192,230),(240,230),(235,331),(231,380),(230,420),(228,446),(206,449),(201,430),(201,377),(198,331),(196,308),(194,273),(190,260)],
[(232,228),(286,231),(280,302),(275,330),(279,350),(276,399),(277,422),(283,441),(278,455),(244,461),(238,453),(238,429),(233,399),(236,365),(235,341),(227,330)],
[(212,107),(221,102),(219,91),(211,86),(205,65),(208,48),(220,33),(239,27),(256,31),(264,40),(268,52),(266,69),(270,80),(264,101),(262,108),(285,120),(296,141),(317,192),(315,208),(300,239),(290,248),(284,247),(284,262),(268,258),(217,266),(192,260),(194,231),(177,219),(164,204),(163,183),(173,151),(179,134),(193,123)]]
pieces=[]
for poly in bounds:
 mask=Image.new('L',source.size);ImageDraw.Draw(mask).polygon([(a-140,b) for a,b in poly],255)
 pieces.append(np.array(mask.filter(ImageFilter.GaussianBlur(.86)).convert('RGB')))
tex=np.array(source);Y,X=np.mgrid[0:479:121j,140:339:61j]
sprays=[crown(i+4,2.0,90) for i in range(5)]
def smooth(s):
 s=np.clip(s,0,1);return s*s*(3-2*s)
def actor(im,t,draw):
 scale=lambda z:1.49/(1-.161*z)
 def project(z,x,y):return 527+(x-240)*scale(z)+64*z,544+(y-270)*scale(z)
 fr=tonyu[int(round(t*24))%24]
 sway=fr["left"]*6.5;bob=-4*cos(4*pi*t)+32*(fr['hip']-.5)
 sheet=Image.new('RGBA',(1024,1080))
 for leg in (0,1,2):
  if leg==2:
   wt=smooth((145-Y)/54)
   theta=.055*sin(2*pi*t-.4)+.09*smooth((t-1.1)/.8)
   px=X+sway+wt*((X-239)*(cos(theta)-1)-(Y-103)*sin(theta))
   py=Y+bob+.034*(X-240)*fr["shoulder"]+wt*((X-239)*sin(theta)+(Y-103)*(cos(theta)-1))+2.9*fr["chest"]*smooth((Y-144)/57)
   depth=t+.035*np.cos((X-239)*.019)
  else:
   # Contact phase is fixed in world space, swing follows a Japanese MetaPost path.
   anchor=floor(t-.5*leg)+.5*leg
   phase=t-anchor
   advance,height=walk[round(100*max(0,(phase-.5)*2))]
   foot=anchor+.25+advance
   pivot=447 if leg==0 else 459
   knee=smooth((Y-248)/92);ankle=smooth((Y-337)/79)
   side=leg*2-1
   swing=fr['heel' if leg==0 else 'toe']
   tip=smooth((Y-412)/37)
   depth=t+(foot-t)*ankle+.29*knee*(1-ankle)*height+.09*tip*swing*cos(phase*2*pi)

   px=X+sway*(1-ankle)+side*height*8*knee+side*6*tip*swing
   py=Y+bob*(1-ankle)+(452-pivot)*ankle-31*height*ankle-13*height*knee*(1-ankle)+9*tip*swing*sin(phase*4*pi)
  U,V=project(depth,px,py)
  mesh=np.ascontiguousarray(np.stack([U,V,1-.161*depth],-1),np.float32)
  def raster(pic):
   buf=np.zeros((1080,1024,3),np.uint8)
   draw(pic.ctypes.data,buf.ctypes.data,mesh.ctypes.data,200,480,1024,1080,61,121)
   return Image.fromarray(buf)
  sheet.paste(raster(tex),(0,0),raster(pieces[leg]).getchannel(0))
 base=int(project(t,240,452)[1]);mirror=sheet.crop((0,base-(1080-base),1024,base)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(3))
 im.paste(mirror,(0,base),mirror.getchannel('A').point(lambda a:a*.42))
 im.paste(sheet,(0,0),sheet)
 d=ImageDraw.Draw(im,'RGBA')
 for i in range(5):
  dt=t-i*.5
  if 0<=dt<.7:
   x,y=project(i*.5+.25,215 if i%2==0 else 260,452)
   r=22+300*dt
   d.ellipse((x-r,y-r*.15,x+r,y+r*.15),outline=(153,221,255,int(165*(1-dt/.7))),width=3)
   for x0,y0,x1,y1,size in project_spray(sprays[i],dt,(x,y),420):
    d.line((x0,y0,x1,y1),(188,227,255,166),max(1,int(size)))
def facial(k,u,x,y):
 h=round(u*91);_,yaw,pitch,nod=neck[h];q=lift[round(u*100)]
 def G(cx,cy,w,h):return np.exp(-((x-cx)/w)**4-((y-cy)/h)**4)
 def ball(cx,cy,w,h):return np.exp(-((x-cx)/w)**2-((y-cy)/h)**2)
 dx=x*0;dy=y*0;dz=x*0
 if k==1:
  head=G(.43,.25,.235,.39)
  theta=.092*(q-.42)
  hold=smooth((y-.44)/.22)*smooth((.88-x)/.13)*smooth((x-.13)/.2)
  dx+=.013*hold*q;dy-=.069*hold*q
  dx+=.003*ball(.40,.8,.045,.05)*sin(u*8);dy-=.012*ball(.4,.8,.05,.06)*q
  squeeze=smooth((u-.38)*4)-.45*smooth((u-.82)*6)
  dx+=.012*squeeze*(ball(.461,.91,.048,.064)-ball(.676,.92,.034,.065))
  dy-=.017*squeeze*ball(.39,.84,.045,.05)
  cx,cy=.408,.55
  eyes=[(.417,.306),(.493,.332)]
  dy+=.014*q*ball(.43,.47,.055,.044)
 elif k==4:
  head=G(.357,.34,.33,.54)
  theta=.10*(.45-q)
  cx,cy=.35,.81;eyes=[(.38,.31),(.51,.282)]
  dy+=.036*ruby[h,2]*ball(.495,.675,.12,.055)-.029*q*ball(.407,.176,.18,.063)
 elif k==5:
  head=G(.205,.31,.20,.31)
  theta=.145*(.5-q)+.021*sin(4*pi*u)
  cx,cy=.185,.55;eyes=[(.255,.285)]
  dy+=.018*sin(pi*u)**2*ball(.30,.427,.047,.028)
 elif k==6:
  head=G(.19,.28,.207,.34)
  theta=nod-.061
  cx,cy=.172,.54;eyes=[(.257,.305),(.302,.28)]
  wrist,curl,thumb=ruby[h,3:]
  arm=G(.675,.646,.23,.232)*smooth((x-.405)/.195)
  raiseby=.074*(1-smooth(u*2.6))+.049*wrist
  dy+=arm*raiseby
  bend=smooth((x-.725)/.12)*G(.799,.56,.118,.126)
  dx-=bend*.027*curl
  dy-=bend*.044*curl
  dy-=.019*thumb*ball(.725,.585,.036,.029)
  dz-=.021*arm*curl
  dy-=.015*thumb*ball(.301,.45,.05,.034)
  dy+=.009*ball(.252,.302,.021,.032)*smooth(u*2.4)
 else:return dx,dy,dz
 xx=(x-cx)*1.78;yy=y-cy
 dx+=head*((cos(theta)-1)*xx-sin(theta)*yy)/1.78
 dy+=head*(sin(theta)*xx+(cos(theta)-1)*yy+.076*pitch)
 dz+=head*(.052*yaw*xx+.04*pitch*yy)
 for ex,ey in eyes:
  iris=ball(ex,ey,.023 if k!=5 else .011,.028)
  dx+=.007*(smooth((u-.14)*14)-.6)*iris
  dy+=.009*(1 if k==1 else -1)*smooth((u-.17)*10)*iris
 jitterX,jitterY,breath=micro[[0,48,96,132,204,240,312][k]+round(u*([48,48,36,72,36,72,72][k]-1))]
 dx+=head*.003*jitterX
 dy+=head*(.004*jitterY+.006*breath)
 return dx,dy,dz
def blink(tex,k,u):
 # Curved upper and lower lid margins in source texture coordinates.
 if k not in [1,4,5]:return tex
 close=exp(-((u-{1:.365,4:.155,5:.62}[k])/{1:.044,4:.057,5:.032}[k])**2)
 if close<.025:return tex
 out=tex.copy()
 for cx,cy,rx,ry,slope in {1:[(389,165,31,13,.21),(479,177,21,11,-.03)],4:[(353,171,46,24,-.16),(491,152,28,21,.14)],5:[(239,154,16,10,-.19)]}[k]:
  Y,X=np.mgrid[-ry*2:ry*2,-rx:rx]
  r=np.maximum(0,1-(X/rx)**2)
  top=-ry*1.18*r**.65+slope*X
  low=ry*.86*r**.6+slope*X
  edge=top+(low-top)*close
  alpha=np.clip(np.minimum(Y-top+4,edge-Y),0,1)*np.minimum(1,close*3)*np.clip(r*14,0,1)
  from scipy.ndimage import gaussian_filter
  skin=gaussian_filter(tex[cy+top.astype(int)-7,cx+X].astype(float),(0,3,0))
  lid=(.84*skin+.16*tex[cy+np.ceil(low).astype(int)+8,cx+X])*(1-.79*np.exp(-((Y-edge+1.4)/1.8)**2)+.09*np.exp(-((Y-edge+7)/4)**2))[:,:,None]
  out[cy+Y,cx+X]=tex[cy+Y,cx+X]*(1-alpha[:,:,None])+lid*alpha[:,:,None]
 return out
