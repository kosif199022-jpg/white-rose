"""Original native worker exercises, independent of the private Red Rose checkout."""
import hashlib,json,math,shutil,subprocess,tempfile
from pathlib import Path
from .language_lab import validate
from .description_plan import compile_plan

# name: language, executable, source suffix, output channel, fixed original program
SPECS={
 'dust':('Janet','janet','.janet','dust.opacity','(for i 0 @N@ (def q (/ (- (/ i @D@.0) 0.5) 0.22)) (print (max 0 (- 1 (* q q)))))'),
 'grade':('Dart','dart','.dart','light.threat','void main(){for(int i=0;i<@N@;i++){double q=(i/@D@).clamp(0.0,1.0).toDouble();print(q*q*(3-2*q));}}'),
 'fin':('mruby','mruby','.rb','fish.fin','@N@.times { |i| puts ((i%24-12).abs / 12.0) }'),
 'impact':('Raku','raku','.raku','impact.dust','for ^@N@ -> $i { my $q = ($i/@D@-0.65)/0.21; say (1-$q*$q) max 0; }'),
 'foam':('Zig','zig','.zig','water.foam','const std=@import("std"); pub fn main() void {for(0..@N@) |i| {const q:f64=@as(f64,@floatFromInt(i%16))/16.0; std.debug.print("{d:.12}\\n", .{q*(1-q)*4});}}'),
 'dodge':('C','zig','.c','body.dodge','double phase(int i){double q=(i/(double)@D@-.35)/.4;return q>0&&q<1?4*q*(1-q):0;}'),
 'pounce':('C++','zig','.cpp','animal.pounce','extern "C" double phase(int i){double q=(i/(double)@D@-.45)/.4;return q>0&&q<1?16*q*q*(1-q)*(1-q):0;}'),
}

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def run(name,frames=72,profiles=None):
    if name not in SPECS or type(frames) is not int or not 16<=frames<=720:raise ValueError('invalid lesson or frame count')
    lang,exe,suffix,channel,template=SPECS[name]
    overrides=profiles or {}
    runtime=overrides.get(exe) or shutil.which(exe)
    if not runtime or not Path(runtime).is_file():raise RuntimeError('native runtime unavailable: '+exe)
    runtime=str(Path(runtime).resolve())
    program=template.replace('@N@',str(frames)).replace('@D@',str(frames-1))
    with tempfile.TemporaryDirectory(prefix='lp-native-wave2-') as tmp:
        p=Path(tmp)/('lesson'+suffix);p.write_text(program,encoding='utf8')
        extra={}
        def invoke(args):
            return subprocess.run(args,cwd=tmp,capture_output=True,text=True,encoding='utf8',errors='strict',check=True,timeout=90)
        if lang in ('C','C++'):
            node=overrides.get('node') or shutil.which('node')
            if not node or not Path(node).is_file():raise RuntimeError('node WASM runtime unavailable')
            node=str(Path(node).resolve());wasm=Path(tmp)/'lesson.wasm'
            invoke([runtime,'cc' if lang=='C' else 'c++','-target','wasm32-freestanding','-nostdlib','-Wl,--no-entry','-Wl,--export=phase','-O2',str(p),'-o',str(wasm)])
            runner=Path(tmp)/'runner.cjs';runner.write_text("const fs=require('fs');WebAssembly.instantiate(fs.readFileSync(process.argv[2])).then(({instance})=>console.log(JSON.stringify(Array.from({length:"+str(frames)+"},(_,i)=>instance.exports.phase(i)))))",encoding='utf8')
            cp=invoke([node,str(runner),str(wasm)]);values=json.loads(cp.stdout)
            extra={'wasm_sha256':sha(wasm),'runner_sha256':sha(runner),'consumer_sha256':sha(node)}
        else:
            cp=invoke([runtime,*(['run'] if lang=='Zig' else []),str(p)])
            values=[float(x) for x in (cp.stderr if lang=='Zig' else cp.stdout).splitlines() if x.strip()]
        values=validate(values,frames,0,1)
        result={'schema':'living-pen.native-lesson.v1','lesson':name,'language':lang,'channel':channel,'frames':frames,'values':values,'program_sha256':sha(p),'runtime_sha256':sha(runtime),'native_execution':True,'fallback':False,**extra}
        result['curve_sha256']=hashlib.sha256(json.dumps(values,separators=(',',':')).encode()).hexdigest()
        return result

