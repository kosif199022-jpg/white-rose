import bpy as b, math,random,sys,os
from math import *
from mathutils import Vector as V
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=False;s.cycles.max_bounces=1;s.cycles.diffuse_bounces=0;s.cycles.use_animated_seed=False;s.cycles.glossy_bounces=1
s.cycles.use_adaptive_sampling=False;s.render.use_persistent_data=True
s.render.resolution_x=768;s.render.resolution_y=432;s.render.resolution_percentage=100
s.render.fps=24;s.frame_end=252;s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=10
s.render.filepath='//seq/'
random.seed(97)
def link(o):
 s.collection.objects.link(o);return o
def obj(name,par=None,p=(0,0,0),data=None):
 o=link(b.data.objects.new(name,data));o.parent=par;o.location=p
 if not data:o.empty_display_size=.07
 return o
def mat(name,h,glow=0,metal=0):
 m=b.data.materials.new(name);m.use_nodes=True;c=[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
 q=m.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=c;q['Roughness'].default_value=.47;q['Metallic'].default_value=metal
 if glow:q['Emission Color'].default_value=c;q['Emission Strength'].default_value=glow
 m.diffuse_color=c;return m
skin=mat('Honey','bd7046');hair=mat('Ink','241621');eye=mat('Eyes','130f1a');white=mat('Ivory','ffeed4');gold=mat('Sun','eda22b',.12,.48);gl=mat('Glow','ffb724',5);ice=mat('Foam','71edff',3)
shirt=mat('Ocean','086077');pants=mat('Midnight','14213a');red=mat('Vermilion','c31e31');boot=mat('Leather','512735')
rock=mat('Jade','245066');tile=mat('Stone','507286');far=mat('Far','42738a',.23);water=mat('Sea','10739c',.11,.28);blue=mat('Whale','185188');sky=mat('Belly','79bad6');purple=mat('Dragon','382955');lav=mat('Scales','85417c');rust=mat('Mane','99341b');sand=mat('Lion','f59834');cream=mat('Muzzle','ffd68b');rose=mat('Mouth','711c37');leaf=mat('Leaf','23938a')
cache={}
def shape(k,m):
 if (k,m) in cache:return cache[k,m]
 if k=='s':b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12)
 elif k=='r':b.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.028,major_segments=64,minor_segments=6)
 elif k=='i':b.ops.mesh.primitive_ico_sphere_add(subdivisions=1)
 else:b.ops.mesh.primitive_cone_add(vertices=16,radius1=1,radius2={'c':1,'t':0,'b':.71}[k],depth=2)
 o=b.context.object;mesh=o.data;mesh.materials.append(m)
 for f in mesh.polygons:f.use_smooth=(k not in ['i'] and len(f.vertices)<6)
 b.data.objects.remove(o,do_unlink=True);cache[k,m]=mesh;return mesh
def piece(par,m,p,sz,k='s',rot=(0,0,0)):
 o=obj(m.name,par,p,shape(k,m));o.scale=(sz,)*3 if type(sz) in (int,float) else sz;o.rotation_euler=rot;return o
def bar(par,m,a,z,r,k='b'):
 a=V(a);z=V(z);d=z-a;o=piece(par,m,(a+z)/2,(r,r,d.length*.5),k);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def key(o,*names):
 for name in names:o.keyframe_insert(data_path=name,frame=F)
def turn(o,p,rot):
 o.location=p;o.rotation_euler=rot;key(o,'location','rotation_euler')
def look(o,p,d):
 o.location=p;o.rotation_euler=(V(d)-V(p)).to_track_quat('-Z','Y').to_euler()
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
world=b.data.worlds.new('Daybreak');s.world=world;world.use_nodes=True
nw=world.node_tree;bg=nw.nodes['Background'];bg.inputs[1].default_value=.87
tex=nw.nodes.new('ShaderNodeTexCoord');sep=nw.nodes.new('ShaderNodeSeparateXYZ');ma=nw.nodes.new('ShaderNodeMapRange');ma.inputs[1].default_value=-.53;ma.inputs[2].default_value=.19
ramp=nw.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.034,.165,.52,1);ramp.color_ramp.elements[1].color=(1.3,.65,.31,1);ramp.color_ramp.elements.new(.65).color=(.43,.78,1.05,1)
for a,z in [(tex.outputs['Normal'],sep.inputs[0]),(sep.outputs[2],ma.inputs[0]),(ma.outputs[0],ramp.inputs[0]),(ramp.outputs[0],bg.inputs[0])]:nw.links.new(a,z)
def sun(rot,color,p):
 l=b.data.lights.new('Aurora','SUN');l.color=color;l.energy=p;l.angle=.13;obj('Sun',data=l).rotation_euler=rot
