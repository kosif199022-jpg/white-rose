"""Explicit local Red Rose bridge: no cloning, installs, uploads or arbitrary commands."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

TOOLS = ('python','node','ruby','go','java','zig','gcc','g++','rustc','dotnet','blender','godot','ffmpeg','ffprobe','resvg','rsvg-convert','nim','julia','lua','raku','dart','processing-java')
FEATURES = {
 'drawing':'living_pen/strokes.py', 'magic_ink':'living_pen/magic_ink.py',
 'reference':'living_pen/reference_reconstruction_v3.py',
 'disney':'living_pen/disney_study.py', 'acting':'living_pen/disney_acting.py',
 'languages':'living_pen/language_curriculum_107.json',
 'workforce':'living_pen/workforce_catalog.py','repaint':'living_pen/video_repaint.py',
 'dua_playbook':'references/DUA_REELS_PLAYBOOK.md','dua_gate':'rose_dua_gate_v69.py',
 'dua_fast':'scripts/dua_fast.py','dua_outro':'scripts/dua_outro.py',
 'dua_audio':'agent/dua_audio/dua_audio.py','couple_motion':'agent/couple_motion/gen.py',
 'font_shape':'font_shape_v38.py','montage':'rose_montage_v65.py',
 'motion_capture':'rose_motion_capture_v57.py','motion_replay':'rose_motion_replay_v58.py',
 'metacognition':'rose_metacognition_v54.py','knowledge':'rose_knowledge_v67.py',
 'source_preflight':'rose_source_preflight_v60.py','studio':'studio_fusion_v61.py',
}
LESSONS=('cast','blink','gust','splash','camera')

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def _contained(root, p):
    p=Path(p).resolve()
    if not p.is_relative_to(root.resolve()):raise ValueError('path outside approved root')
    return p

def source_root(path):
    p=Path(path).expanduser().resolve()
    if (p/'red-rose'/'rose.py').is_file():p=p/'red-rose'
    if not (p/'rose.py').is_file() or not (p/'living_pen'/'cli.py').is_file():
        raise ValueError('explicit local Red Rose checkout required')
    for relative in ('rose.py','living_pen/cli.py'):_contained(p,p/relative)
    return p

def _run(root,args,timeout=120):
    env=os.environ.copy()
    env.pop('PYTHONPATH',None);env['PYTHONUTF8']='1';env['PYTHONDONTWRITEBYTECODE']='1'
    p=subprocess.run([sys.executable,'-X','utf8',str(_contained(root,root/'rose.py')),*args],
        cwd=root,env=env,capture_output=True,text=True,encoding='utf8',errors='strict',
        timeout=timeout,check=True)
    if len(p.stdout)>4_000_000:raise ValueError('response exceeds budget')
    return p.stdout

def capability_rows(root):
    rows=json.loads(_run(root,['capabilities']))
    if not isinstance(rows,list) or not all(isinstance(r,dict) and isinstance(r.get('id'),str) for r in rows):
        raise ValueError('unexpected capability registry')
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('duplicate capability IDs')
    return {r['id']:r for r in rows}

def audit(source,engine=None):
    src=source_root(source);dst=source_root(engine or Path(__file__).resolve().parents[1])
    a,b=capability_rows(src),capability_rows(dst)
    features={}
    for name,rel in FEATURES.items():
        x=_contained(src,src/rel);y=_contained(dst,dst/rel)
        features[name]={'source_present':x.is_file(),'standalone_present':y.is_file(),
            'same_sha256':x.is_file() and y.is_file() and digest(x)==digest(y)}
    return {'schema':'kosif.local-fusion.v1','source_registry':len(a),'standalone_registry':len(b),
        'source_only_ids':sorted(a.keys()-b.keys()),'standalone_only_ids':sorted(b.keys()-a.keys()),
        'shared_ids':len(a.keys()&b.keys()),'source_ready_flags':sum(r.get('ready') is True for r in a.values()),
        'standalone_ready_flags':sum(r.get('ready') is True for r in b.values()),
        'features':features,'tools_on_path':{n:bool(shutil.which(n)) for n in TOOLS},
        'qualification':'registry and presence only; not production proof'}

def lesson(source,name,frames=72):
    if name not in LESSONS or type(frames) is not int or not 16<=frames<=720:raise ValueError('invalid lesson')
    src=source_root(source)
    with tempfile.TemporaryDirectory(prefix='lp-bridge-') as tmp:
        p=Path(tmp)/'curve.json'
        _run(src,['pen','language-lesson',name,'--frames',str(frames),'--out',str(p),'--approve-write'])
        data=json.loads(p.read_text(encoding='utf8'))
        values=data.get('values',[])
        if data.get('native_execution') is not True or data.get('fallback') is not False or data.get('lesson')!=name or not isinstance(values,list) or len(values)!=frames or not all(type(v) in (int,float) and math.isfinite(v) for v in values) or max(values)-min(values)<.1 or hashlib.sha256(json.dumps(values,separators=(',',':')).encode()).hexdigest()!=data.get('curve_sha256'):
            raise ValueError('native lesson receipt invalid')
        return {'source_entry_sha256':digest(src/'rose.py'),'receipt':data}

def dua_check(source, job):
    src=source_root(source);p=Path(job).resolve(strict=True)
    if p.suffix.lower()!='.json' or not p.is_file() or p.stat().st_size>8*1024*1024:raise ValueError('local dua JSON required')
    result=json.loads(_run(src,['dua-gate','check',str(p)]))
    if result.get('ok') is False:raise ValueError('source gate rejected job')
    return {'gate_sha256':digest(src/'rose_dua_gate_v69.py'),'source_gate_passed':True,'visual_review_required':True,'rights_review_required':True}

def production_evidence(workspace,manifest):
    root=Path(workspace).resolve();p=_contained(root,manifest)
    if p.stat().st_size>2_000_000:raise ValueError('manifest too large')
    obj=json.loads(p.read_text(encoding='utf-8-sig'));rows=obj['results']
    if not isinstance(rows,dict) or len(rows)>200:raise ValueError('invalid receipt set')
    checked={}
    for name,row in rows.items():
        try:
            if not isinstance(row,dict) or row.get('fresh') is not True or row.get('exit_code')!=0 or row.get('name')!=name:raise ValueError('invalid identity')
            for key in ('program','artifact'):
                file=_contained(root,row[key]);expected=row[key+'_sha256']
                if not re.fullmatch('[a-f0-9]{64}',expected) or digest(file)!=expected:raise ValueError('hash mismatch')
            checked[name]='verified_files'
        except (ValueError,OSError,KeyError,TypeError):checked[name]='failed'
    return {'count':len(checked),'verified_files':sum(v=='verified_files' for v in checked.values()),
        'results':checked,'qualification':'artifact integrity only; no execution, runtime identity or scene contribution certification'}

def register(actions):
    p=actions.add_parser('kosif-fusion',help='Local Red Rose capability bridge and native evidence audit')
    p.add_argument('mode',choices=['audit','lesson','evidence','dua-check'])
    p.add_argument('--source',type=Path);p.add_argument('--lesson',choices=LESSONS)
    p.add_argument('--frames',type=int,default=72);p.add_argument('--workspace',type=Path)
    p.add_argument('--job',type=Path);p.add_argument('--manifest',type=Path);p.add_argument('--approve-write',action='store_true')
    def handle(a):
        try:
            if a.mode=='audit':
                if not a.source:raise ValueError('--source required')
                result=audit(a.source)
            elif a.mode=='lesson':
                if not a.approve_write:return 3
                if not a.source or not a.lesson:raise ValueError('--source and --lesson required')
                result=lesson(a.source,a.lesson,a.frames)
            elif a.mode=='dua-check':
                if not a.source or not a.job:raise ValueError('--source and --job required')
                result=dua_check(a.source,a.job)
            else:
                if not a.workspace or not a.manifest:raise ValueError('--workspace and --manifest required')
                result=production_evidence(a.workspace,a.manifest)
            print(json.dumps(result,ensure_ascii=False,indent=2));return 0
        except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError) as exc:
            print(json.dumps({'ok':False,'error':type(exc).__name__}));return 1
    p.set_defaults(ext_func=handle)
