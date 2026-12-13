"""Mesh preflight + Director critique subset + EDL/board contracts.

Sources (owner repos, original re-implementation):
- White Rose three.meshkit (stdlib mesh/projection/skinning/ray ideas),
  visual.notan (Ross 1907 public-domain value grouping).
- Living Pen film_check core rules + pen_director critique (MIT):
  safe-area, dead-time, too-fast, frozen, contrast, subject size.
- White Rose film.edljson (canonical hashed JSON EDL), film.showreel
  determinism/capture manifest, film.movelib study tags, samplecut
  sample-first approval hash.
"""
import hashlib, json, math

# --- mesh preflight (2.5D projected textured mesh validation) ---
def _sub(a,b): return tuple(x-y for x,y in zip(a,b))
def _cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def _dot(a,b): return sum(x*y for x,y in zip(a,b))
def tri_normal(a,b,c):
    n=_cross(_sub(b,a),_sub(c,a)); L=math.sqrt(_dot(n,n))
    return (0,0,0) if L==0 else tuple(x/L for x in n)
def tri_area(a,b,c):
    n=_cross(_sub(b,a),_sub(c,a)); return math.sqrt(_dot(n,n))/2
def project(p,focal=800.0,cx=960.0,cy=540.0):
    z=p[2] if len(p)>2 else 0.0; s=focal/(focal+z)
    return (cx+p[0]*s,cy+p[1]*s,s)
def ray_triangle(origin,dir,a,b,c):
    e1,e2=_sub(b,a),_sub(c,a); h=_cross(dir,e2); det=_dot(e1,h)
    if abs(det)<1e-12: return None
    inv=1/det; s=_sub(origin,a); u=inv*_dot(s,h)
    if u<0 or u>1: return None
    q=_cross(s,e1); v=inv*_dot(dir,q)
    if v<0 or u+v>1: return None
    t=inv*_dot(e2,q)
    return t if t>1e-9 else None
def linear_blend_skin(point,bones):
    """bones: [(weight,(tx,ty,tz))]; weights normalised."""
    w=sum(b[0] for b in bones) or 1.0
    return tuple(point[i]+sum(bw*b[1][i] for bw,b in
                 [(x[0]/w,x) for x in bones]) for i in range(3))
def mesh_preflight(vertices,faces,uvs=None):
    issues=[]; areas=[]
    for i,f in enumerate(faces):
        if any(idx<0 or idx>=len(vertices) for idx in f):
            issues.append(f'face {i}: index out of range'); continue
        a=tri_area(*[vertices[idx] for idx in f]); areas.append(a)
        if a<1e-9: issues.append(f'face {i}: degenerate')
    if uvs is not None and len(uvs)!=len(vertices):
        issues.append('uv count != vertex count')
    return {'ok':not issues,'vertices':len(vertices),'faces':len(faces),
            'degenerate_faces':sum(1 for a in areas if a<1e-9),
            'total_area':round(sum(areas),6),'issues':issues}

def notan_shares(gray_rows,levels=3):
    """Value-mass shares + left/right balance (composition QA)."""
    flat=[v for row in gray_rows for v in row]; n=len(flat) or 1
    buckets=[0]*levels
    for v in flat: buckets[min(levels-1,int(v/256*levels))]+=1
    w=len(gray_rows[0]) if gray_rows else 0
    left=sum(sum(r[:w//2]) for r in gray_rows); right=sum(sum(r[w//2:]) for r in gray_rows)
    return {'shares':[round(b/n,4) for b in buckets],
            'balance_lr':round(left/(left+right),4) if left+right else 0.5}

# --- Director critique subset over a declared shot board ---
def critique_board(shots,fps=48):
    """shots: [{start,end,subject_box:[x,y,w,h] 0..1,static_s,text,fg,bg}]"""
    findings=[]
    def add(rule,sev,shot,fix): findings.append(
        {'rule':rule,'severity':sev,'shot':shot,'fix':fix})
    for i,s in enumerate(shots):
        dur=(s['end']-s['start'])/fps
        if dur<0.5: add('too_fast','warn',i,'shot <0.5s; lengthen or merge')
        if s.get('static_s',0)>3: add('dead_time','warn',i,'>3s static; add motion/cut')
        box=s.get('subject_box')
        if box:
            x,y,w,h=box
            if x<0.05 or y<0.05 or x+w>0.95 or y+h>0.95:
                add('safe_area','warn',i,'subject outside 5% safe area')
            if w*h<0.02: add('subject_too_small','info',i,'subject <2% of frame')
        if s.get('text'):
            need=max(0.9,len(s['text'])/17)  # ~17 chars/s reading
            if dur<need: add('text_reading_time','error',i,
                             f'text needs {need:.1f}s, shot {dur:.1f}s')
        if 'fg' in s and 'bg' in s:
            def lum(c):
                f=lambda v:(v/255/12.92 if v/255<=0.03928 else ((v/255+0.055)/1.055)**2.4)
                return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])
            l1,l2=sorted([lum(s['fg']),lum(s['bg'])],reverse=True)
            if (l1+.05)/(l2+.05)<4.5: add('contrast','error',i,'WCAG contrast <4.5')
    return {'ok':not any(f['severity']=='error' for f in findings),
            'findings':findings}

# --- EDL / showreel / samplecut contracts ---
def canonical_hash(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,
        ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def edl_validate(edl,total_frames):
    shots=sorted(edl.get('shots',[]),key=lambda s:s['start'])
    tiles=bool(shots) and shots[0]['start']==0 and shots[-1]['end']==total_frames \
        and all(shots[i]['end']==shots[i+1]['start'] for i in range(len(shots)-1))
    return {'ok':tiles,'shots':len(shots),'tiles_exactly':tiles,
            'edl_sha256':canonical_hash(edl)}
def capture_manifest(frames,fps,checkpoints=()):
    return {'frames':frames,'fps':fps,'indices':[0,frames-1],
            'duration_s':frames/fps,'checkpoints':sorted(checkpoints),
            'deterministic':True,'manifest_sha256':canonical_hash(
                {'frames':frames,'fps':fps,'checkpoints':sorted(checkpoints)})}
def sample_approval(settings,sample_s,approved):
    """samplecut: 8-15s approved sample + settings hash before full render."""
    return {'ok':bool(approved) and 8<=sample_s<=15,
            'settings_sha256':canonical_hash(settings),'sample_s':sample_s}
MOVELIB_TAGS={'hook','reveal','transition','emphasis','cta','loop'}
def movelib_entry(name,tag,frames_measured,frames_total,similarity):
    return {'ok':tag in MOVELIB_TAGS and frames_total>0 and
            frames_measured/frames_total>=0.9 and similarity<=0.65,
            'name':name,'tag':tag,
            'coverage':round(frames_measured/frames_total,3) if frames_total else 0}