sun((.57,-.55,-.2),(1,.76,.53),4);sun((-.98,.5,0),(1,.52,.19),5)
cam=obj('Camera',data=b.data.cameras.new('Lens'));s.camera=cam;cam.data.lens=44
piece(None,water,(0,0,-.39),(130,130,.1),'c')
for i in range(65):
 a=random.uniform(.12,3.02);d=random.uniform(10,39);h=random.uniform(.5,8.5)
 piece(None,far,(cos(a)*d,sin(a)*d,-1),(random.uniform(1,4),random.uniform(1,3),h),'i',(0,.18*cos(i),a))
for i in range(150):
 piece(None,sky,(random.uniform(-16,16),random.uniform(-5,15),-.281),(random.uniform(.1,1),.025,.012))
for i in range(16):
 a=pi*(i+.5)/16;X=8*cos(a);Y=7*sin(a);h=2+1.6*sin(i*2.8)
 for z,r,H,m in [(h/2-.3,.37,h/2,rock),(h-.37,.44,.08,gold),(h-.24,.49,.07,tile),(.04,.53,.39,tile)]:
  piece(None,m,(X,Y,z),(r,r,H),'c')
 for j in range(7):
  piece(None,leaf,(X+.34*sin(j),Y+.34*cos(j),h-.1),(.18,.22,.61),'i',(.74*cos(j),-.74*sin(j),0))
for z,r,h,m in [(-.25,3.88,.2,rock),(-.09,3.93,.04,gold),(-.04,3.86,.04,tile)]:
 piece(None,m,(-1.25,0,z),(r,r,h),'c')
for r in [1.64,1.73,3.38,3.58]:
 piece(None,gold,(-1.25,0,.003),(r,r,.12),'r')
for i in range(24):
 a=i*pi/12;piece(None,gold,(-1.25+3.05*sin(a),3.05*cos(a),.004),(.09,.25,.009),'i',(0,0,-a))
# Independently posed rigid bones, local +Y follows each segment.
rig=obj('Mahmoud',data=b.data.armatures.new('Hero IK'))
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
names=[n+str(i) for n in ['Arm','Forearm','Thigh','Shin'] for i in (-1,1)]
for n in names:
 bone=rig.data.edit_bones.new(n);bone.head=(0,0,0);bone.tail=(0,1,0)
b.ops.object.mode_set(mode='OBJECT');rig.show_in_front=False
for n in names:
 target=obj(n);c=target.constraints.new('COPY_TRANSFORMS');c.target=rig;c.subtarget=n
 arm='arm' in n.lower();r=.117 if arm else .147
 m={'Arm':shirt,'Forearm':boot,'Thigh':pants,'Shin':boot}[n[:-2] if '-' in n else n[:-1]]
 bar(target,m,(0,0,0),(0,1,0),r)
 piece(target,m,(0,0,0),(r,.24,r))
 for j in ([.15,.82,.93] if m==boot else [.75] if arm else []):bar(target,gold,(0,j,0),(0,j+.066,0),r*(1.01-j*.23),'c')
def chain(n1,n2,i,start,end,hint,L):
 v=end-start;u=v.normalized();q=V(hint);bend=(q-u*u.dot(q)).normalized()
 mid=(start+end)/2+bend*sqrt(max(.00001,L*L-.25*v.length_squared))
 for n,a,z in [(n1,start,mid),(n2,mid,end)]:
  p=rig.pose.bones[n+str(i)];d=z-a;p.location=a;p.rotation_quaternion=d.to_track_quat('Y','Z');p.scale=(1,d.length,1);key(p,'location','rotation_quaternion','scale')
body=obj('Chest')
piece(body,pants,(0,0,.02),(.212,.273,.16))
piece(body,shirt,(0,0,.33),(.222,.35,.414))
piece(body,boot,(0,0,.104),(.235,.317,.087),'c')
piece(body,gold,(.227,0,.1),(.032,.097,.09))
for i in (-1,1):
 bar(body,gold,(.206,.035*i,.19),(.156,.22*i,.555),.021,'c')
 piece(body,gold,(0,i*.318,.558),(.195,.16,.137))
