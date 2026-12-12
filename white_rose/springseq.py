"""
بوابة عقد كوريغرافيا النوابض حتمية الإطارات
(film.springseq).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``springseq`` في القلم الحي: تركيبة حتمية
الإطارات بعرض/ارتفاع/معدل/مدة إطارات معلنة
وuses_random وuses_wall_clock باطلتان، وتسلسلات تبلط
التركيبة بدقة الإطار مصنفة
reveal/kenburns/caption/lower_third/kinetic/broll
وتسلسل بلا وسم يحذّر، وكل تسلسل يعلن نابضه تخميدًا
وصلابة وكتلة في المدى وتدرّجًا يناسب داخل التسلسل
واستيفاءً مثبّتًا من الطرفين وقيمة النابض عند إطار
تُحسب هنا بمعادلة المذبذب المخمّد لا تُعلن، وحلقة
تصيير–فحص–إصلاح: مسودة مبصومة وإطار مفحوص واحد على
الأقل لكل تسلسل وكل إصلاح مطبّق وبصمة نهائية تختلف
عن المسودة عند وجود إصلاحات ومعتمدة، وتعليقات
متزامنة الكلمات داخل تسلسلها مفحوصة التزامن تغطي نصف
الإطارات على الأقل وتعليق سريع يحذّر، وطبقات
grade/grain/kenburns/vignette معلنة الرخصة وحبيبات
فوق 0.05 تحذّر، وجهارة ‎-16..-14 LUFS وقمة ‎-1 على
الأكثر وتصدير MP4 مبصوم بمقاس التركيبة وتحقق إطارات
وبصمة وقائمة، ومجسّات {frame, expect_sequence} تتحقق
ضد الحالة المحسوبة وحالة أي إطار حتمية ومُجزّأة.
نموذج haidrrrry/claude-remotion-skill مدروس منها
(MIT موثقة ببحث ويب 2026-12-12 كما دوّنها القلم،
1718 نجمة؛ مهارة وكيل لموشن جرافيك Remotion: نوابض
وكوريغرافيا متدرجة وتدرجات لون وحبيبات فيلم وKen
Burns وتعليقات متزامنة الكلمات وتصميم صوت وحلقة
إلزامية تصيير ثم فحص إطارات ثم إصلاح ثم إعادة تصيير؛
عقد فقط، المضيف ووكيله وRemotion ومُصيِّره خارجًا) —
لا كود ولا نص مضمّن، ولا يُدّعى أن المضيف أو
Remotion شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛ بحث
springseq وclaude-remotion في white_rose لم يجد
شيئًا): ``film.showreel`` التقاط إطارات،
و``film.springcam`` كاميرا نابضة،
و``film.springseg`` مقاطع نابضة؛ لا شيء قبلها ربط
معلمات نابض/تدرّج/تثبيت لكل تسلسل بحلقة إصلاح إطارات
مفحوصة وبصمة نهائية متغيرة في بوابة واحدة.

- :func:`springseq_spring_value` قيمة النابض عند
إطار. - :func:`springseq_compile` تجميع العقد. -
:func:`springseq_at` حالة التركيبة عند إطار. -
:func:`springseq_png_bytes` ورقة تسلسلات PNG. -
:func:`springseq_svg_text` أشرطة تسلسلات SVG. -
:func:`springseq_chapters_text` فصول التسلسلات. -
:func:`springseq_manifest_text` بيان النوابض. -
:func:`springseq_export_json_text` تصدير JSON. -
:func:`springseq_export_csv_text` تصدير CSV. -
البوابة
``springseq_plan/check/report/text/coverage`` تحكم
على الحزمة {board, licence, title, composition,
sequences, review, captions, layers, audio, exports,
verification, probes, rendered, status, accepted}
بثماني ضمانات. الإعفاءات بكود دقيق + سبب. الفحص
مربوط بمصنع ``gate_check_fn`` المشترك (تدقيق القلم
198).

حد صريح: مضيف haidrrrry/claude-remotion-skill (MIT
كما دوّنها القلم، عقد فقط) ووكيله وRemotion
ومُصيِّره يبقون خارجًا؛ البوابة تجمّع وتقيّم وتحكم
هنا محليًا.
"""

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import gate_text_fn as _gate_text_fn
from .gate_report import \
    gate_apply_accepted as _gate_apply_accepted
