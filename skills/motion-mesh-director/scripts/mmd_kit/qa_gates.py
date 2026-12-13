"""Render QA gates for StarParcel V6 (stdlib + ffmpeg/ffprobe only).

Sources (owner repos, original re-implementation):
- White Rose video_cadence + temporal_review: exact rational-fps PTS gate,
  freeze/flash/planned-cut detection.
- Maharat Al-Dua delivery_gate: audio packet-hash identity (stream-copy
  proof), framemd5 picture identity, black-frame rejection.
- Red Rose verify_media/reel_craft: exact frame count, full decode,
  faststart/moov order, audio MD5 via stream copy.
- Living Pen film_check subset: frozen/dead-time rules live in director.py.
"""
import hashlib, json, subprocess as sp
from fractions import Fraction

def _probe(path,extra=()):
    return json.loads(sp.check_output(
        ['ffprobe','-v','error',*extra,'-of','json',str(path)]))

def cadence(path,expected_fps=None,expected_frames=None):
    """Per-frame PTS vs exact rational fps; catches dup/drop/jitter."""
    data=_probe(path,['-select_streams','v:0','-show_frames',
                      '-show_entries','frame=pts_time'])
    pts=[float(f['pts_time']) for f in data.get('frames',[])]
    if len(pts)<2: return {'ok':False,'error':'<2 frames','frames':len(pts)}
    fps=Fraction(expected_fps).limit_denominator(1001) if expected_fps else \
        Fraction(len(pts)-1,1)/Fraction(pts[-1]-pts[0]).limit_denominator(10**6)
    step=1.0/float(fps); bad=[]; max_err=0.0
    for i,p in enumerate(pts):
        err=abs(p-(pts[0]+i*step))*1000; max_err=max(max_err,err)
        if err>1.0: bad.append(i)
    ok=not bad and (expected_frames is None or len(pts)==expected_frames)
    return {'ok':ok,'fps':str(fps),'frames':len(pts),'first_pts':pts[0],
            'max_cadence_error_ms':round(max_err,4),'bad_frame_indices':bad[:50],
            'bad_frame_count':len(bad),
            'frame_count_ok':expected_frames is None or len(pts)==expected_frames}

def _gray_frames(path,w=64,h=36):
    raw=sp.check_output(['ffmpeg','-v','error','-i',str(path),
        '-vf',f'scale={w}:{h},format=gray','-f','rawvideo','-'])
    n=w*h; return [raw[i:i+n] for i in range(0,len(raw)-n+1,n)]

def temporal(path,planned_cuts=(),fps=48,freeze_s=0.5,cut_thresh=18.0):
    """Frame-diff review: freezes, single-frame flashes, cut detection."""
    frames=_gray_frames(path)
    if len(frames)<2: return {'ok':False,'error':'<2 frames','frames':len(frames)}
    deltas=[]
    for a,b in zip(frames,frames[1:]):
        deltas.append(sum(abs(x-y) for x,y in zip(a,b))/len(a))
    events=[]; detected=set()
    for i,d in enumerate(deltas,start=1):
        if d>=cut_thresh:
            kind='planned_cut_detected' if any(abs(i-c)<=1 for c in planned_cuts) \
                else 'unplanned_cut_suspected'
            events.append({'kind':kind,'frame':i,'seconds':round(i/fps,6),
                           'mean_delta':round(d,3)})
            detected.update(c for c in planned_cuts if abs(i-c)<=1)
    freezes=[]; run=0
    for i,d in enumerate(deltas,start=1):
        run=run+1 if d<0.05 else 0
        if run==int(freeze_s*fps):
            freezes.append({'start_frame':i-run,'seconds':round((i-run)/fps,3)})
    flashes=[i for i in range(1,len(deltas))
             if deltas[i-1]>=cut_thresh and deltas[i]>=cut_thresh]
    black=[i for i,f in enumerate(frames) if sum(f)/len(f)<2.0]
    flat=[i for i,f in enumerate(frames)
          if max(f)-min(f)<3 and sum(f)/len(f)>=2.0]
    return {'ok':not black and len(detected)==len(planned_cuts),
            'frames':len(frames),'peak_mean_delta':round(max(deltas),3),
            'events':events,'freezes':freezes,'flash_frames':flashes,
            'black_frames':black,'flat_frames':flat,
            'planned_cuts_not_detected':[c for c in planned_cuts if c not in detected],
            'visual_review_required':True}

def audio_packets(path):
    data=_probe(path,['-select_streams','a:0','-show_packets',
        '-show_entries','packet=pts_time,duration_time','-show_data_hash','sha256'])
    return [(p.get('pts_time'),p.get('duration_time'),p.get('data_hash'))
            for p in data.get('packets',[])]

def audio_stream_copy_proof(source,output):
    """Packet-for-packet identity of compressed audio (true stream copy)."""
    a,b=audio_packets(source),audio_packets(output)
    ha=[x[2] for x in a]; hb=[x[2] for x in b]
    return {'ok':ha==hb and bool(ha),'source_packets':len(a),
            'output_packets':len(b),
            'sha256_of_packet_hashes':hashlib.sha256(''.join(h or '' for h in hb).encode()).hexdigest()}

def audio_md5_streamcopy(path):
    out=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a',
                         '-c','copy','-f','md5','-']).decode().strip()
    return out.split('=')[-1]

def frame_md5s(path):
    out=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:v',
                         '-f','framemd5','-']).decode()
    return [ln.rsplit(',',1)[-1].strip() for ln in out.splitlines()
            if ln and not ln.startswith('#')]

def container(path):
    data=_probe(path,['-count_frames','-show_streams','-show_format'])
    v=next(s for s in data['streams'] if s['codec_type']=='video')
    a=next((s for s in data['streams'] if s['codec_type']=='audio'),None)
    with open(path,'rb') as fh: head=fh.read(1<<20)
    moov,mdat=head.find(b'moov'),head.find(b'mdat')
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
    with open(path,'rb') as fh: digest=hashlib.sha256(fh.read()).hexdigest()
    return {'width':v['width'],'height':v['height'],'codec':v['codec_name'],
            'pix_fmt':v.get('pix_fmt'),'frames':int(v['nb_read_frames']),
            'fps':str(Fraction(v['avg_frame_rate'])),
            'audio_codec':a['codec_name'] if a else None,
            'duration_s':float(v['duration']),
            'faststart_moov_before_mdat':0<=moov<mdat if mdat>=0 else None,
            'full_decode_ok':True,
            'sha256':digest}

def full_qa(path,expected_fps=None,expected_frames=None,planned_cuts=(),
            audio_source=None):
    fps=expected_fps or 48
    report={'container':container(path),
            'cadence':cadence(path,expected_fps,expected_frames),
            'temporal':temporal(path,planned_cuts,fps)}
    if audio_source:
        report['audio_stream_copy']=audio_stream_copy_proof(audio_source,path)
        report['audio_md5_match']=audio_md5_streamcopy(audio_source)==audio_md5_streamcopy(path)
    report['ok']=report['cadence']['ok'] and report['temporal']['ok'] and \
        report.get('audio_stream_copy',{'ok':True})['ok']
    return report