piece(body,red,(0,0,.655),(.276,.368,.116))
head=obj('Head',body,(0,0,.95))
piece(head,skin,(0,0,0),(.312,.305,.36));piece(head,skin,(.093,0,-.114),(.237,.257,.234))
piece(head,hair,(-.074,0,.127),(.307,.327,.312))
for j in range(35):
 a=j*2.4;r=.27*sqrt(j/35)
 piece(head,hair,(-.035+r*cos(a),r*sin(a),.397-r*r*1.9+random.uniform(-.035,.035)),(.118,.115,.101))
for i in (-1,1):
 piece(head,skin,(-.01,i*.291,-.053),(.066,.055,.095))
 piece(head,white,(.284,.122*i,.012),(.045,.075,.071))
 piece(head,eye,(.321,.116*i,.012),(.02,.043,.051));piece(head,white,(.338,i*.11,.033),.012)
 piece(head,hair,(.293,.126*i,.104),(.033,.094,.027),'s',(.23*i,0,0))
piece(head,skin,(.324,0,-.064),(.057,.052,.052))
piece(head,hair,(.313,0,-.169),(.016,.092,.014))
piece(head,hair,(.211,0,-.296),(.07,.123,.042))
feet={};hands={}
for i in (-1,1):
 f=feet[i]=obj('Foot');piece(f,boot,(.054,0,-.035),(.209,.127,.104));piece(f,pants,(.056,0,-.096),(.21,.133,.05));piece(f,gold,(.134,0,-.026),(.1,.121,.068))
 h=hands[i]=obj('Fist');piece(h,skin,(0,0,0),(.134,.116,.131))
 for j in range(4):piece(h,skin,(.09,0,(j-1.5)*.047),(.064,.095,.032))
 piece(h,skin,(.056,-.085,.022),(.062,.06,.081))
scarf=[piece(body,red,(0,0,0),(.155,.14,.064)) for j in range(12)]
dragon=obj('Ash');lion=obj('Ember');whale=obj('Tide')
jaw=obj('Jaw',dragon,(-.04,0,-.15))
piece(dragon,purple,(0,0,0),(.61,.563,.61));piece(dragon,lav,(-.495,0,.026),(.586,.401,.248))
piece(jaw,purple,(-.47,0,-.08),(.545,.38,.122));piece(jaw,rose,(-.50,0,-.016),(.48,.345,.084))
piece(dragon,gl,(-.49,0,-.182),(.181,.262,.099))
wings=[];paws=[]
for i in (-1,1):
 piece(dragon,eye,(-.916,i*.25,.15),(.085,.052,.047))
 piece(dragon,gl,(-.369,i*.419,.178),(.132,.075,.104));piece(dragon,eye,(-.412,i*.474,.178),(.023,.022,.076))
 piece(dragon,lav,(-.31,i*.399,.305),(.29,.143,.098),'s',(0,-.36,0))
 bar(dragon,gold,(.08,i*.326,.35),(.86,i*.64,1.11),.173,'t')
 for j in range(6):
  X=-.35-.119*j
  bar(dragon,white,(X,i*.278,-.09),(X-.043,i*.281,-.28-.12*(j%2)),.059,'t')
  bar(jaw,white,(X,i*.27,-.051),(X,i*.273,.162),.053,'t')
 wing=obj('Wing',dragon,(1.29,.21*i,.08));wings.append(wing)
 verts=[(0,0,0),(-.35,1.1*i,1.6),(.1,2.8*i,1.9),(.56,2.32*i,.82),(1.4,2.1*i,.49),(1.65,1.2*i,-.08),(1.22,.3*i,-.25)]
 mesh=b.data.meshes.new('Wing sail');mesh.from_pydata(verts,[],[(0,j,j+1) for j in range(1,6)]);mesh.materials.append(lav);obj('Wing skin',wing,data=mesh)
 for j in range(2,6):bar(wing,purple,verts[1],verts[j],.057,'t')
 bar(wing,purple,verts[0],verts[1],.09)
for j in range(7):
 piece(dragon,purple,(.43+j*.26,0,-.38*sin(j*.65)),(.55,.445+j*.015,.5))
 bar(dragon,lav,(.43+j*.26,0,.31-.38*sin(j*.65)),(.74+j*.26,0,.83-.38*sin(j*.65)),.128,'t')