from .gate_report import \
    gate_evaluate as _gate_evaluate
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named

CAPABILITY = "film.springseq"

SPRINGSEQ_GUARANTEES = (('declared', 'title and contract-only licence declared; a claimed non-contract licence blocks'), ('composition', 'composition is frame-deterministic: width/height/fps/duration_frames declared, uses_random and uses_wall_clock false'), ('sequences', 'sequences tile the composition frame-exact, kinded reveal/kenburns/caption/lower_third/kinetic/broll; unlabelled warns'), ('springs', 'every sequence declares spring damping/stiffness/mass in range, stagger fits inside the sequence, interpolation clamped both sides; spring value at a frame is computed, not declared'), ('review', 'render-inspect-fix loop: hashed draft, at least one inspected frame per sequence, every fix applied, final hash differs from draft when fixes exist, approved'), ('captions', 'word-synced captions inside their sequence, sync_checked, covering at least half the frames; fast captions warn'), ('layers', 'grade/grain/kenburns/vignette layers licence-declared; grain above 0.05 warns'), ('ship', 'loudness -16..-14 LUFS peak<=-1, hashed mp4 at composition size, verification frames/hash/checklist, probes'))
SPRINGSEQ_STATUSES = ('completed', 'failed')
SPRINGSEQ_MAX_ITEMS = 65536
SPRINGSEQ_KINDS = ('reveal', 'kenburns', 'caption', 'lower_third', 'kinetic', 'broll')
SPRINGSEQ_LAYER_KINDS = ('grade', 'grain', 'kenburns', 'vignette')

def _springseq_loose_num(value, default=None):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default

def _springseq_num(v, w):
    return _gate_num_finite_named(v, w)

def _springseq_sha(v):
    return isinstance(v, str) and len(v) == 64 and all((c in '0123456789abcdef' for c in v.lower()))

def springseq_spring_value(spring, frame, fps):
    """Damped-oscillator step response at *frame* (0 at frame 0,
 settling to 1; under-damped springs overshoot)."""
    import math as _m
    d = float(spring['damping'])
    k = float(spring['stiffness'])
    m = float(spring['mass'])
    t = max(frame, 0) / float(fps)
    wn = _m.sqrt(k / m)
    z = d / (2 * _m.sqrt(k * m))
    if z < 1:
        wd = wn * _m.sqrt(1 - z * z)
        return 1 - _m.exp(-z * wn * t) * (_m.cos(wd * t) + z * wn / wd * _m.sin(wd * t))
    return 1 - _m.exp(-wn * t) * (1 + wn * t)

def _springseq_state(req, frame):
    seq = [r for r in req['sequences'] if r['start_frame'] <= frame < r['start_frame'] + r['duration_frames']]
    r = seq[0] if seq else None
    cap = [c['text'] for c in req['captions'] if c['start_frame'] <= frame < c['end_frame']]
    local = frame - r['start_frame'] if r else 0
    started = 0
    if r:
        started = sum((1 for i in range(r['items']) if local >= i * r['stagger_frames']))
    import hashlib as _h, json as _j
    out = {'frame': frame, 'sequence': r['id'] if r else None, 'local_frame': local, 'spring_value': round(springseq_spring_value(r['spring'], local, req['composition']['fps']), 6) if r else None, 'items_started': started, 'caption': cap[0] if cap else None}
    out['sha256'] = _h.sha256(_j.dumps(out, sort_keys=True).encode()).hexdigest()
    return out