def scene(receipts,frame,disabled=None):
    """Seven distinct visible channels in one original shoreline teacher drawing."""
    if set(receipts)!=set(SPECS):raise ValueError('complete seven-worker set required')
    if len({r['frames'] for r in receipts.values()})!=1:raise ValueError('mismatched timelines')
    if disabled is not None and disabled not in SPECS:raise ValueError('unknown disabled worker')
    vals={}
    for n,r in receipts.items():
        v=r['values'];validate(v,r['frames'],0,1)
        if r['lesson']!=n or r['language']!=SPECS[n][0] or r['channel']!=SPECS[n][3] or r.get('native_execution') is not True or r.get('fallback') is not False or hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()!=r['curve_sha256']:raise ValueError('invalid receipt')
        if type(frame) is not int or not 0<=frame<len(v):raise ValueError('frame out of range')
        vals[n]=0 if n==disabled else v[frame]
    s=[]
    def line(p,w=3,c=(53,61,78)):s.append({'points':p,'width':w,'rgb':list(c),'pressure':.9})
    def oval(x,y,rx,ry,c):
        line([(x+rx*math.cos(i*math.tau/32),y+ry*math.sin(i*math.tau/32)) for i in range(33)],3,c)
    # Sun/sky grade and foam crest height.
    oval(.78,.19,.075,.075,(240,round(186-75*vals['grade']),89))
    for j in range(6):
        y=.60+j*.042;line([(.05+i*.07,y+.013*vals['foam']*math.sin(i*1.4+j)) for i in range(13)],2,(65,139,161))
    # Fish outline and tail fan.
    oval(.70,.54,.075,.035,(53,113,126))
    line([(.625,.54),(.57,.51-.04*vals['fin']),(.59,.54),(.57,.57+.04*vals['fin']),(.625,.54)],3,(53,113,126))
    # Original schematic character and quadruped, distinct body-lift channels.
    y=.61-.08*vals['dodge'];oval(.25,y-.18,.045,.052,(91,59,48))
    line([(.25,y-.12),(.25,y),(.18,y+.12),(.25,y),(.31,y+.12)],4,(112,75,58))
    line([(.25,y-.09),(.35,y-.04),(.43,y-.14)],3,(112,75,58))
    z=.78-.08*vals['pounce'];oval(.76,z-.06,.10,.045,(162,104,55));oval(.65,z-.095,.052,.057,(162,104,55))
    for x in (.69,.79,.84):line([(x,z-.03),(x-.02,z+.055)],3,(162,104,55))
    # Independent dust at two event locations; opacity is represented by pigment density.
    for name,x0 in [('dust',.22),('impact',.76)]:
        v=vals[name]
        for j in range(5):oval(x0+.022*j-.045,.88-j*.007,.009+.009*v,.006+.005*v,(round(245-80*v),round(232-82*v),round(205-73*v)))
    return {'width':480,'height':640,'anchors':{},'strokes':s}

def register(actions):
    import argparse
    p=actions.add_parser('native-wave2',help='Seven original native workers and scene study')
    p.add_argument('lesson',choices=['list','scene',*SPECS]);p.add_argument('--frames',type=int,default=72)
    p.add_argument('--runtime',action='append',default=[],help='trusted local executable override: NAME=PATH')
    p.add_argument('--receipts',type=Path);p.add_argument('--frame',type=int,default=0)
    p.add_argument('--out',type=Path);p.add_argument('--approve-write',action='store_true')
    def handle(a):
        try:
            if a.out and (not a.approve_write or a.out.exists() or a.out.suffix.lower()!='.json'):raise ValueError('approved new JSON required')
            profiles=dict(x.split('=',1) for x in a.runtime)
            if set(profiles)-{r[1] for r in SPECS.values()}-{'node'}:raise ValueError('unknown runtime')
            if a.lesson=='scene':
                if not a.receipts or a.receipts.stat().st_size>2_000_000:raise ValueError('bounded receipt JSON required')
                data=scene(json.loads(a.receipts.read_text(encoding='utf-8-sig')),a.frame);compile_plan(**data)
            else:
                data=[{'lesson':n,'language':s[0],'channel':s[3]} for n,s in SPECS.items()] if a.lesson=='list' else run(a.lesson,a.frames,profiles)
            if a.out:
                with a.out.open('x',encoding='utf8') as f:json.dump(data,f,indent=2)
            else:print(json.dumps(data,indent=2))
            return 0
        except (ValueError,OSError,RuntimeError,subprocess.SubprocessError) as e:
            print(json.dumps({'ok':False,'error':str(e)}));return 1
    p.set_defaults(ext_func=handle)