piece(whale,blue,(1.47,0,0),(2.56,1.01,.903));piece(whale,sky,(1.23,0,-.27),(2.22,.954,.74))
piece(whale,blue,(.587,0,.17),(1.73,.946,.684))
tail=obj('Flukes',whale,(3.45,0,.02))
for i in (-1,1):
 piece(whale,blue,(1.48,1.02*i,-.36),(.38,1.3,.139),'s',(-i*.48,0,-i*.43))
 piece(whale,eye,(-.02,.839*i,.142),(.125,.061,.119));piece(whale,white,(-.053,.884*i,.183),.035)
 piece(tail,blue,(.61,.86*i,0),(.52,1.11,.12),'s',(0,0,-.46*i))
for j in range(-4,5):
 piece(whale,white,(.37,j*.132,-.719+.018*j*j),(1.03,.029,.026),'s',(0,.22,0))
piece(lion,sand,(.71,0,-.11),(.945,.425,.475))
lh=obj('Lion face',lion,(-.29,0,.143));piece(lh,rust,(.04,0,0),(.432,.608,.626))
for j in range(16):
 a=2*pi*j/16
 piece(lh,rust if j%3 else boot,(.072,.455*cos(a),.493*sin(a)),(.39,.171,.18),'s',(0,-.28*sin(a),.31*cos(a)))
piece(lh,sand,(-.223,0,.032),(.408,.396,.414))
piece(lh,rose,(-.512,0,-.185),(.154,.183,.141))
piece(lh,cream,(-.526,0,-.298),(.156,.164,.058))
for i in (-1,1):
 piece(lh,sand,(-.12,.323*i,.346),(.122,.129,.127))
 piece(lh,eye,(-.553,.201*i,.109),(.057,.054,.069));piece(lh,gl,(-.595,.222*i,.105),.025)
 piece(lh,rust,(-.536,.192*i,.181),(.067,.141,.03),'s',(.35*i,0,0))
 piece(lh,cream,(-.581,.102*i,-.05),(.148,.142,.113))
 bar(lh,white,(-.61,.13*i,-.103),(-.632,.132*i,-.236),.046,'t')
 for j in range(2):
  paw=obj('Paw',lion,(.04+j*1.2,i*.272,-.142));paws.append(paw)
  piece(paw,sand,(0,0,-.26),(.177,.145,.408));piece(paw,sand,(-.084,0,-.62),(.212,.163,.13))
  for l in (-1,0,1):piece(paw,cream,(-.216,.087*l,-.643),(.096,.062,.089))
piece(lh,eye,(-.713,0,.014),(.061,.104,.068))
for j in range(9):piece(lion,rust if j==8 else sand,(1.51+.11*j,0,.25*sin(j*.66)),.102 if j==8 else .072)
burst=obj('Pulse');spark=[]
for j in range(58):
 v=V((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1))).normalized()
 o=piece(burst,gl if j%3 else white,v,(.024,.024,.133),'b');o.rotation_euler=v.to_track_quat('Z','Y').to_euler();spark.append(o)
