"""Motion math for StarParcel V6.

Sources (owner repos, re-implemented as original code):
- Living Pen (MIT): motion_tracks springs/eases, film_camera parallax/shake,
  squash_stretch, gesture arc/jerk ideas, film_motionstack tokens.
- White Rose (owner-internal, no root LICENSE): motion.procedural Penner
  eases + measured spring settle; springseq frame tiling.
- Red Rose / Golden Dragon (owner-private, no LICENSE): rig two-bone IK +
  gait phase, disney_principles squash/anticipation, attached_motion cage
  Jacobian, camera depth factor 1/(1+depth).
Stdlib only. All functions are pure/deterministic (seekable by frame).
"""
import math

# --- easing (Penner family, standard formulas) ---
def clamp01(x): return 0.0 if x < 0 else 1.0 if x > 1 else x
def ease_linear(t): return clamp01(t)
def ease_in_quad(t): t=clamp01(t); return t*t
def ease_out_quad(t): t=clamp01(t); return 1-(1-t)**2
def ease_inout_cubic(t):
    t=clamp01(t); return 4*t**3 if t<.5 else 1-((-2*t+2)**3)/2
def ease_out_back(t,s=1.70158):
    t=clamp01(t); return 1+(s+1)*(t-1)**3+s*(t-1)**2
def ease_out_elastic(t):
    t=clamp01(t)
    if t in (0,1): return t
    return 2**(-10*t)*math.sin((t*10-.75)*(2*math.pi/3))+1
def ease_out_bounce(t):
    t=clamp01(t); n,d=7.5625,2.75
    if t<1/d: return n*t*t
    if t<2/d: t-=1.5/d; return n*t*t+.75
    if t<2.5/d: t-=2.25/d; return n*t*t+.9375
    t-=2.625/d; return n*t*t+.984375
EASES={k[5:]:v for k,v in list(globals().items()) if k.startswith('ease_')}

def sample_track(keys,t):
    """keys: sorted [(time,value,ease_name)] ease applies arriving at key."""
    if not keys: raise ValueError('empty track')
    if t<=keys[0][0]: return keys[0][1]
    if t>=keys[-1][0]: return keys[-1][1]
    for (t0,v0,_),(t1,v1,e) in zip(keys,keys[1:]):
        if t0<=t<=t1:
            u=0 if t1==t0 else (t-t0)/(t1-t0)
            return v0+(v1-v0)*EASES.get(e,ease_linear)(u)
    return keys[-1][1]

# --- damped spring, closed form (no integration drift) ---
def spring_value(t,x0=0.0,target=1.0,stiffness=120.0,damping=14.0,mass=1.0,v0=0.0):
    """Analytic damped oscillator; seekable at any t/frame."""
    if mass<=0 or stiffness<=0: raise ValueError('mass/stiffness > 0')
    w=math.sqrt(stiffness/mass); z=damping/(2*math.sqrt(stiffness*mass))
    d=x0-target
    if z<1:
        wd=w*math.sqrt(1-z*z)
        a=d; b=(v0+z*w*d)/wd
        return target+math.exp(-z*w*t)*(a*math.cos(wd*t)+b*math.sin(wd*t))
    if abs(z-1)<1e-9:
        return target+math.exp(-w*t)*(d+(v0+w*d)*t)
    r1=-w*(z-math.sqrt(z*z-1)); r2=-w*(z+math.sqrt(z*z-1))
    a=(v0-r2*d)/(r1-r2); b=d-a
    return target+a*math.exp(r1*t)+b*math.exp(r2*t)

def spring_metrics(stiffness=120.0,damping=14.0,mass=1.0,fps=48,dur=3.0,eps=0.001):
    n=int(dur*fps); vals=[spring_value(i/fps,stiffness=stiffness,damping=damping,mass=mass) for i in range(n+1)]
    overshoot=max(0.0,max(vals)-1.0)
    settle=dur
    for i in range(n,-1,-1):
        if abs(vals[i]-1)>eps: settle=(i+1)/fps; break
    else: settle=0.0
    return {'overshoot':overshoot,'settle_s':settle,'peak_frame':vals.index(max(vals)),
            'zeta':damping/(2*math.sqrt(stiffness*mass))}

def spring_sequence(frames,fps,segments):
    """springseq-style: segments [(start,end,stiffness,damping)] must tile
    [0,frames) exactly; returns per-frame values + tiling verdict."""
    segs=sorted(segments); ok=bool(segs) and segs[0][0]==0 and segs[-1][1]==frames and \
        all(segs[i][1]==segs[i+1][0] for i in range(len(segs)-1))
    vals=[0.0]*frames
    for s,e,k,c in segs:
        for f in range(max(0,s),min(frames,e)):
            vals[f]=spring_value((f-s)/fps,stiffness=k,damping=c)
    return {'tiles_exactly':ok,'values':vals}