def springseq_compile(title, composition, sequences, review, captions=None, layers=None, audio=None, exports=None, verification=None, probes=None):
    """Compile a frame-deterministic spring choreography contract.
 Raises ValueError on malformed shapes; semantic violations
 land in ``stats``."""
    import hashlib as _h, json as _j
    if not str(title or '').strip():
        raise ValueError('springseq title required')
    for n, v in (('sequences', sequences), ('captions', captions), ('layers', layers), ('exports', exports), ('probes', probes)):
        if v is not None and (not isinstance(v, list)):
            raise ValueError('springseq %s must be a list' % n)
        if isinstance(v, list) and len(v) > SPRINGSEQ_MAX_ITEMS:
            raise ValueError('springseq %s too large' % n)
    comp = composition if isinstance(composition, dict) else {}
    bad_comp = []
    try:
        width = int(_springseq_num(comp.get('width'), 'width'))
        height = int(_springseq_num(comp.get('height'), 'height'))
        fps = _springseq_num(comp.get('fps'), 'fps')
        frames = int(_springseq_num(comp.get('duration_frames'), 'duration_frames'))
    except Exception:
        width = height = frames = 0
        fps = 0
    if width <= 0 or height <= 0 or fps <= 0 or (frames <= 0) or (comp.get('uses_random') is not False) or (comp.get('uses_wall_clock') is not False) or (not str(comp.get('id') or '').strip()):
        bad_comp.append('composition')
    comp_row = {'id': str(comp.get('id') or ''), 'width': width, 'height': height, 'fps': fps, 'duration_frames': frames, 'uses_random': comp.get('uses_random') is True, 'uses_wall_clock': comp.get('uses_wall_clock') is True}
    rows = []
    bad = []
    dup = []
    unlabelled = []
    bad_spring = []
    bad_stagger = []
    unclamped = []
    seen = set()
    for row in sequences or []:
        if not isinstance(row, dict) or not str(row.get('id') or '').strip() or row.get('kind') not in SPRINGSEQ_KINDS:
            bad.append(str(row.get('id')) if isinstance(row, dict) else repr(row))
            continue
        try:
            start = int(_springseq_num(row.get('start_frame'), 'start_frame'))
            dur = int(_springseq_num(row.get('duration_frames'), 'duration_frames'))
            stagger = int(_springseq_num(row.get('stagger_frames', 0), 'stagger_frames'))
            items = int(_springseq_num(row.get('items', 1), 'items'))
        except Exception:
            bad.append(row['id'])
            continue
        if start < 0 or dur <= 0 or stagger < 0 or (items < 1):
            bad.append(row['id'])
            continue
        if row['id'] in seen:
            dup.append(row['id'])
            continue
        seen.add(row['id'])
        sp = row.get('spring') if isinstance(row.get('spring'), dict) else {}
        try:
            damping = _springseq_num(sp.get('damping'), 'damping')
            stiffness = _springseq_num(sp.get('stiffness'), 'stiffness')
            mass = _springseq_num(sp.get('mass'), 'mass')
        except Exception:
            damping = stiffness = mass = 0
        if not (0 < damping <= 200 and 0 < stiffness <= 1000 and (0 < mass <= 10)):
            bad_spring.append(row['id'])
        if stagger * (items - 1) >= dur:
            bad_stagger.append(row['id'])
        if row.get('clamp_left') is not True or row.get('clamp_right') is not True:
            unclamped.append(row['id'])
        if not str(row.get('label') or '').strip():
            unlabelled.append(row['id'])
        rows.append({'id': row['id'], 'start_frame': start, 'duration_frames': dur, 'kind': row['kind'], 'label': str(row.get('label') or ''), 'spring': {'damping': damping, 'stiffness': stiffness, 'mass': mass}, 'stagger_frames': stagger, 'items': items, 'clamp_left': row.get('clamp_left') is True, 'clamp_right': row.get('clamp_right') is True})
    rows.sort(key=lambda r: r['start_frame'])
    tiling = []
    cursor = 0
    for r in rows:
        if r['start_frame'] != cursor:
            tiling.append(r['id'])
        cursor = r['start_frame'] + r['duration_frames']
    if cursor != frames:
        tiling.append('end')
    rev = review if isinstance(review, dict) else {}
    inspected = rev.get('inspected_frames') if isinstance(rev.get('inspected_frames'), list) else []
    fixes = rev.get('fixes') if isinstance(rev.get('fixes'), list) else []
    uninspected = [r['id'] for r in rows if not any((isinstance(f, (int, float)) and r['start_frame'] <= f < r['start_frame'] + r['duration_frames'] for f in inspected))]
    bad_review = []
    if not _springseq_sha(rev.get('draft_sha256')) or not _springseq_sha(rev.get('final_sha256')):
        bad_review.append('hash')
    if any((not isinstance(f, dict) or f.get('applied') is not True or (not str(f.get('note') or '').strip()) for f in fixes)):
        bad_review.append('fixes')
    if fixes and rev.get('draft_sha256') == rev.get('final_sha256'):
        bad_review.append('unchanged')
    if rev.get('approved') is not True:
        bad_review.append('approved')
    cap_rows = []
    cap_outside = []
    cap_unsynced = []
    fast = []
    covered = 0
    by_id = {r['id']: r for r in rows}
    for c in captions or []:
        if not isinstance(c, dict):
            cap_outside.append(repr(c))
            continue
        try:
            s = int(_springseq_num(c.get('start_frame'), 'caption start'))
            e = int(_springseq_num(c.get('end_frame'), 'caption end'))
        except Exception:
            cap_outside.append(str(c.get('text')))
            continue
        seq = by_id.get(c.get('sequence'))
        if not seq or e <= s or s < seq['start_frame'] or (e > seq['start_frame'] + seq['duration_frames']) or (not str(c.get('text') or '').strip()):
            cap_outside.append(str(c.get('text') or c.get('sequence')))
            continue
        if c.get('sync_checked') is not True:
            cap_unsynced.append(c['text'])
        words = len(str(c['text']).split())
        if fps and words / ((e - s) / fps) > 4:
            fast.append(c['text'])
        covered += e - s
        cap_rows.append({'start_frame': s, 'end_frame': e, 'sequence': c['sequence'], 'text': c['text'], 'sync_checked': c.get('sync_checked') is True})
    layer_rows = []
    bad_layers = []
    heavy_grain = []
    for lay in layers or []:
        if not isinstance(lay, dict) or lay.get('kind') not in SPRINGSEQ_LAYER_KINDS or (not str(lay.get('licence') or '').strip()):
            bad_layers.append(str(lay.get('id')) if isinstance(lay, dict) else repr(lay))
            continue
        if lay['kind'] == 'grain' and (_springseq_loose_num(lay.get('amount'), 0) or 0) > 0.05:
            heavy_grain.append(lay.get('id'))
        layer_rows.append({'id': lay.get('id'), 'kind': lay['kind'], 'licence': lay['licence'], 'amount': lay.get('amount')})
    bad_audio = []
    if not isinstance(audio, dict) or not -16 <= (_springseq_loose_num(audio.get('measured_lufs'), 99) or 99) <= -14 or (_springseq_loose_num(audio.get('true_peak_dbtp'), 99) or 99) > -1:
        bad_audio.append('audio')
    exp_rows = []
    bad_exports = []
    missing_mp4 = []
    for ex in exports or []:
        if not isinstance(ex, dict) or ex.get('kind') != 'mp4' or (not _springseq_sha(ex.get('sha256'))) or (ex.get('width') != width) or (ex.get('height') != height):
            bad_exports.append(str(ex.get('kind')) if isinstance(ex, dict) else repr(ex))
            continue
        exp_rows.append({'kind': 'mp4', 'sha256': ex['sha256'], 'width': width, 'height': height})
    if not exp_rows:
        missing_mp4.append('mp4')
    ver = verification if isinstance(verification, dict) else {}
    chk = ver.get('checklist') if isinstance(ver.get('checklist'), dict) else {}
    bad_ver = []
    if ver.get('verified') is not True or ver.get('frames') != frames or (not exp_rows) or (ver.get('sha256') != exp_rows[0]['sha256']) or any((chk.get(k) is not True for k in ('frames_inspected', 'captions_checked', 'audio_checked', 'deterministic'))):
        bad_ver.append('verification')
    probe_unknown = []
    probe_mismatch = []
    for pr in probes or []:
        if not isinstance(pr, dict) or not isinstance(pr.get('frame'), (int, float)) or (not 0 <= pr['frame'] < frames):
            probe_unknown.append(str(pr))
            continue
        hit = [r['id'] for r in rows if r['start_frame'] <= pr['frame'] < r['start_frame'] + r['duration_frames']]
        if not hit or hit[0] != pr.get('expect_sequence'):
            probe_mismatch.append(str(pr['frame']))
    stats = {'bad_composition': bad_comp, 'bad_sequences': bad, 'duplicate_sequences': dup, 'tiling': tiling, 'unlabelled': unlabelled, 'bad_spring': bad_spring, 'bad_stagger': bad_stagger, 'unclamped': unclamped, 'uninspected': uninspected, 'bad_review': bad_review, 'caption_outside': cap_outside, 'caption_unsynced': cap_unsynced, 'fast_captions': fast, 'bad_layers': bad_layers, 'heavy_grain': heavy_grain, 'bad_audio': bad_audio, 'bad_exports': bad_exports, 'missing_mp4': missing_mp4, 'bad_verification': bad_ver, 'probe_unknown': probe_unknown, 'probe_mismatches': probe_mismatch, 'sequences': len(rows), 'kinds': sorted({r['kind'] for r in rows}), 'inspected': len(inspected), 'fixes': len(fixes), 'caption_coverage': covered / frames if frames else 0}
    stats['ship_ready'] = not any((stats[k] for k in ('bad_composition', 'bad_sequences', 'duplicate_sequences', 'tiling', 'bad_spring', 'bad_stagger', 'unclamped', 'uninspected', 'bad_review', 'caption_outside', 'caption_unsynced', 'bad_layers', 'bad_audio', 'bad_exports', 'missing_mp4', 'bad_verification', 'probe_unknown', 'probe_mismatches'))) and stats['caption_coverage'] >= 0.5
    req = {'title': title, 'composition': comp_row, 'sequences': rows, 'review': {'draft_sha256': rev.get('draft_sha256'), 'final_sha256': rev.get('final_sha256'), 'inspected_frames': inspected, 'fixes': fixes, 'approved': rev.get('approved') is True}, 'captions': cap_rows, 'layers': layer_rows, 'audio': audio, 'exports': exp_rows, 'verification': verification, 'probes': probes or [], 'frames': frames, 'stats': stats}
    req['sha256'] = _h.sha256(_j.dumps(req, sort_keys=True, separators=(',', ':'), default=str).encode()).hexdigest()
    return req