ring=piece(burst,gl,(0,0,0),1,'r',(0,pi/2,0))
orb=piece(None,gl,(0,0,0),.15);l=b.data.lights.new('Flare','POINT');l.shadow_soft_size=.46;lamp=obj('Spark',data=l)
spray=[piece(None,ice,(0,0,0),.05,'i') for j in range(78)]
for F in range(1,253):
 k=(F-1)//84;u=(F-1)%84/84;t=F/24;d=(u-.573)*3.5
 punch=smooth((d+.36)/.36)-smooth((d-.12)/.39)
 jump=max(0,1-(d/.57)**2) if k!=0 else 0
 crouch=exp(-((d+.57)/.17)**2)+.74*exp(-((d-.6)/.14)**2)
 travel=smooth((u-.04)/.39);back=smooth((u-.7)/.25)
 X=-2.24+1.48*travel-.55*back+.19*punch
 Z=.953+.64*jump-.205*crouch+.032*sin(t*11)
 turn(body,(X,0,Z),(0,.04+.21*punch+.16*crouch,-.33+.76*punch))
 head.rotation_euler=(0,-.132-.085*punch+.043*sin(6*t),-.12-.23*punch);key(head,'rotation_euler')
 for j,o in enumerate(scarf):
  r=j/11;o.location=(-.15-r*1.15,-.13+.116*r*sin(9*t-j*.54),.682+r*(.118*sin(11*t-j*.48)+.19*punch-.16));o.rotation_euler.y=-.38*r*cos(11*t-j*.48);key(o,'location','rotation_euler')
 R=body.rotation_euler.to_matrix()
 for i in (-1,1):
  hip=V((X,.145*i,Z))
  if i<0:step=smooth((u-.04)/.19);lift=sin(pi*step)*.25
  else:step=smooth((u-.22)/.21);lift=sin(pi*step)*.29
  pt=V((-2.24+1.48*step-.55*back+.265*i-.22*jump,i*.234,.145+lift+jump*(.75+.146*i)+.09*sin(back*pi)))
  pt.x=X+.52*tanh((pt.x-X)/.52)
  turn(feet[i],pt,(0,.34*jump,0));chain('Thigh','Shin',i,hip,pt,(1,.3*i,0),.49)
  sh=V((X,0,Z))+R@V((0,.315*i,.546))
  if i==-1:
   fist=sh+V((.315+.441*punch,-.079+.19*punch,.152-.134*punch+.063*sin(t*9)))
   orb.location=fist;orb.scale=(.006+.147*punch,)*3;key(orb,'location','scale')
  else:fist=sh+V((.441-.54*punch,.15,.12-.55*punch))
  turn(hands[i],fist,(0,0,.21*i));chain('Arm','Forearm',i,sh,fist,(-.56,.45*i,-1),.39)
 impact=V((.564,-.127,1.46+.64*(k!=0)))
 retreat=smooth(d/.46)
 approach=1-smooth((u-.08)/.48)
 target=V((.561+2.45*approach+2.84*retreat,0,impact.z+.25*sin(6*t)*approach+.74*retreat))
 for j,o in enumerate([dragon,whale,lion]):
  pos=target.copy();pitch=.13*sin(5*t)
  if j==0:pos+=V((1.06,0,.02));pitch=.19*approach+.44*retreat
  if j==1:pos+=V((1.14,0,-.12-2.89*approach-3.72*retreat));pitch=.42*sin((u-.22)*6.9)
  if j==2:pos+=V((.993,0,-.154-1.016*(1-jump)));pitch=-.22*approach+.34*retreat
  if j!=k:pos.z-=45
  turn(o,pos,(0,pitch,.09*sin(3*t)))
 jaw.rotation_euler.y=-.39-.34*cos(d*8);key(jaw,'rotation_euler')
 for j,w in enumerate(wings):w.rotation_euler.x=(2*j-1)*.85*sin(9*t);key(w,'rotation_euler')
 for j,p in enumerate(paws):p.rotation_euler.y=.46*sin(13*t+j*2)*(1-jump)+jump*(1.46 if j%2==0 else -.96);key(p,'rotation_euler')
 tail.rotation_euler.y=.89*sin(6*t);key(tail,'rotation_euler')
 radius=(.05+2.89*d) if 0<=d<.56 else .0001
 turn(burst,impact,(d,0,0));burst.scale=(radius,)*3;key(burst,'scale')
 lamp.location=orb.location;l.energy=9+42*punch+210*exp(-(d/.083)**2);l.color=(1,.36,.055);key(lamp,'location');key(l,'energy')
 for j,o in enumerate(spray):
  a=j*2.4;v=(u*2.42+j*.271)%1
  o.location=(1.95+(v*2+.51)*sin(a),cos(a)*(v*2+.4),-.26+4*v*(1-v)*(1+j%9*.29) if k==1 else -23)
  o.scale=(.018+j%4*.012,)*2+(.085,);key(o,'location')
 focus=V((.13,0,1.26+.39*jump));dist=7.7-1.67*exp(-(d/.38)**2)
 angle=[.56,.22,.66][k]-.66*u
 if u<.25 and k!=1:
  focus=V((X,0,Z+.71));dist=3.54-3*u;angle=1.03-.96*u
 if k==1 and u<.28:dist=9.1;angle=-.41+.76*u
 if u>.81:focus.x=X+.35;dist=4.95;angle=.66+1.8*(u-.81)
 camloc=focus+V((dist*sin(angle),-dist*cos(angle),.48+.48*cos(u*5+k)-.65*jump))
 look(cam,camloc,focus);key(cam,'location','rotation_euler')
s.frame_set(49)
for n in [1,22,49,70,85,133,169,217]:s.timeline_markers.new('Beat '+str(n),frame=n)
b.ops.wm.save_as_mainfile(filepath=str(Path('ThreeTrials.blend').resolve()),compress=True)