# --- Disney principles ---
def squash_stretch(amount):
    """Volume-preserving: sx*sy == 1. amount>0 stretch vertically."""
    sy=1.0+amount; return (1.0/sy,sy)
def anticipation(t,depth=0.12):
    """Wind-up opposite the move in first 30%, then ease out to 1."""
    t=clamp01(t)
    if t<0.3: return -depth*math.sin(math.pi*t/0.3)
    return -0.0+ease_out_quad((t-0.3)/0.7)*(1.0) if t>=0.3 else 0
def arc_point(p0,p1,height,t):
    t=clamp01(t)
    return (p0[0]+(p1[0]-p0[0])*t, p0[1]+(p1[1]-p0[1])*t-height*4*t*(1-t))
def jerk_metric(points,fps):
    """Mean |jerk| of a 2D path sampled per frame (smoothness gate)."""
    if len(points)<4: return 0.0
    js=[]
    for i in range(len(points)-3):
        j=[(points[i+3][a]-3*points[i+2][a]+3*points[i+1][a]-points[i][a])*fps**3 for a in (0,1)]
        js.append(math.hypot(*j))
    return sum(js)/len(js)

# --- rig: two-bone IK + gait phase (Red Rose rig.py ideas) ---
def two_bone_ik(root,target,l1,l2,bend=1):
    dx,dy=target[0]-root[0],target[1]-root[1]; dist=math.hypot(dx,dy)
    dist=min(max(dist,abs(l1-l2)+1e-9),l1+l2-1e-9)
    ang=math.atan2(dy,dx)
    cos_a=(l1*l1+dist*dist-l2*l2)/(2*l1*dist)
    a=math.acos(max(-1,min(1,cos_a)))
    knee=(root[0]+l1*math.cos(ang+bend*a),root[1]+l1*math.sin(ang+bend*a))
    reach=math.hypot(dx,dy) or 1
    end=(root[0]+dx/reach*dist,root[1]+dy/reach*dist)
    return knee,end

def gait_pose(phase,stride=0.4,lift=0.12,bob=0.03,lean=0.05):
    """phase in cycles. Counterphase legs/arms, hip bob at 2x step freq."""
    p=phase%1.0
    def foot(off):
        u=(p+off)%1.0
        x=stride*math.cos(2*math.pi*u)
        y=lift*max(0.0,math.sin(2*math.pi*u))
        return (x,y)
    return {'foot_l':foot(0),'foot_r':foot(.5),
            'arm_l':-foot(.5)[0]*.6,'arm_r':-foot(0)[0]*.6,
            'hip_bob':bob*abs(math.sin(2*math.pi*p)),'lean':lean}

# --- camera (film_camera / Red Rose camera ideas) ---
def parallax_shift(depth,cam_move):
    return cam_move/(1.0+depth)
def handheld(t,amp=1.0,seed=7):
    """Deterministic summed-sine micro-shake (repeatable, no RNG state)."""
    s=seed*1.6180339887
    x=amp*(math.sin(2*math.pi*0.9*t+s)+0.5*math.sin(2*math.pi*2.3*t+s*2))/1.5
    y=amp*(math.cos(2*math.pi*1.1*t+s)+0.5*math.sin(2*math.pi*2.9*t+s*3))/1.5
    return (x,y)
def log_zoom(z0,z1,t):
    return math.exp(math.log(z0)+(math.log(z1)-math.log(z0))*clamp01(t))

# --- cage warp safety (attached_motion Jacobian idea) ---
def cage_jacobians(corners):
    """corners TL,TR,BR,BL. Positive determinants => no fold/inversion."""
    tl,tr,br,bl=corners; out=[]
    for a,b,c in [(tl,tr,bl),(tr,br,tl),(br,bl,tr),(bl,tl,br)]:
        out.append((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
    return out
def cage_ok(corners):
    js=cage_jacobians(corners)
    return all(j>0 for j in js) or all(j<0 for j in js)

# --- beat / barcut timing + reduced-motion tokens (motionstack) ---
def snap_to_beat(t,bpm,offset=0.0,max_snap=0.25):
    beat=60.0/bpm; k=round((t-offset)/beat); snapped=offset+k*beat
    return snapped if abs(snapped-t)<=max_snap else t
def motion_tokens(reduced=False):
    if reduced:
        return {'durations_ms':[0,120,200],'max_overshoot':0.0,'shake_amp':0.0,
                'parallax':0.0,'eases':['linear','out_quad']}
    return {'durations_ms':[120,240,420,700],'max_overshoot':0.18,'shake_amp':1.0,
            'parallax':1.0,'eases':sorted(EASES)}