def springseq_at(title, composition, sequences, review, frame, **kw):
    req = springseq_compile(title, composition, sequences, review, **kw)
    frame = int(_springseq_num(frame, 'frame'))
    if frame < 0 or frame >= req['frames']:
        raise ValueError('springseq frame %r outside the composition' % (frame,))
    return _springseq_state(req, frame)

def springseq_png_bytes(title, composition, sequences, review, **kw):
    import io as _io
    from PIL import Image, ImageDraw
    req = springseq_compile(title, composition, sequences, review, **kw)
    img = Image.new('RGB', (1100, 420), (24, 24, 32))
    d = ImageDraw.Draw(img)
    d.text((30, 16), 'springseq %s' % req['title'][:52], fill=(240, 240, 245))
    total = max(req['frames'], 1)
    cols = [(53, 165, 140), (233, 196, 106), (120, 160, 230), (220, 120, 140)]
    for i, r in enumerate(req['sequences']):
        x0 = 150 + 610 * r['start_frame'] / total
        x1 = 150 + 610 * (r['start_frame'] + r['duration_frames']) / total
        d.rectangle([x0, 50, x1, 76], fill=cols[i % 4])
        d.text((x0 + 3, 56), r['id'][:12], fill=(20, 20, 28))
        for f in range(r['start_frame'], r['start_frame'] + r['duration_frames'], max(1, r['duration_frames'] // 24)):
            v = springseq_spring_value(r['spring'], f - r['start_frame'], req['composition']['fps'])
            x = 150 + 610 * f / total
            d.point((x, 180 - 60 * v), fill=(180, 240, 200))
    for c in req['captions']:
        x0 = 150 + 610 * c['start_frame'] / total
        x1 = 150 + 610 * c['end_frame'] / total
        d.rectangle([x0, 220, x1, 246], fill=(233, 196, 106))
    st = req['stats']
    d.text((30, 280), 'sequences %d inspected %d fixes %d' % (st['sequences'], st['inspected'], st['fixes']), fill=(180, 240, 200))
    d.text((30, 310), 'frames %d captions %.0f%% sha %s' % (req['frames'], 100 * st['caption_coverage'], req['sha256'][:16]), fill=(180, 240, 200))
    b = _io.BytesIO()
    img.save(b, format='PNG')
    return b.getvalue()

def springseq_svg_text(title, composition, sequences, review, **kw):
    req = springseq_compile(title, composition, sequences, review, **kw)
    total = max(req['frames'], 1)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="300">', '<rect width="1100" height="300" fill="#181820"/>']
    for i, r in enumerate(req['sequences']):
        x = 150 + 610 * r['start_frame'] / total
        w = max(610 * r['duration_frames'] / total, 2)
        out.append('<rect x="%.1f" y="40" width="%.1f" height="30" fill="#35a58c"/><text x="%.1f" y="58" fill="#f0f0f5" font-size="11">%s</text>' % (x, w, x + 3, r['id']))
    st = req['stats']
    out.append('<text x="30" y="220" fill="#b4f0c8" font-size="13">springseq %s: %d sequences, %d frames, captions %.0f%%</text>' % (req['title'], st['sequences'], req['frames'], 100 * st['caption_coverage']))
    out.append('</svg>')
    return '\n'.join(out) + '\n'

def springseq_chapters_text(title, composition, sequences, review, **kw):
    req = springseq_compile(title, composition, sequences, review, **kw)
    return '\n'.join(['# springseq chapters: %s' % req['title']] + ['%d %s %s %s' % (r['start_frame'], r['id'], r['kind'], r['label']) for r in req['sequences']]) + '\n'

def springseq_manifest_text(title, composition, sequences, review, **kw):
    req = springseq_compile(title, composition, sequences, review, **kw)
    st = req['stats']
    return '\n'.join(['springseq manifest: %s' % req['title'], 'sequences: %d inspected: %d fixes: %d' % (st['sequences'], st['inspected'], st['fixes']), 'frames: %d' % req['frames'], 'sha256: %s' % req['sha256']] + ['export mp4 %s' % r['sha256'][:16] for r in req['exports']]) + '\n'

def springseq_export_json_text(title, composition, sequences, review, **kw):
    import json as _j
    return _j.dumps(springseq_compile(title, composition, sequences, review, **kw), indent=2, sort_keys=True) + '\n'

def springseq_export_csv_text(title, composition, sequences, review, **kw):
    req = springseq_compile(title, composition, sequences, review, **kw)
    return '\n'.join(['sequence,start_frame,duration_frames,kind,stagger_frames,items'] + ['%s,%d,%d,%s,%d,%d' % (r['id'], r['start_frame'], r['duration_frames'], r['kind'], r['stagger_frames'], r['items']) for r in req['sequences']]) + '\n'

def _springseq_kwargs(d):
    return {k: d.get(k) for k in ('captions', 'layers', 'audio', 'exports', 'verification', 'probes')}

def _springseq_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get('board') if isinstance(d, dict) else None
    if not isinstance(board, dict) or not str(board.get('name') or '').strip():
        add('springseq-board-undeclared', 'error', 'springseq name not declared', 'declare board {name}')
    if str(d.get('licence') or '').strip().lower() != 'contract-only':
        add('springseq-licence', 'error', 'licence %r is not contract-only (haidrrrry/claude-remotion-skill, MIT; spring choreography contract; house pattern contract-only, host/agent/Remotion/renderer outside, no code or text copied)' % (d.get('licence'),), 'declare contract-only; no code copied')
    rendered = d.get('rendered')
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = springseq_compile(d.get('title'), d.get('composition'), d.get('sequences'), d.get('review'), **_springseq_kwargs(d))
    except (ValueError, TypeError) as exc:
        add('springseq-invalid-input', 'error', str(exc), 'declare a springseq the compiler can hold', 'declared')
        proof = None
    if proof is not None:
        st = proof['stats']
        facts = {'sequences': st['sequences'], 'kinds': st['kinds'], 'inspected': st['inspected'], 'fixes': st['fixes'], 'frames': proof['frames'], 'caption_coverage': st['caption_coverage'], 'ship_ready': st['ship_ready']}
        checks = (('springseq-bad-composition', st['bad_composition'], 'composition not frame-deterministic', 'declare size/fps/frames, uses_random/wall_clock false', 'composition'), ('springseq-bad-sequence', st['bad_sequences'] or st['duplicate_sequences'], 'bad/duplicate sequences %s' % (st['bad_sequences'] + st['duplicate_sequences'],), 'unique kinded sequences', 'sequences'), ('springseq-tiling', st['tiling'], 'sequences do not tile: %s' % (st['tiling'],), 'tile the composition frame-exact', 'sequences'), ('springseq-bad-spring', st['bad_spring'], 'spring params out of range %s' % (st['bad_spring'],), 'damping 0-200 stiffness 0-1000 mass 0-10', 'springs'), ('springseq-bad-stagger', st['bad_stagger'], 'stagger overflows sequence %s' % (st['bad_stagger'],), 'last staggered item starts inside the sequence', 'springs'), ('springseq-unclamped', st['unclamped'], 'interpolation not clamped both sides %s' % (st['unclamped'],), 'clamp_left and clamp_right true', 'springs'), ('springseq-uninspected', st['uninspected'], 'sequences with no inspected frame %s' % (st['uninspected'],), 'inspect at least one frame per sequence', 'review'), ('springseq-bad-review', st['bad_review'], 'render-inspect-fix loop incomplete: %s' % (st['bad_review'],), 'hashed draft/final, fixes applied, final differs, approved', 'review'), ('springseq-caption-outside', st['caption_outside'], 'captions outside their sequence %s' % (st['caption_outside'],), 'caption inside the named sequence', 'captions'), ('springseq-caption-unsynced', st['caption_unsynced'], 'captions not word-sync checked %s' % (st['caption_unsynced'],), 'sync_checked true', 'captions'), ('springseq-bad-layer', st['bad_layers'], 'bad/unlicensed layers %s' % (st['bad_layers'],), 'kinded layers with declared licence', 'layers'), ('springseq-bad-audio', st['bad_audio'], 'loudness/peak off target', '-16..-14 LUFS, peak <= -1', 'ship'), ('springseq-bad-export', st['bad_exports'], 'bad exports %s' % (st['bad_exports'],), 'hashed mp4 at composition size', 'ship'), ('springseq-missing-mp4', st['missing_mp4'], 'no mp4 export', 'export the rendered mp4', 'ship'), ('springseq-unverified', st['bad_verification'], 'verification frames/hash/checklist incomplete', 'verify frames, hash and checklist', 'ship'), ('springseq-probe-unknown', st['probe_unknown'], 'probes outside the composition %s' % (st['probe_unknown'],), 'probe inside the composition', 'ship'), ('springseq-probe-mismatch', st['probe_mismatches'], 'probe mismatches %s' % (st['probe_mismatches'],), 'fix sequences or probe', 'ship'))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, 'error', msg, fix, stage)
        if st['caption_coverage'] < 0.5:
            add('springseq-caption-coverage', 'error', 'captions cover only %.0f%% of frames' % (100 * st['caption_coverage'],), 'caption at least half the frames', 'captions')
        if st['unlabelled']:
            add('springseq-unlabelled', 'warning', 'sequences without a label %s' % (st['unlabelled'],), 'label every sequence', 'sequences')
        if st['fast_captions']:
            add('springseq-fast-caption', 'warning', 'caption(s) over 4 words/s: %s' % (st['fast_captions'],), 'slow captions to reading speed', 'captions')
        if st['heavy_grain']:
            add('springseq-heavy-grain', 'warning', 'grain above 0.05 %s' % (st['heavy_grain'],), 'keep grain at or below 0.05', 'layers')
        if complete:
            if rendered != proof:
                add('springseq-rendered-mismatch', 'error', 'rendered springseq compile differs from springseq_compile output', 'ship springseq_compile(...) verbatim', 'ship')
            else:
                verified = True
    status = d.get('status', 'completed') if isinstance(d, dict) else 'completed'
    if status not in SPRINGSEQ_STATUSES:
        add('springseq-status-unknown', 'error', 'unknown status %r' % (status,), 'use completed or failed', 'declared')
    elif status == 'failed':
        add('springseq-output-failed', 'error', 'springseq marked failed', 'recompile the springseq; do not ship', 'declared')
    return (findings, complete, verified, facts)

def _springseq_apply_accepted(raw, accepted):
    return _gate_apply_accepted('springseq', raw, accepted, errors_first=True)

def _springseq_evaluate(d):
    return _gate_evaluate(_springseq_raw_findings, _springseq_apply_accepted, d)

def _springseq_normalise(d):
    return _gate_normalise(d, 'springseq', ('board', 'licence', 'title', 'composition', 'sequences', 'review'), _springseq_kwargs)

def springseq_plan(d):
    """Plan the springseq gate: board/licence/title/composition/
 sequences/review + captions/layers/audio/exports/
 verification/probes/rendered/status/accepted. Ready needs
 zero errors AND completeness AND verification."""
    return _gate_plan('springseq', _springseq_normalise, _springseq_evaluate, d)
springseq_check = _gate_check_fn('springseq', 'a', _springseq_evaluate, 'springseq_coverage', doc='تتحقق من قاموس :func:`springseq_plan`؛ النتائج تُشتق من جديد ولا تُوثق.')
springseq_report = _gate_report_fn('springseq', springseq_check, doc='نتيجة البوابة + عدّات لكل كود لقطعة واحدة.')
springseq_text = _gate_text_fn('springseq', springseq_check, doc='ملخص سطر واحد + سطر لكل نتيجة.')

def springseq_coverage():
    """Eight springseq guarantees, all enforced; Pen compiles the
 declared spring choreography itself, host/Remotion outside."""
    return _gate_coverage(SPRINGSEQ_GUARANTEES, [(g[0], 'covered', g[1][:60]) for g in SPRINGSEQ_GUARANTEES])


def _handler(payload):
    """حكم film.springseq على حزمة معلنة.

    بحمولة فيها title وcomposition وsequences وreview
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "springseq needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("composition") is None or bundle.get("sequences") is None or bundle.get("review") is None:
            raise ValueError(
                "springseq needs rendered, or "
                "title+composition+sequences+review")
        bundle["rendered"] = springseq_compile(
            bundle["title"], bundle["composition"],
            bundle["sequences"], bundle["review"],
            **_springseq_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = springseq_report(springseq_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد كوريغرافيا النوابض حتمية الإطارات محليًا: تركيبة بعرض/ارتفاع/معدل/مدة معلنة بلا عشوائية ولا ساعة حائط، وتسلسلات تبلطها بدقة الإطار مصنفة reveal/kenburns/caption/lower_third/kinetic/broll، ونابض كل تسلسل تخميد وصلابة وكتلة في المدى وتدرّج يناسب داخله واستيفاء مثبّت الطرفين وقيمة النابض عند إطار محسوبة بمعادلة المذبذب المخمّد، وحلقة تصيير–فحص–إصلاح بمسودة مبصومة وإطار مفحوص لكل تسلسل وإصلاحات مطبّقة وبصمة نهائية مختلفة ومعتمدة، وتعليقات متزامنة الكلمات داخل تسلسلها تغطي نصف الإطارات، وطبقات grade/grain/kenburns/vignette معلنة الرخصة، وجهارة \u200e-16..-14 LUFS وتصدير MP4 مبصوم بمقاس التركيبة وتحقق إطارات وبصمة، ومجسّات تسلسل عند إطار تتحقق ضد المحسوب، وورقة PNG وأشرطة SVG وفصول وبيان وتصدير JSON وCSV قبل الشحن (springseq claude-remotion-skill frame-deterministic spring choreography stagger clamp render inspect fix loop probes ship auditable)',
        'board{name}, licence, title, composition, sequences, review, captions?, layers?, audio?, exports?, verification?, probes?, rendered? | title+composition+sequences+review, accepted?'),
}
