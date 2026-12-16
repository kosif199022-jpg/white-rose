"""Deterministic bounded planner over reviewed local handlers only."""
from . import temporal_review
from . import auditrisk,tbtrend,acctree,exactredraw,renderfleet,basmastamp,workforceprobe,directplan,skillgraph,msgqueue,book_rules,htmltl,motionpack,truedoc,coedit,txedit,leasecut,fcpbridge,edljson,movelib,soundcut,showreel,samplecut,springseq,barcut,motionstack,toonpose,shortpack,flipbook,sourcecarry,twocut,clipgrid,clipchat,seamstack,stagegate,lanequeue,shipflow,skillroute,stylecut,subloom,shotstack,layerrig,conformrig,silkmesh,gxinspect,twogate,meshdirector,comicdrama,hubboard,wordsect,packcheck,layoutaudit,sourcefreeze,frameclock,scenetype,onepage,sketchloop,noteforge,weftcut,glyphflip,clayset,clayscript,tweenflow,tiltstage,partpose,patchsmith,snapforge,semapix,atlaspack,gridpix,capsuleclaim,tile47,pixforge,normlit,sheetstage,turnwarp,poselib,nineslice,hintmorph,pixstack,rowsheet,taggif,adplan,mockedit,talkhead,stagetime,editrun,bestcut,cutlist,tackdiff,threegate,beatgrid,mathtrack,isostory,actlock,keeplist,liveface,scrubqa,toontime,rigbridge,frameeval,codeframe,flabridge,beatweave,assetgrid,boardtable,axisline,boardclock,revdeck,stepbill,contmem,slatelog,scriptbreak,moviebarcode,shootcal,xsheet,gitboard,motionenergy,eventsfx,reelcue,stripboard,foleychamber,camdirector,blockingroom,claudepxl,bonedry,blockout,lensblock,onianvil,spookygroup,storycanvas,pincel,gridforge,cinedeck,pixvec,layerforge,framecap,vecavatar,wordsync,voiceprof,narrsync,bisub,subdub,tooncraft,inkstudio,textzoom,cursorloop,undostack,talkingcut,silencecut,winfollow,suggestzoom,clickcluster,lookspring,camkey,a11ytarget,edgesettle,activeregion,springseg,clickblock,settlezoom,elemzoom,caretzoom,tracklay,springcam,focuszone,recordly,openscreen,autokast,demoreel,aidemo,animatic,demostudio,vertfilm,liveboard,algostory,coordgrid,flowdesc,gridinspect,readback,snaplook,particles,stylecard,manimscene,pixelfx,audiofeat,shotcraft,blendermcp,rapier,feedback,scatter,poseguide,brushstudio,paintback,cosprite,inklayer,egwhisper,metroasr,tinyvoca,deadcode,cohereasr,ctcdecode,jaisasr,keylib,fusealign,darija,snapwords,pgrid,subalign,phonepost,g2plattice,strokeir,glyphmorph, penfill, retake, doodla, foldkey, arabic_fold, kinetic_text, text_on_path, lyric_anchor, vad_gate, word_caption, wordcaps, rawi, fontstack, phoneme_timing, handtime, codeswitch, notation, cueseg, diactag, avsync, shapeoracle, auto_grade, grade_lut, arabic_spelling, caption_qa, font_qa, gates_cue_cinema, gates_sheet_sprite, drawing_craft, film_scenes, gates_delivery, gates_media, gates_morph, gates_motion, gates_story, advisor, approval_board, arabic_copy, arabic_justify, audit, audit_controls, beat_map, bg_rotation, cap_pack, character_camera, coa_map, collision, delivery_check, director, drawing, evidence_bundle, export_hd, film_plan, film_qa, film_render, font_match, font_metrics, fts_index, html_report, ink_sim, job_retry, kinetic_words, knowledge, layers, look, look_grade, lrc, lyric_layout, materiality, media, media_manifest, montage, motion_craft, pdf_text, period_close, permission_log, production, promo_mj, reader, reencode, reel_assemble, reel_render, rig_motion, render_tools, scene_history, shot_analysis, shot_board, template_catalog, video_analysis, visual, walk_cycle, wave_align, whiteboard_paint, word_track, filmstyles, blender_connect, languages

_EXTENSIONS=(auditrisk,tbtrend,acctree,exactredraw,renderfleet,basmastamp,workforceprobe,directplan,skillgraph,msgqueue,book_rules,htmltl,motionpack,truedoc,coedit,txedit,leasecut,fcpbridge,edljson,movelib,soundcut,showreel,samplecut,springseq,barcut,motionstack,toonpose,shortpack,flipbook,sourcecarry,twocut,clipgrid,clipchat,seamstack,stagegate,lanequeue,shipflow,skillroute,stylecut,subloom,shotstack,layerrig,conformrig,silkmesh,gxinspect,twogate,meshdirector,comicdrama,hubboard,wordsect,packcheck,layoutaudit,sourcefreeze,frameclock,scenetype,onepage,sketchloop,noteforge,weftcut,glyphflip,clayset,clayscript,tweenflow,tiltstage,partpose,patchsmith,snapforge,semapix,atlaspack,gridpix,capsuleclaim,tile47,pixforge,normlit,sheetstage,turnwarp,poselib,nineslice,hintmorph,pixstack,rowsheet,taggif,adplan,mockedit,talkhead,stagetime,editrun,bestcut,cutlist,tackdiff,threegate,beatgrid,mathtrack,isostory,actlock,keeplist,liveface,scrubqa,toontime,rigbridge,frameeval,codeframe,flabridge,beatweave,assetgrid,boardtable,axisline,boardclock,revdeck,stepbill,contmem,slatelog,scriptbreak,moviebarcode,shootcal,xsheet,gitboard,motionenergy,eventsfx,reelcue,stripboard,foleychamber,camdirector,blockingroom,claudepxl,bonedry,blockout,lensblock,onianvil,spookygroup,storycanvas,pincel,gridforge,cinedeck,pixvec,layerforge,framecap,vecavatar,wordsync,voiceprof,narrsync,bisub,subdub,tooncraft,inkstudio,textzoom,cursorloop,undostack,talkingcut,silencecut,winfollow,suggestzoom,clickcluster,lookspring,camkey,a11ytarget,edgesettle,activeregion,springseg,clickblock,settlezoom,elemzoom,caretzoom,tracklay,springcam,focuszone,recordly,openscreen,autokast,demoreel,aidemo,animatic,demostudio,vertfilm,liveboard,algostory,coordgrid,flowdesc,gridinspect,readback,snaplook,particles,stylecard,manimscene,pixelfx,audiofeat,shotcraft,blendermcp,rapier,feedback,scatter,poseguide,brushstudio,paintback,cosprite,inklayer,egwhisper,metroasr,tinyvoca,deadcode,cohereasr,ctcdecode,jaisasr,keylib,fusealign,darija,snapwords,pgrid,subalign,phonepost,g2plattice,strokeir,glyphmorph,penfill,retake,doodla,foldkey,arabic_fold,kinetic_text,text_on_path,lyric_anchor,vad_gate,word_caption,wordcaps,rawi,fontstack,phoneme_timing,handtime,codeswitch,notation,cueseg,diactag,avsync,shapeoracle,auto_grade,grade_lut,arabic_spelling,caption_qa,font_qa,gates_cue_cinema,gates_sheet_sprite,drawing_craft,film_scenes,gates_delivery,gates_media,gates_morph,gates_motion,gates_story,advisor,approval_board,arabic_copy,arabic_justify,audit_controls,beat_map,bg_rotation,cap_pack,character_camera,coa_map,collision,delivery_check,director,drawing,evidence_bundle,export_hd,film_plan,film_qa,film_render,font_match,font_metrics,fts_index,html_report,ink_sim,job_retry,kinetic_words,layers,look,look_grade,lrc,lyric_layout,materiality,media_manifest,montage,motion_craft,pdf_text,period_close,permission_log,production,promo_mj,reader,reencode,reel_assemble,reel_render,render_tools,rig_motion,scene_history,shot_analysis,shot_board,template_catalog,video_analysis,wave_align,walk_cycle,whiteboard_paint,word_track,filmstyles,blender_connect,languages)
_EXTENSIONS += (temporal_review,)
from . import pathtrace,bpyscene,meshkit,notan,procedural,jpkit,owner_pack,black_rose
_EXTENSIONS += (pathtrace,bpyscene,meshkit,notan,procedural,jpkit,owner_pack,black_rose)
from . import local_html_capture
from . import drawing_dynamics
from . import paper_surface
_EXTENSIONS += (local_html_capture, drawing_dynamics, paper_surface)
from . import pen_optics, acting_beats, spectral_grain, constellation, slop_audit
_EXTENSIONS += (pen_optics, acting_beats, spectral_grain, constellation, slop_audit)
from . import golden_formula, sovereign_studio, sovereign_advanced, sovereign_media_render
_EXTENSIONS += (golden_formula, sovereign_studio, sovereign_advanced, sovereign_media_render)
from . import journey
_EXTENSIONS += (journey,)
_MODULES=(audit,knowledge,media,visual)+_EXTENSIONS
HANDLERS={}
for module in _MODULES:
    for name, fn in module.HANDLERS.items():
        if name in HANDLERS: raise RuntimeError("duplicate handler: "+name)
        HANDLERS[name]=fn

INFO={
 "think.retrieve_rules":("استرجاع القواعد من نصوص مدخلة مع المصدر","query, rules[]"),
 "direct.shot_plan":("تقسيم اللقطة والعدسة والحركة","brief, seconds?, ratio?"),
 "prompt.stages":("برومبت مرجعي وفيديو وكاميرا مستقل","brief, identity[]?, seconds?, ratio?"),
 "edit.timeline":("خط مونتاج وفجوات ونقاط القطع","clips[], words[]?"),
 "edit.srt":("كتابة SRT من كلمات موقّتة مسبقًا","words[]"),
 "visual.svg":("رسم متجهي متعدد الطبقات","width, height, layers[], background?"),
 "visual.interpolate":("عينات حركة بين مفاتيح ثنائية الأبعاد","keyframes[], sample_times[], easing?"),
 "audit.trial_balance":("جمع ميزان وفروق حسابية","rows[]"),
 "audit.reconcile":("مطابقة مرجع ومبلغ دون قرارات مراجعة","left[], right[]"),
}
for module in _EXTENSIONS:
    for name, desc in module.INFO.items():
        if name in INFO: raise RuntimeError("duplicate contract: "+name)
        INFO[name]=desc
if set(HANDLERS)!=set(INFO):
    raise RuntimeError("handler registry and documented skills disagree")

def capabilities():
    return [{"id":k,"purpose":v[0],"inputs":v[1],"status":"implemented_unverified",
             "external_calls":False} for k,v in INFO.items()]

def plan(task, available=None):
    if not isinstance(task,str) or not 1<=len(task.strip())<=4000:
        raise ValueError("write a task (1–4000 characters)")
    if available is not None and (not isinstance(available,list) or len(available)>len(HANDLERS)
          or any(not isinstance(k,str) or k not in HANDLERS for k in available)):
        raise ValueError("available must name local registered capabilities")
    have=set(HANDLERS if available is None else available)
    words=knowledge.tokens(task)
    def anyof(s): return bool(words & knowledge.tokens(s))
    selected=[]
    def add(k,why):
        if not any(s["id"]==k for s in selected):
            selected.append({"id":k,"why":why,"inputs":INFO[k][1],"available":k in have})
    if anyof("بدائل خيارات مفاضلة"):
        add("think.compare_options","قارن الخيارات بأدلة ومعايير موزونة.")
    if anyof("خلطة مهارات توليفة"):
        add("think.skill_mix","اختر مهارات حسب أدوارها ومتطلباتها المتاحة.")
    if anyof("مكساج مزج wav"):
        add("audio.waveform","اقرأ مستويات PCM قبل المزج.")
        add("audio.mix_wav","امزج صوتًا محليًا مصرحًا به مع خفض الخلفية.")
    if anyof("ميزان تدقيق مراجعة debit credit audit reconcile محاسبة حسابات قيود") or (anyof("مطابقة") and not anyof("لون ألوان مرجع قناع خط")):
        add("audit.reconcile" if anyof("مطابقة reconcile") else "audit.trial_balance","ابدأ بالحسابات القابلة للمراجعة، من غير اعتماد مهني آلي.")
        if anyof("ترحيل عملة فترات"):
            add("audit.rollforward","افصل الشركات والحسابات والعملات في ترحيل الأرصدة.")
        if anyof("عينة عينه وعينة عينات sample"):add("audit.sample","اختيار تقني قابل لإعادة الإنتاج من قائمة مصرح بها.")
        if anyof("دليل أدلة وثائق مستندات"):add("audit.provenance","سجّل بصمات الأدلة دون رفعها أو المصادقة عليها.")
        if anyof("قيود يومية journal"):add("audit.journal_flags","افحص اتزان القيود ومؤشرات التكرار فقط.")
        if anyof("أهمية نسبية مخاطر"):
            add("audit.materiality","احسب الأهمية النسبية ودرجة مخاطر كل حساب.")
        if anyof("حسابات تعيين"):
            add("audit.coa_map","عيّن أسماء الحسابات لدليل قياسي.")
        if anyof("قفل فترة فترات إغلاق"):
            add("audit.period_close","افحص قائمة قفل الفترة قبل الإغلاق.")
        if anyof("اعتماد تفويض مجلس"):
            add("audit.approval_board","سجّل الاعتماد والتفويض مع فصل المهام.")
        if anyof("حزمة أدلة"):
            add("audit.evidence_bundle","ابنِ حزمة أدلة وتحقق منها بالهاش والنطاق.")
        if anyof("صلاحيات إذن أذونات"):
            add("audit.permission_log","سجّل الصلاحيات وافحص سريانها وصدّر تقرير evidence.")
    else:
        if anyof("أهمية نسبية مخاطر"):
            add("audit.materiality","احسب الأهمية النسبية ودرجة مخاطر كل حساب.")
        if anyof("حسابات تعيين"):
            add("audit.coa_map","عيّن أسماء الحسابات لدليل قياسي.")
        if anyof("قفل فترة إغلاق"):
            add("audit.period_close","افحص قائمة قفل الفترة قبل الإغلاق.")
        if anyof("اعتماد تفويض مجلس"):
            add("audit.approval_board","سجّل الاعتماد والتفويض مع فصل المهام.")
        if anyof("حزمة أدلة"):
            add("audit.evidence_bundle","ابنِ حزمة أدلة وتحقق منها بالهاش والنطاق.")
        if anyof("صلاحيات إذن أذونات"):
            add("audit.permission_log","سجّل الصلاحيات وافحص سريانها وصدّر تقرير evidence.")
        if anyof("كتاب قارئ قراءة مقروء كتب audiobook"):
            add("reader.search","ابحث في نص مصرح به واحتفظ بتوقيت المطابقة.")
            add("reader.seek","حدد المقطع النشط عبر توقيته المدخل.")
            if anyof("ملاحظات علامات تظليل"):add("reader.annotations","أعد سجل العلامات في نتيجة JSON.")
        if anyof("PDF pdf"):
            add("reader.pdf_text","استخرج نص ملف PDF بمكتبة قياسية فقط.")
        if anyof("خفض خلفية أجواء ambience ducking"):
            add("audio.ambience_plan","جهّز منحنى خفض الخلفية على الكلام قبل المعالجة.")
        if anyof("إيقاع ضربات BPM نبض beat"):
            add("audio.beat_map","احسب BPM وشبكة الضربات وخريطة توقيت القصة.")
        if anyof("محاذاة بمحاذاة موجة تأخير مزامنة"):
            add("audio.wave_align","حاذِ موجة صوت مع مرجعها ±6 ثوانٍ.")
        if anyof("قاعدة قواعد درس دروس بحث مرجع مصادر research"):
            add("think.retrieve_rules","اختَر قاعدة ذات صلة من المواد المعتمدة.")
        if anyof("فهرس FTS"):
            add("think.fts_index","ابحث نصيًا كاملًا فوق مستندات القواعد والقدرات.")
        if anyof("حزمة"):
            add("think.cap_pack","ابنِ حزمة قدرات موقوتة بإصدار وتحقق منها.")
        if anyof("مشهد فيديو فيلم ريل مطر اخراج إخراج كاميرا video scene موشن اغنية"):
            add("direct.production_brief","كوّن موجزًا موحّدًا يستعين ببطاقات المهارات والدروس المتاحة.")
            add("direct.shot_plan","حدّد الهدف واللقطات وحركة الكاميرا قبل صياغة تفاصيل التوليد.")
            add("prompt.stages","اكتب تعليمات منفصلة لكل مرحلة.")
            if anyof("كلمات اغنية"):
                add("direct.word_shots","اضبط حدود اللقطة على الكلام الموقّت من غير تغيير الكلمات.")
            if anyof("كاميرا"):
                add("direct.camera_motion","احسب حركة الكاميرا على كل إطار.")
            if anyof("خطة مراحل موجز"):
                add("direct.film_plan","حوّل الموجز إلى خطة فيلم 9 مراحل مع بوابة ادعاءات.")
            if anyof("مخرج توجيه نقد"):
                add("direct.director_rules","وجّه المشهد بقواعد المخرج وانقد المخالفات.")
            if anyof("شخصية"):
                add("direct.character_camera","رتّب أجزاء الشخصية وحرّك الكاميرا على الإطارات.")
            if anyof("خلفية خلفيات تدوير بتدوير"):
                add("direct.bg_rotation","دوّر خلفيات الريل بلا إعادة استخدام.")
        elif anyof("برومبت prompt برومنت"):
            add("prompt.stages","جهّز برومبتات واضحة للمخرجات المطلوبة.")
        if anyof("برومو promo منشور"):
            add("prompt.promo_post","اكتب منشور برومو بقواعد الدراسة الميدانية.")
        if anyof("midjourney"):
            add("prompt.mj_prompt","اصغ برومبت Midjourney بترتيب الموضوع ثم البارامترات.")
        if anyof("قوالب برومبت كتالوج أطلس"):
            add("prompt.template_catalog","ابحث في كتالوج قوالب البرومبت واملأ قالبًا بموضوعك.")
        if anyof("ضربات ضربة strokes") and anyof("ترتيب توقيت رسم الرسم"): 
            add("visual.stroke_schedule","احسب ترتيب ظهور الضربات واربطه بمحرك الرسم.")
        if anyof("رسم ارسم رسمة شخصية مطر طبقات فرش svg رسمه"):
            add("visual.svg","حضّر عناصر طبقات قابلة للتعديل والتبادل.")
        if anyof("حرك تحريك حركة يمشي موشن فيديو scene animation كاميرا مطر"):
            add("visual.interpolate","ضع نقاطًا للحركة وحضّر عينات بينها.")
            if anyof("قوس parallax حلقة إيماءة"):
                add("motion.craft","اصنع حركة: قوس وparallax وحلقات وإيماءة وضغط/تمدد.")
        if anyof("مونتاج اغنية فيديو ريل توقيت مقاطع قص edit video"):
            add("edit.timeline","وحّد توقيت اللقطات والفعل والكلمات قبل التصدير.")
        if anyof("تجميع بتجميع جمع ريل"):
            add("direct.reel_assemble","جمّع ريلًا كاملًا: لقطات وصوت ونص وخلفية وخاتمة.")
        if anyof("تراجع undo"):
            add("edit.scene_history","عدّل مشهدًا مع تراجع وإعادة.")
        if anyof("لوحة لقطات"):
            add("direct.shot_board","رتّب اللقطات على لوحة بحالات واعتماديات.")
        if anyof("قص مونتاج قصات"):
            add("edit.edl","حدّد نطاقات القص وترتيبها من غير فتح الوسائط.")
            if anyof("كلمات ترجمة نص"):add("edit.rebase_words","حافظ على توقيت الكلمات بعد القص.")
        if anyof("ترميز إعادة ترميز reencode"):
            add("edit.reencode","أعد ترميز ملف فيديو: كودك/CRF/دقة مع تقرير probe قبل/بعد.")
        if anyof("اطار إطار إطارات fps"):add("edit.frame_clock","حوّل الزمن لرقم إطار بطريقة دقيقة.")
        if anyof("حبر فرشة فرش طباشير ضغط مائي"):
            add("visual.pressure_png","ارسم بفرش متدرجة الضغط مع حبيبات الورق.")
        if anyof("محاكاة حبر انتشار حبر تدفق حبر"):
            add("visual.ink_sim","حاكِ انتشار حبر فرشاة على ورق: قطرات وضربات وتدفق.")
        if anyof("وايت بورد whiteboard دهان"):
            add("visual.whiteboard_paint","رتّب دهان الوايت بورد وافحص منطق الترتيب.")
        if anyof("مشي شخصية قدم أطراف rig walk"):
            add("rig.solve_sequence","ركّب الأطراف وقيّد نقاط التلامس المحددة.")
            add("rig.contact_qa","قِس انزلاق القدم أثناء التلامس.")
            if anyof("دورة مشي تلقائي موازنة"):
                add("motion.walk_cycle","ولّد دورة مشي إجرائية بموازنة جذع وkeyframes لخط الأنابيب.")
        if anyof("تصادم اصطدام ارتداد فيزياء أجسام"):
            add("physics.collision","حاكِ تصادم أجسام ثنائية الأبعاد بجاذبية وارتداد واحتكاك.")
        if anyof("مسار keyframe"):
            add("motion.track","حوّل مفاتيح الموضع إلى عينات لكل إطار.")
        if anyof("مفصل ركبة ذراع ik"):
            add("rig.two_bone","احسب وضع المفصل وحدود وصوله.")
        if anyof("منحنى bezier"):
            add("visual.bezier","حوّل منحنى التحكم إلى نقاط رسم.")
        if anyof("مطر rain"):
            add("fx.rain_paths","احسب مسارات المطر والرياح على الإطارات.")
        if anyof("ora طبقات"):
            add("visual.export_ora","صدّر الطبقات القابلة للتحرير عندما تتوفر الصور ومعاينة الدمج.")
        if anyof("ضربة قلم حبر"):
            add("visual.stroke_reveal","اضبط ظهور ضربة الفرشاة بحسب طول مسارها.")
        if anyof("png بكسل raster"):
            add("render.stroke_png","حوّل الضربات المبسطة إلى صورة PNG.")
            add("render.png_integrity","افحص سلامة الإخراج تقنيًا.")
        if anyof("تحليل بتحليل سطوع"):
            add("visual.shot_analysis","حلّل لقطة من PNG: سطوع وتباين وتشبع وشبكة أثلاث.")
            if anyof("فيديو قطعات مقاطع"):
                add("visual.video_analysis","حلّل فيديو: قطعات وحركة وسطوع لكل مقطع.")
        if anyof("توزيع دفعات workers"):add("render.frame_shards","قسّم الإطارات قبل تشغيل العمال.")
        if anyof("محاولة استئناف"):
            add("render.job_retry","شغّل مهمة تصيير مع إعادة محاولة ونقطة تفتيش.")
        if anyof("رندر فيلم إطارات MP4 تصيير"):
            add("render.film_render","رندر لقطات خطة فيلم إلى إطارات PNG وجمّعها MP4.")
            if anyof("ريل"):
                add("render.reel_render","رندر ريلًا كاملًا: إطارات + MP4 + صوت أصلي stream-copy.")
        if anyof("ألوان الوان ألوانها لون palette ألوانه"):
            add("look.palette","استخرج لوحة من عينات لونية مقدّمة.")
            if anyof("مطابقة مرجع نقل"):add("look.color_transfer","قارب إحصاءات الألوان من غير ادعاء مطابقة.")
        if anyof("تدرج إضاءة ظل LUT grade"):
            add("look.grade","درّج المشهد: إضاءة وظل وLUT وأسلوب.")
        if anyof("قناع أقنعة mask ماسك"):add("look.rank_masks","قارن قوالب ثنائية صريحة، من غير التعرّف التلقائي على الخط.")
        if anyof("كلمات بكلمات ترجمة اغنية نص عربي صوت srt subtitles"):
            add("edit.srt","افصل الكتابة الموقّتة عن التوليد البصري.")
            add("text.arabic_copy","افحص النص العربي قبل عرضه على الشاشة.")
            if anyof("حركية kinetic تتحرك تسقط تدور تكبر"):
                add("text.kinetic_words","اجعل كل كلمة تعمل ما تقوله على شبكة النبضات.")
            if anyof("تشكيل شكل حروف ربط"):
                add("text.arabic_shaping","طابق تشكيل الحروف وربطها وكسر السطور قبل التسليم.")
            if anyof("LRC lrc"):
                add("edit.lrc_import","استورد كلمات موقّتة بالكلمة من ملف LRC.")
            if anyof("تطويل بتطويل قوس وقوس كاريوكي وكاريوكي فجوات"):
                add("text.lyric_layout","نسّق الكلمات الغنائية: تطويل وقوس وكاريوكي وفجوات.")
            if anyof("تتبع بتتبع مواضع"):
                add("text.word_track","تتبع مواضع الكلمات فوق اللقطة في كل إطار.")
            if anyof("ضبط كشيدة تطويل"):
                add("text.arabic_justify","اضبط السطر العربي بالكشيدة حتى عرض هدف.")
            if anyof("قياس عرض خط مقاس"):
                add("text.font_metrics","قس عرض النص بخط حقيقي واختر خط النظام حسب السكربت.")
            if anyof("مطابقة خط مرجع خط"):
                add("text.font_match","طابق نصًا مرجعيًا مع خطوط مرشحة بالرسم والمقارنة.")
        if anyof("LRC lrc"):
            add("edit.lrc_import","استورد كلمات موقّتة بالكلمة من ملف LRC.")
        if anyof("تسليم فحص جودة تصدير delivery"):
            add("edit.delivery_check","افحص ملف التسليم قبل إرساله: الأبعاد والإطارات والصوت.")
            add("edit.film_qa","افحص جودة الفيلم فنيًا بقواعد السينما قبل الرندر.")
        if anyof("بيان وسائط"):
            add("edit.media_manifest","ابنِ بيان وسائط الإنتاج وتحقق منه بالهاش والحجم.")
        if anyof("تقرير HTML"):
            add("edit.html_report","ولّد تقرير إنتاج HTML مستقلًا.")
            if anyof("TikTok تصدير HD"):
                add("edit.export_hd","خطط تصدير TikTok HD وتحقق من الملف بعد التصدير.")
    if anyof("بوابة بوابات نشر شحن موتيف حتمية مقاطع اعتماد"):
        add("edit.film_publish_gate","بوابة النشر: صيغة وصوت ورخص وتعليق واعتماد بشري.")
        add("edit.ship_gate","بوابة الشحن: الملف النهائي كما هو معلن قبل التسليم.")
        add("edit.export_check","فحص التصدير: تطابق صوت وصورة ولا إطارات سوداء.")
        add("edit.two_gate_approval","اعتمادان: الفكرة ثم معاينة 720p قبل الرندر النهائي.")
        add("edit.determinism","نفس المدخلات تعيد نفس الإطارات بالهاش.")
        add("edit.segment_sync","مدد المقاطع المعلنة تطابق الصوت المقاس.")
        add("edit.motif_review","مراجعة الموتيفات المعلنة واعتماد الفروق.")
    if anyof("seek كرتوني شفاه فيزيم تعبيرات أفاتار نظرتان طقم"):
        add("motion.seek_t","المشهد دالة نقية في الزمن: نفس اللحظة نفس البكسل.")
        add("motion.cartoon_timing","توقيت كرتوني على شبكة ones/twos/threes.")
        add("motion.lip_sync","مزامنة شفاه مع الحروف المتحركة بلا فجوات.")
        add("motion.expression_sheet","ورقة تعبيرات سبع بمراسٍ ثابتة.")
        add("motion.viseme_track","مسار فيزيمات 15 بتماسك زمني.")
        add("motion.avatar_package","حزمة أفاتار بستة تعبيرات ولوحة موحدة.")
        add("motion.two_view","اتفاق نظرتين أمامية وجانبية على زوايا المفاصل.")
        add("look.style_kit_review","الألوان والخطوط والحركة تطابق طقم الأسلوب.")
    if anyof("أطلس خامات بانوراما svg لوحة ألوان تكبير بلاطات جهارة محاذاة كلمات arap تشويه"):
        add("render.texture_atlas","رص الخامات الصغيرة في أطلس واحد والتحقق منه.")
        add("render.panorama_stitch","خياطة بانوراما بتغطية وتداخل مقاسين.")
        add("visual.svg_export","تحسين SVG وتصغيره مع بقاء عناصره.")
        add("look.palette_gate","لوحة ألوان مستخرجة ومفحوصة التباين والتميز.")
        add("render.tiled_upscale","تكبير مبلط بحشو يمنع درزات الخياطة.")
        add("audio.loudnorm_job","تطبيع جهارة EBU R128 بمرورين.")
        add("audio.health","صحة الصوت: ذروة وقص وصمت وتوازن.")
        add("text.word_alignment","محاذاة الكلمات مع الصوت بثقة وترتيب.")
        add("motion.arap_deform","تشويه شبكة مع الحفاظ على صلابتها المحلية.")
    if anyof("قصة ضربات أسلوب أساليب كاميرا ناقد شرح وحي إنجيل مشروع حقيقة"):
        add("direct.six_beat","قصة ست ضربات بلا فجوات قبل الرندر.")
        add("look.style_crosswalk","39 أسلوب رسم بحالات تغطيتها وبوابة شحنها.")
        add("direct.camera_moves","كتالوج حركات كاميرا وانتقالاتها بحدودها.")
        add("direct.critic","ناقد بدرجات وأسوأ ثلاث نقاط قبل الشحن.")
        add("direct.explainer_rubric","سلم شرح تسعة أبعاد بلا بعد منهار.")
        add("render.oracle","وحي رندر: قياسات الإطار الحقيقية تحكم.")
        add("direct.project_bible","إنجيل مشروع: رحلة واعتمادات ومراسٍ واستمرارية.")
        add("direct.project_truth","ملف حقيقة واحد للمشروع بلقطات قابلة للعكس.")
        add("direct.checkin","ثلاث نقاط تحقق: ضربات وحقائق وإطارات مظهر.")
        add("direct.studio_review","مراجعة استوديو بملاحظات موقوتة وقائمة فحص.")
        add("text.lyric_story","عقد قصة غنائية: كل كلمة موقوتة ومظهر معتمد.")
        add("text.lyric_align","محاذاة كلمات صادقة مع فحص RTL وتشكيل.")
        add("text.live_lyrics","كلمات حية تنساب مع الكلمة النشطة مضيئة.")
    if anyof("تشريح منظور خط يد سبورة شخصية مختبر لوحة تناغم"):
        add("visual.anatomy","نسب تشريح: رؤوس وعيون ومثلث وجه.")
        add("visual.perspective","منظور بنقطتي تلاشٍ وصندوق متقارب الحواف.")
        add("visual.handwriting","ضربات خط يد بعرض ضغط متغير وتوقيت.")
        add("visual.whiteboard_doodle","عمليات سبورة JSON موقوتة بطول المسار.")
        add("direct.character_build","بناء شخصية سبع خطوات بتناظر وتعبير.")
        add("look.palette_lab","مختبر لوحة: استخراج وتناغم وتباين WCAG.")
        add("look.colour_scheme","مخطط لون بتناغم وحصص مساحة ومسار عين.")
    if anyof("خط زمني كلمات وايرفريم أدلة لوحة pov وجهة نظر ستوري بورد تحوّل شكل مورف"):
        add("edit.word_timeline","خط كلمات زمني مربوط بالمشاهد والإشارات.")
        add("visual.wireframe_reveal","كشف وايرفريم: محيط يرسم ثم زجاج يهبط.")
        add("visual.evidence_wall","جدار أدلة بكاميرا تنساب لبطل كل سطر.")
        add("visual.painting_reveal","كشف لوحة: رصاص ثم غسلات لون صاعدة.")
        add("direct.pov_shot","لقطة وجهة نظر بيدين ومنطقة أمان.")
        add("direct.storyboard_core","نواة ستوري بورد بأنيماتيك دقيق الإطارات.")
        add("motion.shape_morph","تحول شكل لشكل بلا تقاطع ولا انهيار مساحة.")
    if anyof("جودة خط تشكيل glyphs cmap font qa"):
        add("film.font_qa","بوابة جودة الخط العربي: تغطية وتشكيل ومقاييس قبل الشحن.")
    if anyof("ترجمة كلمات شاشة srt vtt caption subtitles جودة ترجمة"):
        add("film.caption_qa","بوابة جودة ملف الترجمة: توقيت وقراءة وحرفية قبل الشحن.")
    if anyof("إملاء تصحيح إملائي همزة تاء مربوطة spelling spellcheck"):
        add("film.arabic_spell","بوابة الإملاء العربي: تصحيح بهامش مرشحين وحماية العامية قبل الشحن.")
    if anyof("تدرج لوني lut cube grade لون سينمائي color grade"):
        add("film.grade_lut","بوابة تحويل التدرج اللوني إلى LUT ‏.cube مخبوز ومبرهن على لقطة قبل الشحن.")
    if anyof("تدرج تلقائي تصحيح لون صبغة توازن أبيض auto grade white balance cast"):
        add("film.auto_grade","بوابة التدرج التلقائي: قياس صبغة وتعريض لقطة وحل تصحيح وإعادة قياس قبل الشحن.")
    if anyof("ترجمة كلمات مؤقتة تجميع كلمات word caption karaoke توقيت كلمات"):
        add("film.word_caption","بوابة تجميع ترجمة الكلمات المؤقّتة: VTT بطوابع كلمات وSRT وبرهان round-trip قبل الشحن.")
    if anyof("مستند ترجمة قابل تحرير تعديل كلمات تدقيق تعديلات غطاء كلام wordcaps editable"):
        add("film.wordcaps","بوابة مستند الترجمة القابل للتحرير: معرّفات ثابتة وتعديلات مدققة وغطاء كلام قبل الشحن.")
    if anyof("راوي نموذج كلام صوت اصطناعي تثبيت نموذج لهجة صوتية rawi tts stt speech pinned"):
        add("film.rawi","بوابة نموذج الكلام المثبّت: مراجعة وهاش ورخصة ولهجة وإفصاح صوت اصطناعي قبل تنزيل أي وزن.")
    if anyof("مكدس خطوط بدائل خط سقوط خط توفو عنقود تشكيل fontstack fallback tofu cluster"):
        add("film.fontstack","بوابة مكدّس الخطوط البديلة: حلّ العناقيد كاملة ضد النصوص واحكم على التوفو والتشكيل وحصة البدائل قبل الشحن.")
    if anyof("خط خطوط إعادة كتابة حبر iou font rewrite"):
        add("text.font_rewrite_gate","اكتب من جديد بخط حقيقي وقس ارتفاع الحبر وIoU.")
        add("text.font_pack_registry","سجل أدوار حزمة الخطوط المفتوحة وتراخيصها.")
    if anyof("دعاء ريل dua intake"):
        add("film.dua_intake_gate","صنف مصادر ريل الدعاء وافحص ثوابت التسليم.")
    if anyof("أدوات توصيل دكتور toolchain doctor connect"):
        add("tools.toolchain_doctor","احكم على فحوصات كل الأدوات والمهارات واللابتوب.")
    if anyof("مهارات خارجية تثبيت external skill intake"):
        add("think.external_skill_intake","لا تثبيت قبل المصدر والترخيص وموافقة المالك.")
    if anyof("كشف حساب تدقيق رصيد جاري مكرر statement audit black rose وردة سوداء"):
        add("finance.statement_audit_gate","دقق كشف الحساب: رصيد جاري ومكرر وتواريخ ومبالغ شاذة.")
    if anyof("توجيه طلب مستوى جهد router effort وردة سوداء"):
        add("think.request_router_gate","صنف الطلب سريع/روتيني/تحليل/كتابة ثقيلة.")
    if anyof("طرد عاصفة starparcel stormbound cadence"):
        add("film.parcel_qa_gate","افحص إيقاع الإطارات والذيل الأسود والفلاش.")
    if anyof("فونيم فونيمات منطوق نطق تشكيل توقيت نطق phoneme spoken vocalised"):
        add("film.phoneme_timing","بوابة توقيت الفونيمات: حوّل النص المشكول لصورة منطوقة موقّتة واحكم على التشكيل والمجهول والمعدل واللهجة قبل الشحن.")
    if anyof("يدوي توقيت يدوي كتابة فوق دمج توقيت إعادة محاذاة handtime hand timed retime overwrite"):
        add("film.handtime","بوابة عدم الكتابة فوق التوقيت اليدوي: ادمج توقيتًا آليًا جديدًا حول كلمات اليد وقصّ الحواف الآلية وبلّغ المعصور قبل الشحن.")
    if anyof("تبديل لغة لغتين مختلط عربي انجليزي نطاقات لغة codeswitch code switch mixed language spans"):
        add("film.codeswitch","بوابة نطاقات تبديل اللغة: تقطيع السطر المختلط لنطاقات موسومة موقّتة وحكم الكثافة والتوازن قبل الشحن.")
    if anyof("تدوين صوتي باكوالتر ايبا سامبا أمانة تحويل notation buckwalter ipa xsampa fidelity transliteration"):
        add("film.notation","بوابة أمانة التدوين الصوتي: حوّل بين العربي وBuckwalter وIPA وX-SAMPA على رسم معلن واحكم على المجهول والأمانة والذهاب والإياب قبل الشحن.")
    if anyof("تقطيع إشارات ترجمة قطع ترجمة سطور مقروءة cueseg cue segmentation subtitle cues readable cut"):
        add("film.cueseg","بوابة تقطيع إشارات الترجمة: اقطع الكلمات المحاذاة لأرخص إشارات مقروءة واحكم على السطور والسرعة والفجوة قبل الشحن.")
    if anyof("تشكيل حركات مقترحات ثقة امتناع مراجعة diactag tashkeel diacritise confidence abstain"):
        add("film.diactag","بوابة التشكيل المبوَّب بالثقة: طبّق مقترحات المشكّل فوق العتبة فقط، كلمات اليد لا تُمسّ، والمنخفض الثقة يمتنع للمراجعة قبل الشحن.")
    if anyof("تزامن صوت صورة إزاحة انجراف لحظات ضربة avsync sync offset drift lip sync audio picture"):
        add("film.avsync","بوابة تزامن الصوت والصورة: زوّج لحظات الضربة وقِس الإزاحة الوسيطة والانجراف وغير المزوَّج قبل الشحن.")
    if anyof("وحي تشكيل عناقيد ربط حروف مقاطع ربط لام ألف مشكل مرشح shapeoracle shaping oracle clusters joining"):
        add("film.shapeoracle","بوابة وحي التشكيل: أعد اشتقاق العناقيد ومقاطع الربط وقِس العرض والحبر على خط حقيقي وفرّق مشكِّلًا مرشحًا قبل الشحن.")
    if anyof("نشاط صوتي تقسيم كلام صمت vad صمتات مقاطع صوتية"):
        add("film.vad_gate","بوابة كشف النشاط الصوتي: تقسيم الكلام والصمت بعتبة تكيّفية قبل القصّ.")
    if anyof("مرساة محاذاة كلمات معروفة استيفاء تثبيت كلمات lyric anchor asr"):
        add("film.lyric_anchor","بوابة مرساة الكلمات المعروفة: محاذاة النص الحرفي على توقيتات ASR واستيفاء ما فاته قبل الترجمة.")
    if anyof("نص على مسار قوس منحنى كلمات مقوسة text path arc curve"):
        add("film.text_on_path","بوابة النص على مسار: وضع الكلمات كاملة بطول القوس على منحنى وقياس التجاوز والزاوية قبل الرسم.")
    if anyof("نص حركي عينة إطارات كلمات موقتة تشكيل مرة واحدة kinetic text sample frames"):
        add("film.kinetic_text","بوابة النص الحركي: عيّنة حركة الكلمات الكاملة الموقّتة إطارًا بإطار وقياس القفزات قبل الرسم.")
    if anyof("إزالة تكرار مكرر مدونة مفاتيح مطوية تجميع أدعية foldkey dedupe duplicate corpus folded key"):
        add("film.foldkey","بوابة إزالة التكرار بالمفتاح المطوي: جمّع عناصر المدونة بمفاتيح مطوية تحت أول ظهور واعرض الأزواج القريبة بجاكارد دون دمج قبل الشحن.")
    if anyof("سكتش حتمي رسم بذرة خصائص ضربات اهتزاز معاينة doodla sketch deterministic seed strokes jitter preview final"):
        add("film.doodla","بوابة السكتش الحتمي: ارندر خصائص وبذرة وزمنًا إلى نفس البكسلات بمقياسي معاينة ونهائي وقِس الحبر قبل الشحن.")
    if anyof("لقطات تعليق صوتي أفضل كلمة لحام قطع صمت وصلات retake splice takes voiceover best word"):
        add("film.retake","بوابة تجميع أفضل لقطة لكل كلمة: اختر أعلى نسخة ثقة لكل كلمة والحمها بقطع في الصمت وموازنة جهارة ووصلات مقيسة قبل الشحن.")
    if anyof("تحويل كلمة مشكولة خطوط حبر ثقوب طرفين glyphmorph morph word contours endpoint iou"):
        add("film.glyphmorph","بوابة تحويل كلمة عربية مشكولة كاملة إلى أخرى: تتبع خطوط الحبر والثقوب وزاوجها بأقرب مركز وقِس أمانة الطرفين IoU ومنحنى الحبر قبل الشحن.")
    if anyof("ضربات قلم مؤقتة تمثيل وسيط ضغط عرض شريط ترخيص أوزان strokeir stroke ir pressure ribbon licence weights"):
        add("film.strokeir","بوابة التمثيل الوسيط لضربات القلم المؤقّتة: جمّع الضربات بتنعيم وعرض ضغط/سرعة معلن وشريط مملوء وSVG متحرك، وتحقق من ترخيص المحرك والأوزان قبل الشحن.")
    if anyof("مكتبة مفاتيح رسوم مفتاحية أجزاء مسماة تبديل أجزاء ورقة تعريض keylib key library named parts exposure sheet"):
        add("film.keylib","بوابة مكتبة الرسوم المفتاحية المسمّاة: سجّل المفاتيح على طوبولوجيا القالب وبدّل الأجزاء بمصدر ووسّع ورقة التعريض إطارًا إطارًا قبل الشحن.")
    if anyof("حضور كلمات موضوع غير موضوع احتمال حضور محاذاة حضور fusealign presence placed unplaced"):
        add("film.fusealign","بوابة محاذاة الحضور/الموضوع: الكلمة فوق عتبة الحضور موضوعة بتوقيتها ودونها نافذة مقدّرة موسومة، والترجمة للموضوع فقط قبل الشحن.")
    if anyof("دارجة توجيه لغة كلمة محاذي لغة نقحرة darija routing aligner transliteration"):
        add("film.darija","بوابة توجيه ترجمة تبديل اللغة كلمةً كلمة: كل كلمة للغة محاذيها وخطها محفوظ بلا نقحرة قبل الشحن.")
    if anyof("قص التصاق كلمات كاملة حشوة وقفة snapwords snap trim whole words pad pause"):
        add("film.snapwords","بوابة قصّ يلتصق بالكلمات الكاملة: لا قطع داخل كلمة والحشوة في الوقفة فقط قبل الشحن.")
    if anyof("شبكة نص سبرايت لوحة يتامى خلايا pgrid text grid sprite palette orphans"):
        add("film.pgrid","بوابة فحص سبرايت شبكة النص: لوحة مقفلة ويتامى نفس الحرف داخل حد معلن قبل الشحن.")
    if anyof("إعادة محاذاة إشارة مسموع انجراف إزاحة عامة subalign realign heard drift offset"):
        add("film.subalign","بوابة إعادة محاذاة الترجمة لكل إشارة: مطابقة مفتاح مطوي تحفظ الترتيب والنص المعتمد حرفي قبل الشحن.")
    if anyof("احتمالات فونيمات إطارات تأخر مقاطع كلام phonepost vad frames lag segments"):
        add("film.phonepost","بوابة التوقيت من احتمالات الفونيمات وVAD: مقاطع وجريانات داخل الكلام مصححة التأخر المعلن قبل الشحن.")
    if anyof("شبكة نطق مرشحين تكاليف إنتروبيا درجة جودة g2p lattice candidates entropy tier per"):
        add("film.g2p","بوابة شبكة النطق المرشّحة: بدائل IPA بتكاليف واحتمالات ودرجة جودة تحكم الاستعمال الإنتاجي قبل الشحن.")
    if anyof("فك رموز إطارات فراغ تكرار مفكك ctc decode blank repeat decoder fallback"):
        add("film.ctc","بوابة فكّ CTC بمرور واحد: انهيار تكرار وفصل فراغ وكلمات مؤقّتة من الإطارات وثقتا CTC والمفكّك منفصلتان قبل الشحن.")
    if anyof("محوّل تعرف كلام عربي لهجة تشكيل لاكلام مقاطع jais asr dialect diacritize nospeech segments"):
        add("film.jais","بوابة محوّل ASR العربي: رمز لهجة ووسوم مقاطع وتغطية تشكيل ومقاطع لاكلام مسقَطة مدرجة قبل الشحن.")
    if anyof("توقيت كلمات أصلي حرفي منظف شبكة بيئة مقطع قصير لغة مكشوفة cohere word timestamp verbatim clean grid runtime short clip"):
        add("film.cohere","بوابة خلفية ASR بتوقيت كلمات أصلي: شبكة بيئة مقيسة وفرق منظَّف/حرفي ولغة صريحة تحت 4 ثوانٍ قبل الشحن.")
    if anyof("كود ميت تدقيق دوال خاصة تظليل تعريف مكرر deadcode dead code audit private duplicate shadowing"):
        add("film.deadcode","بوابة تدقيق الكود الميت: دوال خاصة بلا مرجع وتعريفات مظلِّلة في نص المصدر قبل الشحن.")
    if anyof("توليف صوت فصحى مسودة أرقام تشكيل قطع عينات tinyvoca tts msa draft numbers diacritics chunks samples"):
        add("film.tinyvoca","بوابة خلفية TTS فصحى: توسيع أرقام وتغطية تشكيل وقطع محدودة ومسودة فقط قبل الشحن.")
    if anyof("فك شعاع رأس لغة مصري إطارات تبديل مجال metro beam language head egyptian ctc frames swap domain"):
        add("film.metro","بوابة Metro-ASR: فكّ شعاع CTC برأس لغة قابل للتبديل والجشع بجانبه قبل الشحن.")
    if anyof("بطاقة أسلوب فيلم لوحة ألوان تباين stylecard style card palette contrast lemo"):
        add("film.stylecard","بوابة بطاقة أسلوب الفيلم: بطاقة أصلية بلوحة مقيسة التباين وافعل/لا تفعل بلا نص منسوخ قبل الشحن.")
    if anyof("مانيم مشهد رياضيات معادلة محاور manim scene math axes equation animation"):
        add("film.manimscene","بوابة مشهد Manim: مواصفة عناصر وحركات بخط زمني مقيس وتوليد كود مشهد أصلي والرندر خارجي اختياري.")
    if anyof("بكسل تأثير شرارة انفجار أثر pixelfx pixel effect spark burst trail ring"):
        add("film.pixelfx","بوابة تأثير البكسل: تأثيرات أصلية حتمية ببذرة وإطارات بكسل وورقة سبرايت PNG قبل الشحن.")
    if anyof("تحليل صوت إيقاع ضربات طيف librosa audiofeat tempo beats centroid onset"):
        add("film.audiofeat","بوابة خصائص الصوت: RMS وعبور صفري ومركز طيفي وبدايات وسرعة وشبكة ضربات بمكتبة قياسية قبل المونتاج.")
    if anyof("وصفة لقطة برومو ستوري بورد قطعات ضربات shotcraft recipe storyboard promo remotion"):
        add("film.shotcraft","بوابة وصفات اللقطات: بطاقات برومو أصلية في ستوري بورد موقّت وقطعات على ضربات مقيسة والرندر خارجي.")
    if anyof("أسلوب أساليب مكتبة فيلم تجريبي بالكود styles style library demo film code opuscar"):
        add("film.style_library","مكتبة أساليب الوردة الأصلية: اختر أسلوبًا بلوحته وحركته وكاميرته.")
        add("film.style_custom","أسلوبك الخاص: تحقق من الحقول وتباين اللوحة قبل الرندر.")
        add("film.style_demo","فيلم تجريبي للأسلوب مصنوع بالكود كله بإطارات موثقة البصمة.")
    if anyof("بلندر ثلاثي اتصال ربط اختبار blender 3d connect connection test headless step"):
        add("film.blender_connect","الخطوة صفر: إيجاد Blender واختبار الاتصال قبل أي فيلم ثلاثي الأبعاد.")
    if anyof("لغة لغات برمجة language languages programming polyglot go rust java ruby perl lua javascript typescript"):
        add("render.languages","حالة لغات البرمجة العشرين واختبار عامل كل لغة متاحة فعلًا.")
        add("render.language_layers","ارسم مشهدًا من طبقات بلغات برمجة مختلفة.")
    if anyof("بلندر جسر مشهد ثلاثي blender mcp blendermcp addon socket"):
        add("film.blendermcp","بوابة عقد Blender MCP: اتصال محلي فقط وأدوات مسموحة وفحص صحة، والمصدر GPL لا يُضمَّن.")
    if anyof("فيزياء أجسام تصادم ارتداد دومينو rapier physics rigid body collision domino"):
        add("film.rapier","بوابة مشهد الفيزياء: محاكاة أجسام صلبة بخطوات ثابتة حتمية وطاقة واستقرار مقيسان ومقتطف JSX أصلي.")
    if anyof("جسيمات محاكاة باعث جاذبية ريح مقاومة ارتداد particles particle emitter gravity wind drag bounce simulation"):
        add("film.particles","بوابة محاكاة الجسيمات: باعث ببذرة splitmix64 وفيزياء خطوة ثابتة وحدود تُعدّ وذروة أحياء مقابل ميزانية قبل الشحن.")
    if anyof("نظرة ملتقطة قص تكبير بكسلات تغطية تغيير snaplook snapshot look crop zoom change coverage"):
        add("film.snaplook","بوابة النظرة الملتقطة: قصّ فعلي مكبّر بعد كل خطوة يُهشَّم ويُقاس مقابل صندوق التغيير قبل الشحن.")
    if anyof("قراءة راجعة تعديلات يدوية عقد حواف استرجاع readback diagram human edits nodes edges restore"):
        add("film.readback","بوابة قراءة المخطط الراجعة: آخر نسخة تُقارن بآخر نسخة للوكيل وتغييرات الإنسان مؤطَّرة ونسخة الوكيل مثبّتة للاسترجاع قبل الإكمال.")
    if anyof("ورقة تعريض طبقات مقاطع رسوم ثبات تسلسل دورة غليان بينيات تباعد معدلات إطارات xsheet exposure sheet layers segments drawings hold sequence cycle swing boil tween spacing modifiers pegbar frames"):
        add("film.xsheet","بوابة ورقة التعريض متعددة الطبقات: طبقات معلنة بمخزون رسوم ومقاطع hold وsequence وcycle وboil وtween بخطوات ones/twos/threes ووضع loop/swing وجداول تباعد ومعدِّلات repeat وreverse وmirror وtime-stretch وpegbar تُوسَّع إلى خريطة رسم لكل إطار وقائمة إطارات JSON وCSV، والمجهول والمكرر والسيئ وخارج الخط يحظرون قبل الشحن.")
    if anyof("باركود لوني ألوان متوسطة عينات لحظة غالب مدرج لون عناقيد انتقالات قطع مفاجئ تشبع moviebarcode barcode colour samples average dominant hue histogram clusters transitions strip signature tiling"):
        add("film.moviebarcode","بوابة الباركود اللوني للفيلم: عينات معلنة بلون متوسط لكل لحظة ولون غالب بوزن تُجمَّع إلى شريط باركود متناسب مع المدة مع HSL وHSV وإضاءة وعائلة لون وحرارة ومدرّج لون 12 خانة وعناقيد عائلات ودلتا انتقالات وقطع مفاجئ وجريانات تشبع منخفض ومسار JSON وCSV، والمكرر والسيئ وخارج الخط يحظرون قبل الشحن.")
    if anyof("تقويم تصوير أيام مشاهد تمثيل معالم نداء غداء انصراف قاعدة boneyard blackout shootcal shoot calendar days scenes cast milestones general_call lunch snack wrap basecamp unavailable call sheet"):
        add("film.shootcal","بوابة تقويم أيام التصوير: أيام معلنة بمعالم general_call وlunch وsnack وwrap وbasecamp ومشاهد بصفحات ودقائق وتمثيل بأيام غير متاحة وblackout تُجمَّع إلى مجاميع مفتش اليوم وتعارضات وحجز مزدوج وترتيب معالم وboneyard وجدول سطر-واحد JSON وCSV، والمجهول والمكرر والمتعارض وخارج الخط يحظرون قبل الشحن.")
    if anyof("تفكيك سيناريو سطر موقع داخلي خارجي صفحات أثمان عناصر فئات أدلة حضور bible تغطية بداية scriptbreak screenplay breakdown slugline int ext pages eighths elements categories evidence presence lanes starter hero"):
        add("film.scriptbreak","بوابة تفكيك السيناريو: مشاهد معلنة بسطور موقع وصفحات وأثمان وتمثيل وعناصر بفئات وأدلة وشخصيات ومواقع وإكسسوارات بطلة بتغطية bible ولقطات تغطية من النص أو starter تُجمَّع إلى ممرات حضور وعدّات فئات وورقة تفكيك JSON وCSV، والمجهول والمكرر وبلا تغطية وخارج الخط يحظرون قبل الشحن.")
    if anyof("قواعد أفكار دروس كتب كتاب درس book rules lessons knowledge"):
        add("think.book_rules","بحث قواعد وأفكار دروس الكتب المحولة بصياغتنا مع المصدر.")
    if anyof("خط زمني صفحة مشاهد عناصر موقتة أصول محلية حتمي تصيير htmltl HTML timeline page scenes timed elements local assets deterministic render OpenMotion HyperFrames"):
        add("film.htmltl","بوابة عقد الخط الزمني HTML: صفحة محلية بملف وبصمة ومقاس وحتمية معلنة بلا عشوائية ولا ساعة حائط ولا مصدر بعيد ومشاهد تبلط القطعة بنص لكل مشهد وعناصر موقّتة مرتبطة بمشاهد معروفة بنوع وحركة وتخفيف وعمق z داخل مشهدها بلا تصادم z وأصول محلية مبصومة وخط عند وجود نص وتعليقات تغطي القطعة ومجسات مشهد وعنصر تتحقق ضد المحسوب قبل الشحن.")
    if anyof("حركة قابلة للتحرير طبقات مفاتيح تراجع تسليم حزمة مهارة motionpack open-motion editable motion layers keyframes checkpoints delivery skill package mcp"):
        add("film.motionpack","بوابة عقد الحركة القابلة للتحرير: تركيبة محلية ببصمة ومقاس وحتمية وطبقات قابلة للتحرير بعمق z مميز ومفاتيح حركة مستوفاة بتخفيف ونقاط تراجع بسلسلة قابلة للاسترجاع وتسليم ويب وبيانات وفيديو بغير المدعوم معلن وحزمة مهارة قابلة لإعادة الاستخدام وأدوات MCP آمنة وتعليقات تغطي القطعة ومجسات طبقة وخاصية وقيمة تتحقق ضد المحسوب قبل الشحن.")
    if anyof("مخاطر مراجعة كامنة رقابة اكتشاف riskmodel"):
        add("audit.riskmodel","احسب نموذج مخاطر المراجعة ومخاطر الاكتشاف المطلوبة لكل منطقة تأكيد.")
    if anyof("تحليل مركب تدفق نسب بنفورد اتجاه فترات tbtrend"):
        add("audit.tbtrend","حلّل ميزان المراجعة عبر الفترات: تدفق مشروح ونسب وبنفورد.")
    if anyof("شجرة حسابات دليل تجميع أب أبناء accttree"):
        add("audit.acctree","تحقق من شجرة دليل الحسابات وجمّع المدين والدائن حتى الجذور.")
    if anyof("إعادة رسم طبق الأصل صورة مرجعية مناطق خطأ لون قاضٍ exact redraw reference regions colour error judge kosif-studio"):
        add("visual.exact_redraw","بوابة إعادة الرسم طبق الأصل: مناطق تبلط الإطار وخطأ لون لكل منطقة وضربات محصورة وحكم قاضٍ ومجسات منطقة قبل الشحن.")
    if anyof("عمال موزعون تصيير شرائح نبضة قلب إيجارة سعة distributed render workers fleet shards heartbeat lease capacity kosif-render-lab"):
        add("render.fleet","بوابة عمال التصيير الموزعين: شرائح تبلط القطعة وعمال أحياء بسعة وإسناد متوازن وإيجارات وبصمات إتمام ومجسات إطار قبل الشحن.")
    if anyof("بصمة وسائط ختم سلسلة مصدر اشتقاق علامة منطقة آمنة basma stamp fingerprint provenance chain watermark safe zone"):
        add("media.basma_stamp","بوابة بصمة الوسائط: سلسلة اشتقاق مبصومة بلا دورات وختم في منطقة آمنة لا يغطي التعليقات وبصمة ختم مشتقة ومجسات عمق قبل الشحن.")
    if anyof("قوى عاملة مجسات تحقق أدوات خارجية إيصالات workforceprobe workforce probe receipt CindyScript DXOpal Pencil NodeBox PhysX libfive"):
        add("render.workforceprobe","بوابة إيصالات مجسات القوى العاملة dec8/dec09/dec11: تنفيذ أصلي بمجس ثابت بلا بديل وبصمات ونطاق محدود وحساب تغطية قبل الشحن.")
    if anyof("خطة مخرج بلا تصيير موجز أساليب directplan director plan plan_only rose_direct"):
        add("direct.directplan","بوابة عقد خطة المخرج plan-only: موجز ونوع ومدة وأساليب ومغلف مختوم بلا ادعاء تصيير قبل الشحن.")
    if anyof("رسم مهارات بطاقات اعتماديات أطلس skillgraph skill cards dependency atlas superskills"):
        add("think.skillgraph","بوابة رسم بطاقات المهارات: ترتيب طوبولوجي ودورات وإغلاق اختيار ووضع رخصة لكل بطاقة قبل الشحن.")
    if anyof("طابور رسائل اعتماد مسودات واتساب msgqueue message queue approval whatsapp"):
        add("audit.msgqueue","بوابة طابور رسائل باعتماد بلا إرسال: عدم تكرار وانتهاء ووسم مستقبل وsend_enabled محظور قبل الشحن.")
    if anyof("وثائقي مصادر أولية سؤال افتتاحي تفصيلة قابلة للفحص ادعاءات موثقة truedoc true-story-video documentary primary sources opening question inspectable detail claims review pack"):
        add("film.truedoc","بوابة عقد الوثائقي بالمصادر الأولية: سؤال افتتاحي ومصادر أولية وأرشيفية بحقوق إعادة استخدام واعتماد وتفصيلة قابلة للفحص داخل صندوق إطار ونبضات تبلط القطعة بسؤال أولا وجواب بعد التفصيلة ومصادر معتمدة وادعاءات موثقة كلها ومراجعة إطارات ومقاس وإشارات SRT وMP4 مع حزمة إنتاج وتعليقات تغطي القطعة ومجسات نبضة ومصدر تتحقق ضد المحسوب قبل الشحن.")
    if anyof("تحرير مشترك إنسان وكيل سجل أفعال سجل عمليات سلسلة بصمات coedit shellx-cut human agent co-edit verb registry op log hash chain"):
        add("film.coedit","بوابة عقد التحرير المشترك إنسان+وكيل: ممثلون بشر ووكلاء بسجل أفعال مشترك عبر أسطح متعددة وسجل عمليات إلحاقي بسلسلة بصمات وسبب لكل عملية ومقاطع يلمسها آخر ممثل وتسجيل شاشة ورندر موثق وتعليقات تغطي القطعة ومجسات مقطع وممثل تتحقق ضد المحسوب قبل الشحن.")
    if anyof("تحرير نص مفرغ قص كلمات صمت إعادة خطوات قابلة للتراجع txedit MakeMyClip FCPXML xmeml transcript editing word cuts silence retake"):
        add("film.txedit","بوابة عقد تحرير النص المفرّغ: كلمات موقتة بمقاطع وقص صمت وإعادة وكلمات بخطوات قابلة للتراجع بسلسلة بصمات وتصدير MP4 وFCPXML وxmeml وفحص قص وتعليقات تغطي القطعة ومجسات مقطع وكلمة تتحقق ضد المحسوب قبل الشحن.")
    if anyof("عقدة تحرير تولي مقترحات معاينة أمر دليل إطار leasecut CutVoke lease proposals preview approval commit"):
        add("film.leasecut","بوابة عقد تولّي التحرير بالمقترحات: مقاطع على مسارات وإيجارات تولٍّ لحامليها بشرًا ووكلاء ومقترحات قص ونقل وتعليق وتدرج وصوت بمعاينة مبصومة واعتماد قبل الالتزام ودليل إطار وتعليقات تغطي القطعة ومجسات مقطع وحامل تتحقق ضد المحسوب قبل الشحن.")
    if anyof("جسر FCPXML زمن كسري دفتر كتابات بصمة متوقعة صندوق رمل عرض سعر تأكيد شريط معاينة تسليم fcpbridge fcp-mcp-server rational journal expected_sha256 undoable sandbox quote confirm filmstrip deliver"):
        add("film.fcpbridge","بوابة عقد جسر FCPXML: مقاطع بزمن كسري دقيق تبلط القطعة ومصدر داخل صندوق بمحلّل آمن وبلا واجهات خاصة ودفتر كتابات قابلة للتراجع بسلسلة بصمة متوقعة وتوليد بعرض-تأكيد تحت سقف وشريط معاينة مراجع قبل التسليم وتصدير MP4 وFCPXML وتعليقات تغطي القطعة ومجسات مقطع ودور تتحقق ضد المحسوب قبل الشحن.")
    if anyof("مكتبة حركة دراسة مرجعيات رفعات رسمية حركات مقاسة موسومة ريمكس تشابه لوحة إطلاق واجهة حقيقية movelib motion library references official moves remix similarity storyboard real UI"):
        add("film.movelib","بوابة عقد مكتبة الحركة: موجز معلن ومرجعيات رفعات رسمية تُدرس ولا تُشحن بتفكيك إطار بإطار يغطي 90% وحركات مسماة ومقاسة وموسومة بالوظيفة وريمكس يبلط القطعة بتحويل وتشابه بحد أقصى 0.65 وبلا أصول منسوخة ومن مرجعين ولوحة إطلاق 4-6 إطارات بواجهة حقيقية وتصدير MP4 بنسبة ومجسات مقطع وحركة تتحقق ضد المحسوب قبل الشحن.")
    if anyof("شوريل كود حتمي مصدر محلي عشوائية ساعة نقاط تحقق التقاط إطارات منفذ مقياس showreel garden deterministic code rendered local source random wall clock checkpoints capture frames viewport device scale"):
        add("film.showreel","بوابة عقد الشوريل المُصيَّر بالكود حتميًا: مصدر صفحة/مشهد محلي مبصوم بلا عشوائية ولا ساعة حائط ولا جلب بعيد وأصول محلية مبصومة، مشاهد تبلط القطعة بنص شاشة، نقاط تحقق script/theme/outline معتمدة قبل الالتقاط، بيان التقاط إطارات متجاورة 0..N-1 ببحث frame/fps ومنفذ عرض × مقياس جهاز يساوي مقاس التصدير وبلا ساقط أو مكرر، تعليقات داخل مشهدها، وتصدير MP4 بنسبة ومجسات مشهد تتحقق ضد المحسوب قبل الشحن.")
    if anyof("عيّنة أولًا إعدادات مؤكدة بصمة موجة وقفات أنفاس أخطاء OCR تعليقات رأس متكلم samplecut editonny sample first confirmed settings hash waveform pauses breaths mistakes captions talking head"):
        add("film.samplecut","بوابة عقد التحرير بالعيّنة أولًا: مصدر لقطات محلي مبصوم غير مرفوع ومولّدات خارجية بتصريح صريح فقط، إعدادات مؤكدة ببصمة تُعاد حسابها، مقاطع تبلط القطعة بسبب قطع مفحوص ضد الموجة، عيّنة 8–15 ثانية معتمدة قبل التصيير الكامل، تعليقات موثّقة بقراءة OCR، مشاهد حركة برخص أصول معلنة، صوت ضمن 1 LUFS وتصدير MP4 بنسبة مؤكدة مع تحقق إطارات وبصمة ومجسّات مقطع عند زمن")
    if anyof("نوابض كوريغرافيا تدرّج تثبيت تخميد صلابة كتلة فحص إطارات إصلاح حبيبات springseq remotion spring choreography stagger clamp damping stiffness mass inspect frames fix grain"):
        add("film.springseq","بوابة عقد كوريغرافيا النوابض حتمية الإطارات: تركيبة بلا عشوائية ولا ساعة حائط، تسلسلات تبلطها بدقة الإطار، نابض تخميد وصلابة وكتلة وتدرّج واستيفاء مثبّت الطرفين وقيمة محسوبة عند إطار، حلقة تصيير–فحص–إصلاح بمسودة مبصومة وبصمة نهائية مختلفة ومعتمدة، تعليقات متزامنة الكلمات وطبقات معلنة الرخصة وتصدير MP4 بمقاس التركيبة مع تحقق ومجسّات تسلسل عند إطار")
    if anyof("إيقاع بارات قطعات حقائق استشهاد محاذاة قسرية كلمات لحام موسيقى مراحل خط barcut motion video beat cut bar splice facts citations forced alignment pipeline stages"):
        add("film.barcut","بوابة عقد فيديو الحركة المقطوع على الإيقاع: سطور نص تستشهد بحقائق موثّقة المصدر، محاذاة قسرية بثقة 0.8 على الأقل وكشوفات على كلمات منطوقة، مشاهد تبلط المدة وقطعات على شبكة الإيقاع، موسيقى ملحومة عند حدود البارات وخفض تحت الكلام، مراحل خط facts..social مرتبة مبصومة وفحص نظيف ولقطة قبل التصيير، طبعة أسلوب بخطوط مفتوحة وإعادة أسلوب مشروع منفصل، جهارة وMP4 رئيسي وترميز اجتماعي ومجسّات مشهد عند زمن")
    if anyof("مكدّس حركة اختيار توصية هدف رموز توقيت تخفيف حركة مخفّضة كتالوج نبضة مسح تثبيت تدقيق روبرك motionstack awesome motion design stack recommend target tokens easing reduced catalog pulse scan audit rubric"):
        add("film.motionstack","بوابة عقد اختيار مكدّس الحركة: كل مهمة تعلن هدفًا ووظيفة حركة ومكدّسها يساوي التوصية المحسوبة، ورموز توقيت مرتبة وتخفيف cubic-bezier صالح وتدرّج محدود، وحركة مخفّضة تكرّم prefers-reduced-motion، وكتالوج كل مكدّس مستخدم يربط مصدره الأساسي بنبضة مؤرخة طازجة، ومهارات ممسوحة ومبصومة لا تُثبّت إلا لمهمة معلنة، وتدقيق حركة ويب وروبرك متوسطه 4 على الأقل والتقاط مبصوم لكل مهمة ومجسّات مكدّس تتحقق ضد المحسوب")
    if anyof("وضعية كرتون حتمية هيكل عظمي مفاصل سحق مدد مزامنة شفاه إطارات toonpose animeStudio deterministic cartoon pose rig ik squash viseme lipsync"):
        add("film.toonpose","بوابة عقد وضعية الكرتون الحتمية: هيكل عظمي شجرة واحدة بجذر واحد، ومقاطع بمفاتيح مرتبة تسمّي مفاصل الهيكل، وسلاسل IK بعظمتين تصل إلى الهدف أو يُعلن القصّ، ووضعية دالة نقية في المستند والزمن بهاشات إطارات متطابقة خارج الترتيب، وسحق حافظ للحجم، وviseme يطابق سعة الصوت، وتسلسل يبلط المدة وتصديرات مبصومة ومجسّات وضعية ضد المحسوب")
    if anyof("استوديو شورت محلي خطافات شاذات وسيط قص صمت إعادات تعليقات shortpack video-agent-skills shorts studio hooks outliers median cuts srt"):
        add("film.shortpack","بوابة عقد استوديو الشورت المحلي: مجلد عمل واحد بأسلوب 1080x1920 عند ‎-14 LUFS، وثلاثة خطافات مسجّلة وإعادة خطاف داخل 15 ثانية وطول 30-60 ثانية بإيقاع الصانع، وشاذات مقاسة ضد الوسيط، وصمت وإعادات تُقص من توقيتات الكلمات، وتعليقات في منطقة الأمان ونص SRT مبصوم، وتحريرات بمخرجات mp4+srt+post ومجسّات ضد المحسوب")
    if anyof("دفتر إطارات مرقمة مجلد إطارات فجوات إمساك بينغ بونغ ورقة سبرايت flipbook formmorpheus numbered frames pingpong sprite"):
        add("film.flipbook","بوابة عقد استيراد دفتر الإطارات المرقّمة: مجلد إطارات يُمسح مقاسًا، وأرقام فريدة بلا فجوات، ولوحة واحدة مبصومة، وإمساكات 1-12 تبلط الخط الزمني، وحلقة/بينغ بونغ محسوبة، وشبكة سبرايت وتصديرات مبصومة ومجسّات ضد المحسوب")
    if anyof("ما فقده المخرج مصدر مجرى ساقط ترجمة فصول لون قنوات sourcecarry ffmpeg-skill source_carry dropped stream loss"):
        add("film.sourcecarry","بوابة عقد ما فقده المخرج من مصدره: جسّا ffprobe حقيقيان مبصومان، وكل مجرى مصدر محمول أو سقوطه معلن بسبب، ودقة ومعدل إطارات وقنوات ومعدل عينة ولون وفصول لا تهبط بلا إعلان، ومدة ضمن السماحية ولا فقد وهمي")
    if anyof("موجز واحد قصتين أسلوبين محتوى نفسه تباين twocut dojo-video-agent one brief two cuts same content contrast styles"):
        add("film.twocut","بوابة عقد موجز واحد بقصّتين: مشاهد بمعرّفات وترتيب وتوقيت ونص وقيم متطابقة ببصمة محتوى واحدة، وأسلوبان مسمّيان بخلفيتين متباعدتين قياسًا، وتباين كل أسلوب محسوب و4.5 على الأقل، ومشاهد تبلط الخط الزمني بلا فجوة أو تداخل، ونص ملائم عند مقياس الخط، وقصّتان مصيّرتان محليًا وبصمتا تصييرهما تختلفان والمحتوى لا يختلف")
    if anyof("مصدر طويل شورتات معنونة تخطيطات خطاف سياسة نشر clipgrid clip-grid long source captioned shorts layouts hook policy"):
        add("film.clipgrid","بوابة عقد مصدر طويل إلى شورتات 9:16 معنونة: مرشحو أفضل خطاف بلا تداخل داخل المصدر وضمن حدّي السياسة وكل رفض بسبب، وثمانية تخطيطات تبلط الإطار، وتعليقات أربع كلمات داخل المقطع ونافذة خطاف 3 ثوانٍ، ونشر بسياسة معتمدة لمنصات معروفة فقط، وورقة اتصال مصيّرة محليًا مبصومة")
    if anyof("لحظات ردود فعل ضحك دردشة كاميرا افتراضية صمت مميت تعديلات محادثة clipchat clippy reaction ranked moments virtual camera dead air chat edits"):
        add("film.clipchat","بوابة عقد لحظات مرتّبة بردود الفعل إلى مقاطع 9:16: درجة من خطاف وضحك وعلوّ صوت ودردشة واختيار أفضل اللحظات بلا تداخل وكل رفض بسبب، وكاميرا افتراضية تُبقي المتحدث داخل القص بمقياس محدود وحركة ناعمة، وقص صمت مميت محاسَب داخل كل مقطع، وحزمة منشور كاملة لكل مختار، وتعديلات دردشة بسلسلة هاش قابلة للتراجع، وورقة اتصال مصيّرة محليًا مبصومة")
    if anyof("تخطيط مشهد لحام تعليق على اللحام خصوصية نص مفرغ قص نقرة دبلجة seamstack openshorts per-scene layout seam captions transcript privacy recut dub"):
        add("film.seamstack","بوابة عقد تخطيط لكل مشهد وتعليق على اللحام: لحظات بلا تداخل ضمن حدّي مدة وعدد ودرجة، وتخطيط كل مشهد محسوب من محتواه والمشاهد تبلط المقطع، ووجوه خالية من شريط التعليق الجالس على اللحام، ونص مفرّغ وحده يغادر الجهاز وفيديو أو صوت في الحمولة يحظر، وقص نقرة كلمة ودبلجة تلائم المقطع، وعمليات وكيل مرتبة ونشر باعتماد صريح، وورقة تخطيط مصيّرة محليًا مبصومة")
    if anyof("مراحل خط إنتاج اعتماد ذوق خطافات نبضات أفضل مأخذ جدولة أخيرًا stagegate ai-skills staged pipeline taste approval hooks beat map best take schedule"):
        add("film.stagegate","بوابة عقد خط إنتاج فيديو قصير: عشر مراحل بترتيب الخط كل منجزة بأثر مبصوم، ومراحل الذوق باعتماد بشري صريح والجدولة أخيرًا بكل الاعتمادات قبلها، وخمسة خطافات على الأقل بمجموع موزون معاد حسابه والموصى به هو الأقصى، وخريطة نبضات تبلط المدة وأولها نبضة خطاف داخل 3 ثوانٍ، ومأخذ كل جملة هو الأفضل بين القصات المدققة، ورخصة صوت معروفة ونسب حاضر، ولوحة مراحل مصيّرة محليًا مبصومة")
    if anyof("مسارات وكلاء طابور اختبار مراجعة نموذج آخر طابور دمج تنظيف قديم lanequeue mestrecs worktree lanes test queue cross-model review merge queue stale cleanup"):
        add("film.lanequeue","بوابة عقد مسارات وكلاء متوازية: مساحة وفرع لكل مسار ومجموعات ملفات منفصلة زوجيًا، واختبارات متسلسلة بلا تداخل كلها ناجحة، واعتماد نموذج آخر مربوط برأس المسار الدقيق، ودمج بترتيب واحدًا تلو الآخر بعد الاختبار والمراجعة مع فحص نشر، وتنظيف قديم بمعاينة أولًا ولا يزيل إلا المدمج النظيف القديم كفاية، ولوحة مسارات مصيّرة محليًا مبصومة")
    if anyof("سير شحن إعداد ملتزم استقلالية استئناف موزع بوابة جودة ملكية shipflow open-mercato committed config autonomy resume dispatcher qa gate ownership"):
        add("film.shipflow","بوابة عقد سير شحن بإعداد ملتزم واحد تربطه كل خطوة، وعقد استقلالية لا يسأل أبدًا وغيره يسلّم بتسليم مسجل، واستئناف من أول خطوة غير معلّمة بنقاط حفظ لكل خطوة، وموزّع يشخّص ويصنّف ويسلسل حسب الصنف بلا إعادة تنفيذ أو تكرار، ودمج بعد نجاح الجودة والمراجعة والتحقق بترتيب زمني ووسوم الإعداد، وتثبيت وترقية وإزالة لا تمس إلا المملوك وتحريرات محلية محفوظة، ولوحة مصيّرة محليًا مبصومة")
    if anyof("توجيه مهارات كتالوج فهرس درجات جودة بحث خطة تغطية تثبيت أدوات skillroute TerminalSkills skill catalog index quality scores search minimal plan install paths"):
        add("film.skillroute","بوابة عقد توجيه مهارات: كتالوج SKILL.md مستقل بمسارات قانونية ورخص متساهلة، وفهرس يطابق الكتالوج مرتبًا بلا أشباح أو تكرار، ودرجات جودة 0-100 ودون العتبة لا يُوجَّه إليه، وترتيب بحث معاد حسابه، وخطة تغطية دنيا دقيقة معاد حسابها، ومسارات تثبيت لكل أداة للمهارات المخططة فقط، ولوحة مصيّرة محليًا مبصومة")
    if anyof("تحرير أسلوب متعلم مأخذ خام هواء ميت مآخذ مكررة تعليقات كلمات زوم بطاقات قائمة افتتاحية خاتمة stylecut spaghetticode learned style raw take dead air retakes captions zooms checklist cards"):
        add("film.stylecut","بوابة عقد تحرير بأسلوب متعلَّم: صمت طويل ومآخذ مبكرة للسطر المكرر تُحذف وآخر مأخذ يبقى، وكل كلمة محفوظة معلّقة معاد توقيتها بعد القص والافتتاحية، وزوم بالمقياس والفجوة المتعلَّمين وبطاقات قائمة بترتيب الكلمات، وافتتاحية معنونة وخاتمة إعجاب ومتابعة، وملف أسلوب معاد من التاريخ وأدوات محلية غير مدفوعة، ولوحة مصيّرة محليًا مبصومة")
    if anyof("ترجمة ثنائية اللغة طوابع زمنية معجم وسوم متكلمين سرعة قراءة مسودة منتهية loopback subloom SubLoom bilingual subtitles 1-to-1 timestamps glossary speaker tags"):
        add("film.subloom","بوابة عقد ترجمة ثنائية اللغة دون اتصال: خرج 1-إلى-1 صارم بمعرّفات وأزمنة المصدر، وتصديرا SRT ثنائي وهدف فقط معاد حسابهما حرفيًا، ومعجم بمقابل معتمد واحد ولا محظور، ووسوم متكلمين بأول ظهور، وقراءة داخل حدود cps، وكل إشارة منتهية بلا مسودة بعدها، ومحرك loopback غير مدفوع، ولوحة مصيّرة محليًا مبصومة")
    if anyof("نسخ لقطات اعتماد صريح إطار أول آخر مراجع شخصية ملابس عالم قائمة قص ملاحظات مثبّتة shotstack framewright shot versions immutable approval endpoints references cutlist"):
        add("film.shotstack","بوابة عقد مكدّس نسخ لقطات: نسخ ثابتة ببصمات معادة، واعتماد صريح واحد أحدث لكل لقطة وهو في القص، وإطارا أول/آخر معتمدان طرفا القص، ومراجع شخصية وملابس وعالم متسقة، وقص بترتيب معلن ومدة وقائمة معاد حسابهما، وقصد وملاحظات مثبّتة داخل الإطار، واستوديو محلي غير مدفوع، ولوحة مصيّرة محليًا مبصومة")
    if anyof("رسمة طبقات تجهيز شخصية شبكة عظام فيزياء شعر تعبيرات رمش نظر فيزيمات مزامنة شفاه layerrig catchlight illustration layers 2.5D rig mesh hair physics visemes lip sync"):
        add("film.layerrig","بوابة عقد تجهيز رسمة طبقات 2.5D: طبقات مرتّبة z ببصمات معادة وأنواع مطلوبة حاضرة، وشبكات أوزان ربطها تجمع واحدًا ومجاميع معادة، وفيزياء شعر سليمة، وتعبيرات ورمش متميز ونظر محدود، و21 فيزيمة بأشكال فم متميزة، وتعليقات مثبّتة على طبقات، وتجهيز محلي غير مدفوع وكاميرا وميكروفون محليان وبصمة نموذج معادة، ولوحة مصيّرة محليًا مبصومة")
    if anyof("هيكل عظمي عظام مطابقة أوقات تشغيل وضعية إطار جلود آلة حالة conformrig open-bone skeletal bones runtimes parity pose golden state machine skins"):
        add("film.conformrig","بوابة عقد هيكل عظمي واحد الوضعية نفسها على كل وقت تشغيل إطارًا بإطار: هرمية عظام متجذرة بلا دورات، وقيود IK على عظام موجودة وجلود معلنة، ومداخل آلة حالة مكتوبة وحالات معلنة، وحالات ذهبية بقنوات وضعية ورسم وأحداث وصوت وحالة مبصومة، وثلاثة أوقات تشغيل محلية على الأقل تكافئ كل حالة ذهبية إطارًا بإطار بصفر اختلافات، وصيغة مفتوحة بلا قفل بائع وبصمة نموذج معادة، ولوحة تكافؤ مصيّرة محليًا مبصومة")
    if anyof("صورة طبقات شبكة دبابيس رمش تنفس تدفق خصلة تصدير silkmesh jeff-live2d layered still mesh pins blink breath flow strand export"):
        add("film.silkmesh","بوابة عقد صورة ثابتة طبقات تتنفس وترمش وتتدفق: ثماني طبقات شفافة على الأقل صاعدة z، وشبكات مثلثات مقسّمة بأعداد معادة، ودبابيس وأوزان داخل الطبقة بأوضاع خصلة وخطي وصلب، ورمش وتنفس إجرائيان سليمان وتدفق سلس لا يمزق الشبكة، وتصدير 60 إطارًا WYSIWYG بعدد إطارات معاد، وثلاث جولات QA ناجحة، ووقت تشغيل محلي بلا اعتمادات وبصمة نموذج معادة، ولوحة شبكات مصيّرة محليًا مبصومة")
    if anyof("مشاهد فحص تخطيط لوحة قصة سرد مانيم تداخل هوامش gxinspect manimgx manim scenes inspect layout storyboard narration overlap margins"):
        add("film.gxinspect","بوابة عقد مجموعة مشاهد بأسلوب Manim قابلة للفحص دون مشاهدة الفيديو: ثلاثة مشاهد على الأقل وبعد mixed أو 3d، وأجسام داخل الإطار بتداخل 25% على الأكثر معاد حسابه، وهامش آمن ونص وتباين مفحوصة لكل جسم، ولوحة قصة ببصمات مصغرات معادة، وسرد say مرتب 90-220 كلمة بالدقيقة، وخط زمني بإطارات معادة وتصيير محلي بسرعة معادة، ورخصة مصدر متساهلة وتوزيع مصدر فقط مع عجلات GPL وبصمة نموذج معادة، ولوحة قصة مصيّرة محليًا مبصومة")
    if anyof("اعتماد شكل أنيماتيك حامل إيقاعات بوابة أولى ثانية شرائح twogate emaki style frames animatic carrier beats gate1 gate2 anti-slideshow sketch"):
        add("film.twogate","بوابة اعتمادين قبل التصيير النهائي: موجز ومفهوم وحامل وملف تصميم كل قرار فيه لماذا، وإيقاعات تبلّط المدة على شبكة الموسيقى وسلسلة حامل غير منقطعة و70% على الأقل تحولات حامل بلا شرائح، وبوابة أولى إطارات أسلوب بجودة نهائية مبصومة معتمدة قبل أنيماتيك نصف الحجم بمزيج صوت حقيقي وفحص ونقد، وبوابة ثانية قبل النهائي المحلي غير المدفوع بإطارات وبصمة نموذج معادة، ولوحة بوابات مصيّرة محليًا مبصومة")
    if anyof("رقبة فك فابريك انزلاق تماس زاويتان خلوص وميض مطر رذاذ meshdirector neck jaw fabrik slip two-view clearance flash rain splash lut parity"):
        add("film.meshdirector","بوابة دلتا Motion Mesh Director V4: منحنى رقبة وفك مقفل SHA، FABRIK بأطوال عظام محفوظة، انزلاق أرضي وتماس داخل 1.5px، اتفاق زاويتين، خلوص بأصغر فجوة وإطار أسوأ، معدل وميض WCAG، مطر حتمي بطبقات عمق وتيجان رذاذ وسرعة حدية، LUT .cube أصلي، تكافؤ منحنى متعدد اللغات، واختيار أدوات بالوسوم")
    if anyof("دراما قصيرة تسليمات إنجيل شخصيات تدقيق بصري موسم حلقات بصمة صوت comicdrama wind-comic short drama handoff bible audit mock frame voice budget season"):
        add("film.comicdrama","بوابة عقود دراما قصيرة من سطر واحد: سلسلة أدوار بالترتيب كل تسليم مبصوم بسابقه، وإنجيل شخصيات مقفل بلا انحراف، وتدقيق بصري تحت الأرضية يُعاد داخل سقف المحاولات، وmock موسوم لا يشحن نهائيًا، وإطار مصيّر يساوي المعلن تمامًا، وبصمات صوت لكل شخصية، وميزانية مشاهد تجمع للكليات، وفصول تنقسم حلقات بلا فقد أو إعادة ترتيب، وكل مزوّد محلي أو mock")
    if anyof("سبورة سوداء محور أطراف مخرج رئيسي فضاء اسم استئناف لقطة سلسلة مفاتيح hubboard kineo blackboard hub spokes namespace resume snapshot keyring"):
        add("film.hubboard","بوابة استوديو سبورة سوداء محور وأطراف: مخرج رئيسي واحد يوزع مراحل الاستيعاب والشخصية ولوحة القصة والصوت والتصيير بالترتيب، ومداخل سبورة مرقمة ومصدّرة لكل فضاء اسم ومبصومة بسابقها، وطرف يكتب فضاءه فقط ولا رسائل طرف لطرف ولا قراءة مستقبل، واعتمادات مراجع سلسلة مفاتيح فقط وسر على السبورة يحظر، وبيانات مشروع محلية نسبية ومزوّدون محليون، ولقطة استئناف معادة والمنجز لا يعاد، ولوحة سبورة مصيّرة محليًا مبصومة")
    if anyof("مقاطع كلمة سرد إشارات بصرية وصلة سلسة إطار نقي مؤثرات wordsect kinetic words cues pure join sfx sections seamless narration"):
        add("film.wordsect","بوابة مقاطع موقّتة بالكلمة ووصلات سلسة: كلمات سرد مرتبة غير متداخلة تبلّط كل مقطع، وكل إشارة بصرية تهبط داخل امتداد كلمتها، وحالة إطار دالة نقية في الزمن، وكل مقطع يفتح من حالة إغلاق سابقه الدقيقة، وإشارات صوت تحاذي بداية كلمة، ومزوّدا صوت وتصيير محليان وخدمات صوت مدفوعة تحظر، ولوحة مقاطع مصيّرة محليًا مبصومة")
    if anyof("حزم مهارات موشن تثبيت مختار مجلد حقائق مصدر رسم بياني تجميد تماس مسبار packcheck motion skills packs install folder facts chart handover freeze contact probe self-check"):
        add("film.packcheck","بوابة حزم مهارات موشن مفحوصة ذاتيًا: عدّات الحزم تجمع للكل المعلن وكل مهارة في حزمة واحدة، ومجموعة التثبيت مهارات الحزم المختارة بالضبط، وكل مجلد مثبت يحمل SKILL.md ومراجع وأدوات تجميد/تماس/مسبار، وكل حقيقة تتبع لملف وسطر بصمته تعاد وفيه القيمة، وإطارات الرسم تعاد بدقة وتهبط على القيم الحقيقية، وتسليم التجميد والتماس والمسبار يطابق المعلن، ورخص متساهلة وأوقات تشغيل محلية، ولوحة حزم مصيّرة محليًا مبصومة")
    if anyof("تدقيق تخطيط مشاهد شرح إطار آمن تداخل ملاءمة نص سرد تبليط إعادة تصيير انتقائية layoutaudit explainer scenes layout frame overlap textfit voice tiling selective rerender manim"):
        add("film.layoutaudit","بوابة مشاهد شرح مدقّقة التخطيط: كل صندوق عنصر داخل هوامش الإطار الآمن، وصناديق المشهد لا تتداخل فوق التسامح إلا طبقيًا قصدًا، والنص يلائم صندوقه بحجم خطه، والسرد يلائم مدة المشهد بمعدل الكلام مع صمت رأس وذيل، والمشاهد تبلّط الكلي المعلن بلا فجوات، ومجموعة إعادة التصيير المتغيرة بصمتها وتابعوها بالضبط، والمصيّر والصوت محليان، ولوحة مشاهد مصيّرة محليًا مبصومة")
    if anyof("تجميد مصادر موجز مرشحون رخصة معاينة احتياج لقطة sourcefreeze sources freeze brief candidates licence audition renderer"):
        add("film.sourcefreeze","بوابة تجميد مصادر موجز: مشاهد الموجز تبلّط الكلي المعلن، وكل احتياج لقطة يقارن مرشحين على الأقل ويختار الأعلى درجة أو يبرّر، وكل مرشح يسجل مزوّدًا ورخصة مسموحة، والمختار مجمّد ببصمة تعاد، وتغطية معاينته تلائم العتبة، والمصيّر وبديله محليان، ولوحة احتياجات مصيّرة محليًا مبصومة")
    if anyof("صفحة واحدة ساعة افتراضية إطارات التقاط لقطات تماس إعادة تصيير frameclock page virtual clock frames capture snapshot rerender"):
        add("film.frameclock","بوابة صفحة واحدة بساعة افتراضية: صفحة HTML محلية بصمتها تعاد وبلا مراجع بعيدة، وشبكة الإطارات حتمية، وكل إطار ملتقط بلا ساقط، وفحوص النص المبتور والحجب والإيقاع نظيفة ومكوث النص كافٍ، واللقطات تغطي كل مشهد، وإعادة التصيير الجزئية تلمس المتغير فقط، وصفر اعتمادات ومشفّر محلي، ولوحة مشاهد مصيّرة محليًا مبصومة")
    if anyof("مشهد منمط مستند رقع متدفقة محركات بكسلات إصلاحات جاهزة scenetype typed scene patches deterministic engines pixels fixes"):
        add("film.scenetype","بوابة مشهد مُنمّط واحد وبكسلات واحدة: المشهد مستند مُنمّط مدقّق صفر أخطاء، وكل خطأ مسودة بإصلاح جاهز، والرقع المتدفقة بالتسلسل على الأساس، ومحركات التصيير تتفق بكسلًا، وحلقة نظر وإصلاح، وأصول ومصيّر محليان، ولوحة مشهد مصيّرة محليًا مبصومة")
    if anyof("صفحة واحدة فيلم كامل فخاخ حركة نسب أبعاد دفعة onepage one page film anim traps aspects batch seek"):
        add("film.onepage","بوابة صفحة واحدة هي الفيلم كله: صفحة HTML تعلن مدتها ورسالتها وتُحلَّل كالفيلم، ومسح فخاخ الحركة نظيف بلا ساعة حائط ولا عشوائية بلا بذرة، والنسب الخمس وذروة مزج الصوت وإزالة تكرار الدفعة تعاد، ونقد وموافقة، ومصيّر محلي، ولوحة صفحة مصيّرة محليًا مبصومة")
    if anyof("مخطط رسم نظر إصلاح حلقة عقد تباين sketchloop diagram sketch loop nodes contrast chain grid"):
        add("film.sketchloop","بوابة رسم مخطط ونظر وإصلاح وتكرار: مصدر المخطط يُحلَّل بعقده وحوافه، وأطول سلسلة مسقوفة وبلا دورات، وأقران المستوى على شبكة، وتباين الحبر كافٍ، وحلقة إصلاح قصيرة، ومخرجات ثلاثية مبصومة وخط محلي، ولوحة مخطط مصيّرة محليًا مبصومة")
    if anyof("ملاحظات خط يد حبر حروف تصريحية صفحات noteforge handwriting notes ink allograph layout collision"):
        add("film.noteforge","بوابة ملاحظات تصريحية تُرسم حبرًا بخط اليد: مصدر ملاحظة يُحلَّل في مستند واحد، وكل حرف يتشوّه فريدًا من البذرة، والتخطيط أعمدة وصفحات بلا تصادم مع الأشكال العائمة، ومخرجات مصدر وصورة وPDF مبصومة، ومصيّر وخط محليان، وصفحة ملاحظات مصيّرة محليًا مبصومة")
    if anyof("خط زمني وكيل نقطة تفتيش فرق تراجع موتيف ترجمات weftcut timeline agent checkpoint diff undo motif captions"):
        add("film.weftcut","بوابة خط زمني محلي يقوده وكيل خارجي: صفوف A/B-roll وترجمات وموتيفات، وجلسة نقطة تفتيش عملياتها تهبط على المقاطع المشحونة وفرق changed/new/gone وتراجع، وموتيفات دالة نقية في الإطار، ومكدس رأس تشغيل وتحليل لقطات وصمت، وسطح أدوات حلقة محلية وبلا نموذج مدمج، ولوحة خط زمني مصيّرة محليًا مبصومة")
    if anyof("حرف إطار خط استخدام خاص عرض تقدم هيكل أطراف glyphflip glyph frame font private-use advance skeleton limbs"):
        add("film.glyphflip","بوابة كل إطار فيها حرف: حركات صفوف نقاط ترميز استخدام خاص متتالية، وعرض تقدم واحد فلا يتحرك النص المحيط، ومكوثات يدوية نبضات، وهيكل مخبوز بعظام ثابتة، ومتغير أطراف فقط أي حرف جسده، وإعادة خبز عند تغيير النسب، ولوحة حركات مصيّرة محليًا مبصومة")
    if anyof("صلصال إيقاف حركة منحوت مسافة موقعة بصمة إبهام زحف clayset clay stop-motion sculpt signed-distance thumb dent crawl"):
        add("film.clayset","بوابة صلصال إيقاف-حركة منحوت بالكود: قطع أشكال مسافة موقعة تذوب بوصلة smooth-min ونتوءات وبصمات إبهام تكسر الكمال، وشمعي مطفي لا يلمع إلا العيون والخرز، ووضعيات متدرجة 12 في الثانية والسطح يزحف، ومجموعة مصغرة بخلفية ورقية ومفتاح دافئ، ولمس أرض وملء إطار مقاسان، وورقة تماس مصيّرة محليًا مبصومة")
    if anyof("صلصال نص مشاهد بطاقات رمش ترجمة clayscript clay script scenes cards blink captions cache"):
        add("film.clayscript","بوابة فيلم صلصال مكتوب نصًا عاديًا: ترويسة استوديو وطاقم وكتلة لكل مشهد، وعينات وضعيات بلا تداخل ولا عوم ولا انزلاق قدم، وحوار موقّت من كلماته وترجمة مقروءة، وبطاقات بلا Blender تتكلم وترمش، وبصمة لكل مشهد فالمتغير وحده يعاد تصييره، ولوحة مشاهد مصيّرة محليًا مبصومة")
    if anyof("بينيات مفتاحين استيفاء اعوجاج شبكة tweenflow in-betweens keyframes smoothstep warp gif"):
        add("film.tweenflow","بوابة بينيات من مفتاحين: ضربة بضربة ونقطة بنقطة، واستيفاء خطي أو smoothstep وتباعد مقاس، وأكبر قفزة لكل إطار مقاسة، وشبكة مسحوبة تعوّج مثلثًا بمثلث والمطوي يحظر، وGIF متحرك حقيقي محلي، ولوحة إطارات مصيّرة محليًا مبصومة")
    if anyof("مسرح مائل أطلس سبرايت محاور جدران تباين tiltstage diorama sprite sheet atlas pivot wall contrast"):
        add("film.tiltstage","بوابة أصول 2.5D ككود على مسرح واحد مائل: كاميرا وإضاءة مشتركتان، وملف مساحة يضبط الخلية والارتفاعات والجدران، وحزم أطلس بلا تداخل ومحاور داخل الإطارات، وتصيير مرتين ببصمتين متطابقتين، وتباين سمة مقاس، وورقة سبرايت مصيّرة محليًا مبصومة")
    if anyof("قص رسمة معتمدة أجزاء وضعية خمول حركة هجوم درزات غرس قدم مدى partpose approved drawing cut parts pose idle move attack seam foot reach"):
        add("film.partpose","بوابة قص رسمة معتمدة واحدة إلى أجزاء على حوافها ووضعها: أجزاء مسماة تقسم البكسلات المعتمة تمامًا ودرزات تتبع تغيرات اللون، وخمول وحركة وهجوم بتحويلات صحيحة وكل إطار يركّب فعلًا، وخطوات أجزاء تحت سقف وأقدام مغروسة على خط الأرض وهجوم يصل بمدى معلن، وورقة وضعيات مصيّرة محليًا مبصومة")
    if anyof("ترقيع إحداثي إطارات اضطراب وميض مراساة إيصال patchsmith coordinate patches churn flicker anchor receipt"):
        add("film.patchsmith","بوابة تحريك بالترقيع الإحداثي: شبكة رئيسة ولوحة، وإطارات مشتقة برقَع إحداثية لا إعادة رسم بلا no-op أو تكرار، واضطراب ووميض A-B-A ومراسٍ ثابتة وانحراف ظلية بسقوف مقاسة، وإيصال PASS صارم يعاد من JSON القانوني فيبطل بأي تغيير، وورقة مصيّرة محليًا مبصومة")
    if anyof("التقاط شبكة عينات خشنة قفل لوحة تنظيف قناع اختيار snapforge snap grid palette lock cleanup mask pick"):
        add("film.snapforge","بوابة فن بكسل بالكود مثبتة بالتقاط: عينات خشنة تلتقط خلايا شبكة حقيقية بخطأ مقاس، وألوان مقفلة على أقرب لون مقفل، ومعزولات تنظف، وحركة داخل قناع فقط وخارجه مطابق، وصفحة اختيار بشري بمرشحين، وورقة مصيّرة محليًا مبصومة")
    if anyof("تيار JSONL سجل مناطق ترتيب رسام صارم semapix stream registry regions painter strict"):
        add("film.semapix","بوابة مصدر بكسل دلالي: تيار JSONL بأنواع مسجلة ومناطق مسماة ترسم بترتيب رسام معلن، وتداخل مقاس، ووضع صارم يرفض ما يتخطاه المتساهل، وورقة مصيّرة محليًا مبصومة")
    if anyof("وصفة ورقة أطلس APNG قص حزم إعادة بناء atlaspack recipe sheet atlas apng trim pack roundtrip"):
        add("film.atlaspack","بوابة تجميع وصفة بكسل واحدة إلى ورقة وأطلس وAPNG: قص الإطارات وحزمها بلا تداخل، وأسماء مستعارة للمكرر، وإثبات بإعادة بناء كل إطار من الورقة والأطلس وفك APNG راجعًا لبكسلات الوصفة، ومخرجات مصيّرة محليًا مبصومة")
    if anyof("مواصفة بكسل أوامر أقنعة معاينة تعديل منطقة فك PNG gridpix spec commands masks preview edit decode"):
        add("film.gridpix","بوابة مواصفة بكسل قابلة للتحرير عند الدقة الأصلية: لوحة وأوامر صحيحة وأقنعة بحدود مقاسة، ومعاينة أقرب جار، وتعديل منطقة يثبت أن الداخل فقط تغير، وفك PNG راجعًا لبكسلات المواصفة، ومخرجات مصيّرة محليًا مبصومة")
    if anyof("عظام كبسولة نقاط مطالبة بكسلات بقايا وضعية capsuleclaim bones capsule points claim leftover pose"):
        add("film.capsuleclaim","بوابة مطالبة عظام كبسولية بالبكسلات: نقاط مسماة فقط، وكل بكسل معتم يطالب به أقرب عظم كبسولي، وبقايا وحدود مقاسة، ووضعيات تثبت من البكسلات المركبة، وورقة مصيّرة محليًا مبصومة")
    if anyof("بلاطات 47 قناع جوار درزات خريطة أطلس tile47 autotile mask neighbours seam map atlas"):
        add("film.tile47","بوابة بلاطات تلقائية 47: بلاطة كل خلية ممتلئة من قناع جوارها الحقيقي، وعدد قانوني 47 مقاس، ودرزات متصلة وشكل وحدود مقاسة، وخريطة وأطلس مصيّران محليًا مبصومان")
    if anyof("سبرايت وصفة لوحة شبكة مؤثرات وميض حلقة انفجار بلاط درز أوامر بكسلات معزولة pixforge sprite recipe palette grid vfx sparkle ring burst tile seam commands manifest isolated"):
        add("film.pixforge","بوابة سبرايتات من وصفات قابلة لإعادة الإنتاج: وصفة JSON لوحة وشبكة بمقياس صحيح، ومؤثرات إجرائية مولّدة، وبلاط سلس الدرز وبيان أوامر دقيق، وتصيير محلي مبصوم يعاد بايتًا")
    if anyof("نورمال خريطة إضاءة ارتفاع سبرايت ظل مرآة لمعان normlit normal map heightfield Sobel tangent relight sprite diffuse specular shadow mirror light"):
        add("film.normlit","بوابة نورمال وإعادة إضاءة: نورمالات وحدة مشتقة بسوبل من حقل ارتفاع، وترميز فضاء مماس، وإضاءة محيط ومنتشر ولمعان مقاسة وانقلاب مرآة وحدود، ونورمال ومعاد إضاءته مصيّران محليًا مبصومان")
    if anyof("ورقة سبرايت مقاطع مسرح معاينة تركيب حلقة بيانات وصفية مشغّل حالة اتجاه وسوم sheetstage spritesheet clip metadata trigger state direction loop once pingpong stage composite preview coverage overlap"):
        add("film.sheetstage","بوابة مسرح ورقة السبرايت: الورقة مقطّعة على شبكتها المعلنة، وكل مقطع ببياناته الوصفية كاملة، وإطار الزمن يتبع نمط الحلقة بالضبط، والمواضع تُركَّب على المسرح بترتيب z وألفا، والتغطية والتداخل مقاسان من التركيب الحقيقي، ومشهد وورقة ومواصفة مصيّرة محليًا مبصومة")
    if anyof("دوران مقبض تشويه شبكي شبكة حرة حني ميل عمق إزاحة وجه رأس وضعيات هوية هيكل turnwarp turn handle lattice warp deformer depth parallax tilt bend identity monotonic pose sheet rig"):
        add("film.turnwarp","بوابة مقبض دوران وتشويه شبكي 2.5D: شبكة حرة ثنائية الخطية ومقبض دوران يضغط ويزيح بالعمق وميل يقصّ، وهوية محايدة ورتابة مقاسة، وورقة وعمق ومواصفة مصيّرة محليًا مبصومة")
    if anyof("مكتبة وضعيات مسماة هيكل عظمي عظام دلالات دوران إعداد مزج قناع دمج انعكاس حركية أمامية مفاصل مدى انتشار حبر poselib pose library named poses skeleton bones deltas setup mix mask blend mirror forward kinematics joints reach spread ink sheet"):
        add("film.poselib","بوابة مكتبة وضعيات مسماة لهيكل عظمي ثنائي الأبعاد: دلالات دوران فوق وضعية الإعداد، وتطبيق بمزج وقناع ودمج وانعكاس يسار يمين، وحركية أمامية ومدى وانتشار وحبر مقاس، وورقة ومواصفة مصيّرتان محليًا مبصومتان")
    if anyof("تساعي شرائح هوامش أركان لوحة رمز nineslice nine slice margins corners edges centre panel symbol"):
        add("film.nineslice","بوابة تصيير تساعي الشرائح: تسع مناطق أركان وحواف ومركز بهوامش معلنة، والأركان مطابقة بكسلًا والحواف تتمدد على محور والمركز على محورين، ورفض سحق الأركان، وورقة ومواصفة مصيّرتان محليًا مبصومتان")
    if anyof("تلميحات شكل مورف محيط تثبيت hintmorph shape hints morph outline pinned perimeter stretch"):
        add("film.hintmorph","بوابة مورف أشكال بتلميحات شكل: كسور محيطية تثبّت نقاط التلميح بخطأ صفر مقاس والامتداد بين تلميحين يتحول للمقابل فقط، وإطارات smoothstep وطوبولوجيا مقاسة، وورقة ومواصفة مصيّرتان محليًا مبصومتان")
    if anyof("تكديس شرائح هيكل بصري دوران ميل رفع pixstack sprite stacking slices visual hull turntable pitch lift"):
        add("film.pixstack","بوابة مصيّر تكديس سبرايت: نحت هيكل بصري من ثلاث مشاهدات وشرائح أرضية أولًا تدور وتُضغط بالميل وتُرفع بترتيب رسام، وحبر كل زاوية مقاس وورقة دوّارة مصيّرة محليًا مبصومة")
    if anyof("صف وضعيات مفتاح أخضر بقع أطلس أقدام rowsheet row sheet key background specks extract atlas feet"):
        add("film.rowsheet","بوابة استخراج إطارات صف وضعيات: اكتشاف لون المفتاح وإزالة الخلفية وإسقاط البقع والتقسيم على أعمدة فارغة والقص للحبر، وأطلس محاذاة أقدام ببيان، ومخرجات مصيّرة محليًا مبصومة")
    if anyof("وسوم إطارات ألوان دقيقة تصدير taggif tagged gif exact colours pingpong reverse durations palette"):
        add("film.taggif","بوابة تصدير GIF موسوم بألوان دقيقة: وسوم forward وreverse وpingpong بمدد مقاسة ورفض التكميم الصامت فوق سعة اللوحة وشفافية ثنائية، وفك راجع للتحقق، وGIF ومواصفة مصيّران محليًا مبصومان")
    if anyof("قطع صوت مرتكز محلي نَفَس خطاف تعديلات نص معنى موافقة نسخة خاصة تعليقات خط زمني استماع soundcut shorts local sound anchored voice breath hook meaning approval hardlink timeline captions listen"):
        add("film.soundcut","بوابة عقد القطع المرتكز على الصوت محليًا: مصدر محلي فقط لا يُلمس على نسخة hardlink خاصة، تعديلات نص meaning بموافقة أولًا وخطاف داخل أول 3 ثوانٍ، مقاطع تبلط القطعة بحدود مرتكزة على بداية ونهاية الصوت ضمن 0.05 ثانية وشريحة نَفَس قرب الصمت، تعليقات من الخط الزمني فقط، فحص بالاستماع بتطابق 0.95، وتصدير MP4 بنسبة ومجسات مقطع تتحقق ضد المحسوب قبل الشحن.")
    if anyof("قائمة قرارات تحرير JSON مستند بصمة سجل لقطات أبرز لحظات تراكبات نسبة قص صورة مشاركة edljson OpenVideo plain JSON EDL document hash footage log highlights overlays crop PiP share quality"):
        add("film.edljson","بوابة عقد EDL بصيغة JSON صريحة: مستند واحد ببصمة قانونية مشتركة بين سطحي إنسان ووكيل وأصول بسجل لقطات وبحوث أبرز محفوظة ومسار رئيسي يبلط القطعة بتراكبات وموسيقى ونسبة وقص وصورة-في-صورة وتعليقات ومشاركة مثبّتة وتصدير MP4 بدرجة جودة وتعليقات تغطي القطعة ومجسات مقطع وتراكب تتحقق ضد المحسوب قبل الشحن.")
    if anyof("إعلان جملة واحدة موجز أسئلة استقبال ستوري بورد صور ثابتة رخيصة اعتماد معاينة تكلفة أصول مولدة adplan one-sentence ad brief intake questions storyboard stills preview cost approval generated assets cutkit"):
        add("film.adplan","بوابة عقد إعلان الجملة الواحدة: موجز جملة ومنتج وجمهور ودعوة ووصفة وسؤالا استقبال مجابان ولقطات ستوري بورد تبلط القطعة بنص وصورة ثابتة رخيصة ببصمة وانتقال معلن ومعاينة الصور والتكلفة معتمدتان قبل أي أصل مولّد والتكلفة الكلية داخل المعتمدة وأصول مولّدة لقطة وموسيقى وصوت ومؤثر ببصمات مرتبطة بلقطات معروفة وتعليقات تغطي القطعة ومجسات لقطة تتحقق ضد المحسوب قبل الشحن.")
    if anyof("جلسة تحرير وكيل مكالمات أدوات قص حدود كلمات اعتماد مستخدم تأطير متكلم أسلوب تعليقات mockedit agent-edit session mcp tool calls args hash undoable word-boundary approved cuts speaker framing caption style mockingbird"):
        add("film.mockedit","بوابة عقد جلسة التحرير بالوكيل: مصدر محلي بلا مساس والسحابة والرفع والتعديل يحظران وسجل مكالمات MCP مرتب ببصمات وسائط والمدمّرة قابلة للتراجع وقص على حدود الكلمات باعتماد المستخدم والمرفوض أو المعلّق لا يطبّق ومقاطع محفوظة تبلط الخرج ومفاتيح تأطير متكلم بقص 9:16 وقطع تعليقات بأسلوب معلن وجهارة ضد هدف معلن ومجسات مقطع وكلمة تتحقق ضد المحسوب قبل الشحن.")
    if anyof("رأس متكلم محلي ريل مصدر بلا مساس كلمات مفرغة إزالة صمت حشو مقاطع محفوظة قص وجه جهارة talkhead local talking-head untouched transcript silence filler segments reframe loudness aigent"):
        add("film.talkhead","بوابة عقد ريل الرأس المتكلم المحلي: مأخذ مصدر محلي بلا مساس ببصمة والسحابة والرفع والتعديل يحظران وكلمات مفرغة موقتة مرتبة بلا تداخل وإزالة صمت وحشو مقاسة ومقاطع محفوظة تبلط الخرج بمدة وضغط محسوبين وقص وجه 9:16 داخل الإطار وقطع تعليقات من الكلمات المحفوظة وجهارة ضد هدف معلن ومجسات مقطع وكلمة تتحقق ضد المحسوب قبل الشحن.")
    if anyof("زمن مسرح رسوم ثنائية محلي طبقات رسم إطارا بإطار حجز مفاتيح حركة استيفاء أداء إيمائي سطح stagetime stage-first local frame-by-frame drawings holds keyframe interpolation gesture performance mcp formmorpheus"):
        add("film.stagetime","بوابة عقد زمن المسرح للرسوم ثنائية الأبعاد: مسرح محلي أولا بأبعاد ونسبة محسوبة وسطح MCP بأدوات فريدة والمدمرة تحتاج تأكيدا والسحابة والرفع يحظران وطبقات رسم إطارا بإطار بحجز يغطي القطعة بلا تداخل ومفاتيح حركة مرتبة باستيفاء حتمي وأداء إيمائي محلي بموافقة وتصديرات بمعدل المسرح ومجسات رسم على المسرح تتحقق ضد المحسوب قبل الشحن.")
    if anyof("جولة تحرير مرحلية استقبال مرة واحدة قائمة مراحل دليل خطة فحص تطبيق تعديل واحد تراجع تدقيق مسح ناقد بوابات مستخدم editrun staged run intake ask once checklist evidence plan check apply undoable audits user gates bashcut"):
        add("film.editrun","بوابة عقد جولة التحرير المرحلية: استقبال يُسأل مرة واحدة بمسار ووصفة وقائمة مراحل مرتبة مدعومة بدليل وسم وبصمة ونسبة إنجاز محسوبة وخطة تُفحص بلا تحرير ثم تُطبق تعديلا واحدا قابلا للتراجع بتعليقات وعناوين وخفض موسيقى وعد مكالمات مقاس وتدقيقا مسح وناقد بأحكام تحظر التصدير وبوابات مستخدم قبل مراحل مسماة لا تُتجاوز معلقة او مرفوضة ومجسات حالة مرحلة تُتحقق ضد المحسوب قبل الشحن.")
    if anyof("أفضل لحظات اختيار مرشحون إشارات درجة ترتيب محمي إعادة تأطير عمودي تسجيل طويل bestcut highlights ranking score candidates selected protected reframe vertical cutpoint"):
        add("film.bestcut","بوابة اختيار أفضل اللحظات: تسجيل طويل ببصمة بلا مساس وتحليل محلي بلا نماذج مستضافة ومرشحون بإشارات صوت وصورة وكلام ودرجة مرجحة وترتيب محسوب واختيار قمة الترتيب داخل حدوده وتجميع زمني ولا قص داخل مدى حوار أو حدث محمي وإعادة تأطير عمودي و360 ومجسات مقطع عند زمن تتحقق ضد المحسوب قبل الشحن.")
    if anyof("قائمة قص غير مدمرة مصادر بلا مساس مقاطع محفوظة محذوف حشو هواء ميت إعادة بداية خاطئة تصيير تزايدي تأطير cutlist non-destructive sources untouched segments removed filler dead_air retake incremental scarlet"):
        add("film.cutlist","بوابة عقد قائمة القص غير المدمرة: مصادر ببصمة بلا مساس ومقاطع محفوظة تبلط الخرج بالترتيب ونسبة ضغط محسوبة ومديات محذوفة مصنفة بثوان مقاسة ومديات متغيرة تدمج فلا يصير إلا المتغير وسير عمل وصفوف تأطير ومجسات خريطة خرج إلى مصدر تتحقق ضد المحسوب قبل الشحن.")
    if anyof("فرق تعديلات وكيل نقطة استعادة قبل جلسة اعتماد الكل إلغاء الكل دبابيس موتيفات تراجع مضاف محذوف معدل مديات مدمجة tackdiff agent edit diff checkpoint approve revert tacks motifs undo weftcut"):
        add("film.tackdiff","بوابة فرق تعديلات الوكيل: نقطة استعادة قبل الجلسة قابلة للاسترجاع بنقرة وفرق خط زمني مضاف/محذوف/معدَّل بتفصيل قبل/بعد ومديات متأثرة مدمجة وتغطية مقاسة وكل تعديل في سجل التراجع وقرار اعتماد الكل أو إلغاء الكل ودبابيس ملاحظة/سؤال/مشكلة وموتيفات حتمية إطارًا بإطار ومجسّات تعديل/دبوس نشط عند زمن تُتحقق ضد المحسوب قبل الشحن.")
    if anyof("بوابات مخرج ثلاث بطاقات مفهوم اختيار ستوري بورد صوت أولا فحص ذاتي مراجعة مسودة ورقة اتصال threegate director gates concept cards storyboard sound first self-check review draft openvideoharness"):
        add("film.threegate","بوابة بوابات المخرج الثلاث: بطاقات مفهوم 2-3 باختيار واحد يحسم الفكرة والشكل والخطّاف قبل الكود وستوري بورد بإطار مفتاحي ومأخذ لكل لقطة وبوابة ثانية شرطية فوق 90 ثانية أو 3D ثقيل أو خدمة مدفوعة وصوت أولًا تعلَّق عليه بدايات اللقطات وفحص ذاتي 20 نقطة بإصلاح مسمّى ومراجعة 8 محاور وبوابة مسودة بورقة اتصال وأقل ما يعجب أو 2-3 نسخ ومجسّات لقطة نشطة عند زمن تُتحقق ضد المحسوب قبل الشحن.")
    if anyof("شبكة إيقاع ريل محركين قطع نبضة موسيقى مخفضة صوت كلمة مفتاحية غلاف طبقة مرسومة ألفا مجس beatgrid two-engine reel bpm grid cuts ducking key word cover alpha drawn layer probe invokard"):
        add("film.beatgrid","بوابة شبكة إيقاع ريل بمحركين: لقطات محلية المصدر فقط تُقطع على شبكة BPM معلنة بانحراف مقاس وطبقات مربوطة بلقطات بلا تشارك مستوى z وطبقة مرسومة شفافة بألفا وموسيقى مخفّضة تحت الصوت وتعليقات كلمة-كلمة بكلمة مفتاحية وإطار غلاف ومجسّات لقطة نشطة عند زمن تُتحقق ضد المحسوب قبل الشحن.")
    if anyof("رياضيات درس خط زمني مسارات مقاطع لاتكس رسم بياني دالة معاينة سرعة نغمة مجس mathtrack math lesson timeline tracks clips latex graph function sample speed pitch probe animathio"):
        add("film.mathtrack","بوابة الخط الزمني لدرس الرياضيات: مسارات وسائط وLaTeX ورسم بياني وأشكال وصوت وتعليقات بمقاطع لا تتداخل على مسار واحد وتبقى داخل المدة وLaTeX متوازن الأقواس والدولار ودالة f(x) تُعايَن بمقيّم مقيّد فيُحسب مدى y والتفرد وتعديلات سرعة صادقة مع حفظ النغمة ومجسّات مقطع نشط عند زمن تُتحقق ضد المحسوب قبل الشحن.")
    if anyof("أيزومتري مخطط قصة ممثلون أرضية إسقاط رسائل مسافرة سرد مقاييس flowchart architecture sankey وصولية حفظ تدفق تخطيط هاتف تقليل حركة معينات isostory isometric diagram story actors floor projection travelling message narration reachable conservation layout reduced motion tritone"):
        add("film.isostory","بوابة قصة المخطط الأيزومتري: ممثلون على أرضية أيزومترية أو مسطحة بإسقاط محسوب وخطوات مرتبة رسائلها تسافر بين الممثلين بجانب سرد ومقاييس مصدرية ومخطط story أو flowchart أو architecture أو sankey مع وصولية وحفظ تدفق وتخطيط phone أو chat أو wide تتسع له الأرضية واحترام تقليل الحركة ومجسّات خطوة عند زمن تُتحقق قبل الشحن.")
    if anyof("قفل فصول مقطع مستودع قصة ألم حركة انعطافة عائد أرقام مصدرية حرفية تجميد هاش ورقة اتصال حزمة تصدير انحراف هدف مجس actlock repo trailer story sentence pain move twist payoff acts muted sourced numbers verbatim frozen hash contact motion exports drift probe"):
        add("film.actlock","بوابة قفل فصول مقطع المستودع: عقد جملة قصة واحدة قبل الرسم وفصول pain وmove وtwist وpayoff مرتبة تُبلّط المدة وتُقرأ والتعليقات صامتة وأرقام شاشة مصدرية تُعرض حرفيًا ومربوطة بفصولها وتجميد المقبول بهاش بعد فحص ورقة اتصال وحركة وحزمة HTML مع MP4 أو GIF وانحراف مدة عن هدف ومجسّات فصل عند زمن تُتحقق قبل الشحن.")
    if anyof("قائمة حفظ علامات ورقة سبرايت وجه أولًا مؤكدة فقد إصلاح أقرب محتفظ بكسلات غير ملموسة انزلاق قدم ختم حلقة مجس keeplist sprite sheet keep list marks face first confirmed loss repair nearest keeper untouched foot slide loop seam probe"):
        add("film.keeplist","بوابة قائمة حفظ ورقة السبرايت: عقد علامات محفوظة بأنواع face وbody وprop وcolour وعلامات وجه أولًا وقائمة مؤكدة قبل الحكم وفقد محسوب لكل إطار وإصلاح من أقرب إطار محتفظ بكل المفقود مع برهان بكسلات غير ملموسة وانزلاق قدم مؤرضة مقابل ميزانية بكسل وختم حلقة يغلق ومجسّات حضور علامة تُتحقق قبل الشحن.")
    if anyof("وجه حي متدفق إطارات شكل فم رمش حواجب نظرة تزامن شفاه استباق كمون جهاز خادم مجس liveface streaming talking face viseme dominant mouth open blink brow gaze lip sync anticipation latency on-device probe"):
        add("film.liveface","بوابة وجه الحديث الحي المتدفق: عقد إطارات وجه بأوزان viseme من 15 شكلًا ومهيمن وانفتاح فم محسوبين وblink وbrow وgaze وتزامن فم مع صوت ومجسّات شكل مهيمن عند زمن فم مستبق ورمش طبيعي مقاس وعقد بث استباق وكمون مقابل ميزانية وتشغيل على الجهاز بلا خادم قبل الشحن.")
    if anyof("مسح حتمي عينات تصيير زمن بذرة هاش تكرار ورقة اتصال خلايا أحكام مجس أقرب supersample scrubqa deterministic scrub QA render-at-time seed repeat hash contact sheet grid verdict pass fail pending probe bt709"):
        add("film.scrubqa","بوابة ضمان جودة المسح الحتمي: عقد عينات تصيير عند زمن معلن ببذرة وهاش إطار وهاش تكرار متطابق وحكم لكل خلية في ورقة اتصال مغطاة بالكامل وحالة pseudo محسوبة من البذرة والزمن ومجسّات أقرب عينة تُتحقق وتصدير supersample وفضاء لون محسوب قبل الشحن.")
    if anyof("توقيت كرتون جدول مراحل ترقب تجاوز استقرار تعريض مسافات قوس انضغاط ممثل إطارات محتجزة toontime cartoon timing chart anticipation overshoot settle exposure ones twos threes easing spacing arc squash smear moving hold actor probe"):
        add("film.toontime","بوابة نموذج توقيت الكرتون: عقد جدول توقيت معلن بأفعال بممثل ومراحل anticipation وaction وovershoot وsettle تجمع بالضبط إلى المدة وتعريض ones وtwos وthrees ومسافات easing على القوس وsquash مربوط بالسرعة ومجسّات مرحلة وموضع تُتحقق ضد النموذج المحسوب قبل الشحن.")
    if anyof("هيكل عظمي عظام فتحات أغلفة حركات مفاتيح وضعية أطلس ترتيب رسم جذر عمق rigbridge skeletal rig bone slot skin animation spine dragonbones atlas draw order pose probe interchange"):
        add("film.rigbridge","بوابة جسر الهيكل العظمي: عقد تبادل معلن بعظام هرمية جذرها وحيد وعمقها محسوب وفتحات بترتيب رسم فريد وأغلفة تسمي فتحات معلنة وحركات بمفاتيح تُستوفى حتميًا إلى وضعية وصيغة تصدير Spine وDragonBones مع أطلس معلن ومجسّات وضعية تُتحقق ضد التقييم الفعلي قبل الشحن.")
    if anyof("تقييم إطار طبقات إطارات مفتاحية تخفيف قناع مقنّعة دليل مجس مرئي حتمي frameeval frame evaluation pure function layer keyframe easing mask masked guide probe visible deterministic"):
        add("film.frameeval","بوابة تقييم الإطار: عقد تقييم نقي لوثيقة طبقات معلنة بأنواع وإطارات مفتاحية بتخفيفات، حالة أي إطار دالة حتمية، الدليل والكاميرا خارج الرسم والقناع لا يُرسم والمقنّعة بلا قناع سابق تحظر والمجسّات المرئية تُتحقق ضد التقييم الفعلي قبل الشحن.")
    if anyof("إطار كود مشاهد كود أولًا معاينة تصدير تكافؤ مدعوم مقرّب محذوف ألفا codeframe code first scene preview export parity supported approximated omitted dom only alpha fps project"):
        add("film.codeframe","بوابة إطار الكود: تقرير دعم معلن لمشاهد كود أولًا عناصر بأنواع وأسطح معاينة وتصدير وحالات مدعوم ومقرّب ومحذوف بوزن العدد، وDOM-only والألفا في mp4 والمحذوف العالي والمقرّب العالي بلا ملاحظة وتكافؤ متدهور يحظرون قبل الشحن.")
    if anyof("جسر توافق تبادل صيغة أصلية عناصر مدعوم مقرّب محذوف رحلة عودة flabridge fla xfl bridge compatibility interchange supported approximated omitted actionscript round trip native"):
        add("film.flabridge","بوابة جسر FLA/XFL: تقرير توافق تبادل معلن بين fla أو xfl والصيغة الأصلية عناصر بأنواع واتجاهات وحالات مدعوم ومقرّب ومحذوف بوزن العدد، وActionScript والمحذوف العالي والمقرّب العالي بلا ملاحظة ورحلة عودة متدهورة يحظرون قبل الشحن.")
    if anyof("نسج نبضات استمرارية نبضة فحوص أقسام دليل مقتبس تجميعات قائمة فحص beatweave beat continuity weave checks departments evidence quote rollup checklist storyboard ship"):
        add("film.beatweave","بوابة نسج نبضات الاستمرارية: مشهد معلن من 2 إلى 8 نبضات بنص مصدر وفحوص استمرارية بالأقسام لكل فحص مسؤول وحالة وخطورة ودليل مقتبس يظهر فعلًا في نبضته، ونبضة بلا فحص أو دليل مفقود أو قسم مطلوب بلا تغطية أو مفتوح عالي الخطورة يحظر قبل الشحن.")
    if anyof("شبكة أصول إصدارات إصدار حالي تصدير بائت منشور بصمة مراجعة مسؤول متعقّب إنتاج assetgrid asset version grid current stale export published hash review assignee production tracker"):
        add("film.assetgrid","بوابة شبكة الأصول والإصدارات: أصول معلنة بنوع وإصدار حالي وحالة مراجعة ومسؤول وسجلات إصدارات بأزمنة مصدر وتصدير وبصمة ومخرج منشور لكل أصل، والتصدير الأقدم من مصدره بائت ويحظر والمنشور خلف الحالي أو المتغير بعد النشر وneeds-changes يحظرون قبل الشحن.")
    if anyof("جدول ستوري بورد صفوف لقطات وصف حوار معدل نطق طريقة توليد حالة أصل تعليق صوتي غطاء عمودي أفقي مجموعة تصدير boardtable storyboard shot table rows dialogue speaking rate asset readiness voiceover alignment covers export set"):
        add("film.boardtable","بوابة جدول الستوري بورد: صفوف لقطات معلنة بوصف وحوار ومدة وطريقة توليد وحالة أصل وملاحظات تُبلّط الخط الزمني بالترتيب والتداخل يحظر ومعدل نطق الحوار والأصل المفقود أو المسودة وانسكاب التعليق الصوتي يحظرون، وغطاءان عمودي وأفقي ومجموعة تصدير كاملة قبل الشحن.")
    if anyof("خط محور قاعدة 180 عبور كاميرا جانب شاشة اتجاه خط نظر محايدة إعادة تأسيس عدسة مجال رؤية حجب استمرارية axisline 180 degree rule axis crossing screen direction eyeline neutral reset on-axis camera side focal field of view blocking continuity"):
        add("film.axisline","بوابة خط المحور وقاعدة 180 درجة: حجب معلن بالمتر بأشخاص ومحاور ولقطات بموضع كاميرا وبعد بؤري، جانب الكاميرا بإشارة حاصل الضرب الاتجاهي والعبور بلا محايدة أو إعادة تأسيس يحظر وترتيب الشاشة لا ينقلب وخطوط النظر تطابق الشريك والعدسة تحوي طرفي المحور قبل الشحن.")
    if anyof("ستوري بورد ساعة فيلم لوحة مرسومة تفكيك دوران دفع انفجار تجميع خلاصة وسوم مثبّتة جزء مرساة تعليق لقطة واحدة مراجعة معتمدة رندر بائت سكة فصول boardclock storyboard clock teardown orbit push_in explode assemble recap pinned labels one take approved revision stale render chapter rail"):
        add("film.boardclock","بوابة الستوري بورد كساعة الفيلم: لقطات بترتيب اللوحة تُبلّط المدة بفصول وقوالب ووسوم مثبّتة داخل لقطاتها وتعليق بلقطة واحدة ورندرات مربوطة بمراجعة اللوحة المعتمدة فالبائت وغير المرندر يحظرون، وسكة فصول ودفعة تصدير قبل الشحن.")
    if anyof("رزمة مراجعة تمرير بطاقات قرارات موافقة تغييرات لاحقًا مراجعة ثابتة موافقة بائتة تنظيف وسائط دفعة تصدير revdeck review deck swipe card verdict approve changes later revision binding stale approval cleanup export batch"):
        add("film.revdeck","بوابة رزمة المراجعة بالتمرير: بطاقات بمراجعات ثابتة وقرارات موافقة وتغييرات ولاحقًا مربوطة بالمراجعة المراجعة فالموافقة البائتة أو التغييرات أو بطاقة غير مقررة يحظرون، وتنظيف وسائط ودفعة تصدير قبل الشحن.")
    if anyof("فاتورة خطوات إنتاج دفتر مراحل سقوف محاولات تكلفة وحدة هدر إعادات ميزانية باقي مسودة قابلة تحرير مسارات stepbill production ledger stage cap step attempts unit cost retry waste budget remainder editable draft track"):
        add("film.stepbill","بوابة فاتورة خطوات الإنتاج: مراحل بسقوف تكلفة وخطوات تُحاسَب محاولات في تكلفة وحدة وهدر إعادات وميزانية بباقٍ مجمَّع ومسودة قابلة للتحرير بمساراتها، وتجاوز الميزانية أو سقف مرحلة أو خطوة فاشلة في المسودة يحظرون قبل الشحن.")
    if anyof("ذاكرة استمرارية إنتاج مراجع خصائص مؤكدة قواعد تصحيح مراقب مطابقة مطالبة contmem continuity memory production reference confirmed attributes rule from-order prompt monitor match correction reusable"):
        add("film.contmem","بوابة ذاكرة استمرارية الإنتاج: مراجع شخصيات بخصائص مؤكدة وقواعد تنشط من ترتيب لقطة وتُطبَّق على مطالبات اللقطات التالية ومراقب خصائص مرصودة ودرجة مطابقة وتصحيح يصبح قاعدة قابلة لإعادة الاستخدام، وانتهاك وتصحيح غير مغلق وقاعدة نشطة غائبة من مطالبة يحظرون قبل الشحن.")
    if anyof("كلاكيت سجل لقطات سيناريو مخطط سطور حوار خارج كادر تقييم دائرة تقرير كاميرا مصالحة slatelog lined script take log slate coverage spans off-camera circle keep hold ng camera report ale wrap"):
        add("film.slatelog","بوابة سجل الكلاكيت واللقطات: سطور سيناريو معلنة وإعدادات master وcoverage بمديات سطور وخارج كادر ولقطات بتقييمات circle وkeep وhold وng وتقارير كاميرا لكل لقطة تُجمَّع إلى تغطية لكل سطر وتصدير ALE JSON وCSV ومصالحة wrap، والمجهول والمكرر وحوار بلا تغطية وإعداد بلا لقطة صالحة يحظرون قبل الشحن.")
    if anyof("لوحة لقطات محاولات فروع طباعة مطبوعة استمرارية سجل وظائف تكلفة gitboard git board shots takes branch print printed continuity ledger jobs storyboard"):
        add("film.gitboard","بوابة لوحة اللقطات على طريقة Git: لقطات معلنة تُبلّط الخط الزمني ومحاولات بفروع ودرجة واستمرارية وحالة وتكلفة تُجمَّع إلى لوحة بطباعة واحدة بالضبط لكل لقطة وسجل وظائف بتكلفة المطبوع مقابل الكلي وسجل JSON وCSV، والمزدوج وغير المطبوع وفشل الاستمرارية ودون الحد يحظرون قبل الشحن.")
    if anyof("طاقة حركة إطارات مفتاحية عناصر وزن مناطق موت طفرات لقطات ثابتة قشر بصل motionenergy motion energy keyframes elements weight dead zones spikes stills onion continuity"):
        add("film.motionenergy","بوابة طاقة الحركة: عناصر معلنة بوزن وإطارات مفتاحية مُطبَّعة تُجمَّع إلى مسار طاقة لكل إطار بمتوسط وذروة ومناطق موت وطفرات ولقطات ثابتة بكود زمني وإزاحات قشر بصل ومسار JSON وCSV، والطويل الميت وخارج الخط والقاصّ يحظرون قبل الشحن.")
    if anyof("مؤثرات أحداث أصوات بدائل تهدئة سرقة أصوات مزامنة شدة مسافة بان eventsfx event scored sfx sounds variations sync offset voices cooldown stealing intensity distance pan headroom track"):
        add("film.eventsfx","بوابة المؤثرات المُسجَّلة على الأحداث: مكتبة أصوات معلنة ببدائل وتهدئة وحد أصوات تُسجَّل على أحداث بصرية بانحراف مزامنة وكسب شدّة ومسافة وتخصيص وسرقة أصوات وكبت تهدئة وهامش علوّ ومسار JSON وCSV، وخارج المزامنة والمجهول والقاصّ يحظرون قبل الشحن.")
    if anyof("إشارات موسيقى مؤثرات إيقاع مازورة ضربات خفض حوار هامش علو جدول إشارات reelcue score sfx sting ambience cues tempo bar beat hit ducking dialogue headroom cue sheet"):
        add("film.reelcue","بوابة إشارات الموسيقى والمؤثرات: إشارات معلنة بأنواع score وsfx وsting وambience تُجمَّع إلى شبكة مازورة وضربة ونقاط ضرب وتداخلات وخفض تحت الحوار وهامش علوّ وفجوات تغطية وجدول إشارات JSON وCSV، وخارج الشبكة والمتصادم والحاجب والقاصّ يحظرون قبل الشحن.")
    if anyof("لوحة شرائط جدول تصوير مشاهد أيام صفحات سعة انعطاف تمثيل حركات شركة stripboard schedule scenes days strips pages capacity turnaround dod cast wrap"):
        add("film.stripboard","بوابة لوحة الشرائط: مشاهد وأيام تصوير وشرائط مرتّبة تُجمَّع إلى صفحات وساعات مقابل السعة وحركات شركة ووقت انعطاف وجدول يوم-خارج-أيام للتمثيل JSON وCSV، وغير المجدول والمكرر وفوق السعة وقصير الانعطاف والمجهول يحظرون قبل الشحن.")
    if anyof("فولي غرفة صدى باب بان ستيريو مصادر صوت إشارات قص مكس foleychamber foley chamber echo door stereo pan clipping mix"):
        add("film.foleychamber","بوابة غرفة الفولي: مصادر صوت معلنة وغرفة بباب وصدى ومستمع وإشارات بإطارات مفتاحية تُجمَّع إلى بان ستيريو وكسب مسافة ولمعان باب ونبضات صدى وذروة مكس لكل إطار ومسار JSON وCSV، والقصّ وخارج الغرفة والمجهول يحظرون قبل الشحن.")
    if anyof("مخرج كاميرا أقنعة تأطير مسرح مسار كاميرا بعد بؤري إطارات مخففة احتواء camdirector masks framing track focal easing containment stage"):
        add("film.camdirector","بوابة مخرج الكاميرا والأقنعة: عناصر مسرح وأقنعة تأطير متعددة النسب ولقطات متسلسلة بإطارات كاميرا مخففة ببعد بؤري تُجمَّع إلى احتواء موضوع داخل كل قناع ومسار كاميرا لكل إطار JSON وCSV، وخارج القناع وخارج الإطار وفجوة الطابور يحظرون قبل الشحن.")
    if anyof("غرفة حجب بريفيز بعد بؤري عدسة حساس طابور لقطات قائمة لقطات إطارات ممثلين blockingroom previs focal lens sensor shotlist queue keyframes"):
        add("film.blockingroom","بوابة غرفة الحجب والبريفيز: ممثلون بإطارات موقّتة وكاميرات بعد بؤري بحساس 36x24 وطابور لقطات متسلسل يُجمَّع إلى تأطير وتصادم وقائمة لقطات JSON وCSV، والتصادم وخارج الإطار وفجوة الطابور يحظرون قبل الشحن.")
    if anyof("بكسل لوحة ألوان كانفس عمليات إطارات شبكة إعادة تشغيل claudepxl pixel dsl palette ops frames replay canvas grid"):
        add("film.claudepxl","بوابة البكسل ككود: كانفس محدود ولوحة ألوان وإطارات بعمليات fill/clear/rect/circle/line/point تُجمَّع إلى شبكات بكسل دقيقة لكل إطار وحساب حبر ومتغير وإعادة تشغيل، والمجهول والهندسة السيئة والمقصوص وخارج الخط يحظرون قبل الشحن.")
    if anyof("هيكل عظام مفاصل سلسلة حركية إجرائية تماس قدم bonedry skeleton IK chain rigging kinematics foot slide"):
        add("film.bonedry","بوابة الهيكل والتحريك الإجرائي: عظام معلنة بآباء وأطوال وحدود مفاصل وسلاسل IK ومقاطع إجرائية تُجمَّع إلى حركية أمامية لكل إطار وخطأ طرف سلسلة وانزلاق قدم مزروعة، وتجاوز الحدود وبعيد الهدف والانزلاق وخارج الخط يحظرون قبل الشحن.")
    if anyof("حجب مسرحي محور حركة خط نظر عمق علامات ضربات blockout blocking axis eyeline depth stage marks beats"):
        add("film.blockout","بوابة الحجب المسرحي ثلاثي الأبعاد: قطع وممثلون وعلامات وضربات انتقال بين علامات تحت كاميرات معلنة تُجمَّع إلى سرعة وتصادم وإطالة إطار وجانب محور حركة واستمرارية خط نظر وترتيب عمق وحجب، وكسر المحور والتصادم وخارج الإطار يحظرون قبل الشحن.")
    if anyof("بريفيز رسم عقد كاميرا إطالة إطار حجب إحباط lensblock previs graph camera keyframe frustum framing occlusion blocking"):
        add("film.lensblock","بوابة تحرير رسم البريفيز: مشهد معلن بأجسام وكاميرات مفتاحية وعقد مكتوبة الأنواع تُجمَّع إلى ترتيب طوبولوجي وخط زمني وإطالة إطار وحجب لكل لقطة، والدوري وغير القابل للوصول وخارج الإطار والمحجوب وخارج الخط يحظرون قبل الشحن.")
    if anyof("استيراد إطارات حذف تكرار أطلس بديل قانوني حزم رفي onianvil aseprite import atlas dedup canonical alias shelf"):
        add("film.onianvil","بوابة استيراد الإطارات وحذف تكرار الأطلس: بيان استيراد بهاشات وقص ووسوم وشرائح يُجمَّع إلى حذف تكرار قانوني وخريطة بدائل وحزم رفّي للفريد فقط، والفيض والمجهول وخارج الخط يحظرون قبل الشحن.")
    if anyof("مجموعات إجرائية أجزاء محور تمايل نبض انجراف دوران spookygroup procedural sway bob drift spin pulse pivot"):
        add("film.spookygroup","بوابة مجموعات التحريك الإجرائية: أجزاء معلنة بمحاور وآباء ومجموعات sway/bob/drift/spin/pulse تُجمَّع إلى تحويلات لكل إطار محلية وعالمية، وتعارض نفس الجزء+الخاصية والدوري والمجهول وخارج الخط يحظرون قبل الشحن.")
    if anyof("كانفس ستوري بورد عقد حواف طوبولوجي دورة تفرع دمج أطول مسار storycanvas storyboard canvas node graph topological cycle branch merge longest"):
        add("film.storycanvas","بوابة كانفس الستوري بورد العقدي: عقد معلنة وحواف مكتوبة بترتيب طوبولوجي وكشف دورات ووصول ويتامى وتداخل وتقاطعات وأطول مسار وتبليط زمني، والدوري والمجهول وخارج الكانفس يحظرون قبل الشحن.")
    if anyof("وسوم بينغ بونغ قائمة تشغيل لفات نبضات إطارات pincel tag pingpong playlist loops tick schedule forward reverse"):
        add("film.pincel","بوابة الوسوم والبينغ-بونغ: إطارات معلنة ووسوم بنطاقات وتشغيل أمامي/عكسي/بينغ-بونغ لا يكرر الطرفين وقائمة لفات تُوسَّع إلى جدول نبضات دقيق، والنطاق السيئ والمجهول وخارج الخط يحظرون قبل الشحن.")
    if anyof("شبكة أصلية التقاط سبرايت مفرط عينة خلية أغلبية مركز تكميم تدرج gridforge native grid snap majority centre quantise dither sprite"):
        add("film.gridforge","بوابة التقاط الشبكة الأصلية: سبرايتات مفرطة العيّنة تُكتشف خليتها الأصلية أو تُعلن وتُلتقط بالأغلبية أو المركز بخطأ مقاس وتُكمَّم إلى لوحة مقفلة، وخارج الشبكة وبعيد اللون وخارج الخط يحظرون قبل الشحن.")
    if anyof("عرض دروس سينمائي نبضات سرد أصول محلية cinedeck cinematic lesson deck beats narration offline"):
        add("film.cinedeck","بوابة عرض الدروس السينمائي: مخطط دروس بنبضات hook/scene/recap/close يُبلَّط على خط زمني متسلسل وكلمات السرد تُحوَّل لزمن كلام وأصول محلية بميزانية بايتات، والخارجي وخارج الخط يحظران قبل الشحن.")
    if anyof("بكسل طبقي متجه دمج مستطيلات مسارات حجب pixvec pixel vector merge rectangles svg paths occlusion"):
        add("film.pixvec","بوابة البكسل الطبقي إلى متجه نظيف: طبقات بكسل معلنة بلوحة ألوان مقفلة تُدمج خلايا حبرها إلى مستطيلات قصوى بمساحة دقيقة ومسار SVG لكل طبقة ولون وحجب مركّب وإطارات بإزاحات، والمجهول وخارج الخط يحظران قبل الشحن.")
    if anyof("طبقات رسمة واحدة تقسيم هيكل ربط وضعيات layerforge layered rig layers pose parameter binding live2d"):
        add("film.layerforge","بوابة تقسيم الرسمة الواحدة إلى طبقات: طبقات معلنة بدور وترتيب وبوكس ومحور وأب ومعاملات هيكل وربط ووضعيات تُجمَّع إلى مكدّس هيكل بتحويلات عبر سلسلة الآباء وتغطية اتحاد مستطيلات دقيقة وتماثل عينين وتوسيط فم، والمجهول والدوري وخارج اللوحة وناقص الأدوار يحظرون قبل الشحن.")
    if anyof("التقاط إطارات جدول مهام تصوير أسماء ملفات framecap frame capture schedule quantise filename"):
        add("film.framecap","بوابة عقد التقاط الإطارات: مهام التقاط معلنة لكل مشهد بدقة ومقياس جهاز وصيغة ونمط اسم ملف تُجمَّع إلى جدول التقاط دقيق لكل إطار بأزمنة مكمّمة وفائت ومكرر وخارج مدى مسمّى وأسماء ملفات بفحص تصادم وأمان وأحجام مقدّرة والمجهول وخارج الخط والتصادم يحظرون قبل الشحن.")
    if anyof("أفاتار متجهي هيكل فيزيم إيماءة رمشة شفاه vecavatar vector avatar rig viseme gesture blink apex"):
        add("film.vecavatar","بوابة الأفاتار المتجهي: هيكل معلن بأجزاء ومحاور وآباء وفيزيمات وإيماءات وخط إشارات كلام وإيماء يُجمَّعان إلى حالة لكل إطار بفيزيم مندمج ورمشات وتمايل رأس وتحويلات عبر الآباء، وقمة الإيماءة تُحاذى للمقطع المشدّد والمجهول والدوري وخارج الخط يحظرون قبل الشحن.")
    if anyof("تزامن كلمة كلمات نص مسموع محاذاة إبراز كاريوكي wordsync word sync alignment karaoke highlight"):
        add("film.wordsync","بوابة السرد المتزامن كلمةً كلمة: كلمات نص بأزمنة هدف وكلمات مسموعة مقاسة تُحاذى بمسافة التحرير، وخطأ كل كلمة بالملي ثانية والمفقود والزائد والمستبدل وانجراف الإيقاع تُقاس، وجدول إبراز كاريوكي يُجمَّع، وناقص التوقيت وخارج الخط يحظران قبل الشحن.")
    if anyof("ملف صوت راو اتساق حدة سرعة كلام علو سماحية voiceprof voice profile pitch rate loudness tolerance consistency"):
        add("film.voiceprof","بوابة اتساق ملفات الصوت: ملفات راوٍ معلنة بهدف حدة وسرعة وعلو وسماحيات وسطور مقاسة، والانحراف والاتساق وانجراف النصفين والتبديلات وحصة المهيمن تُقاس، والمجهول ملفه وناقص القياس وخارج الخط يحظرون قبل الشحن.")
    if anyof("مزامنة سرد انجراف لقطة توليف فتحة مشهد عمال جدولة narrsync narration sync drift retime makespan"):
        add("film.narrsync","بوابة مزامنة السرد مع الصورة: سطور سرد بفتحة صورة ومشهد مرساة ولقطة توليف مقاسة تُوضَع بترتيب الإعلان، والانجراف التراكمي ونسبة الملاءمة وعامل إعادة التوقيت وفيض المشهد تُقاس، ومهام التوليف تُجدوَل على عمال متوازين، والمفقود لقطته وخارج الخط يحظران قبل الشحن.")
    if anyof("ترجمة ثنائية مراجعة مسارين إقران مسرد أرقام bisub bilingual subtitle review pair overlap glossary"):
        add("film.bisub","بوابة مراجعة الترجمة ثنائية اللغة: مسارا إشارات مصدر وهدف يُقرنان بالتداخل، والإزاحة ونسبة الحروف وسرعتا القراءة تُقاس، ومطابقة الأرقام والمسرد وغير المترجم تُراجع قبل الشحن.")
    if anyof("ترجمة دبلجة لجنة إشارات مقاطع مصدر قائمة شحن subdub subtitle dub panel cue segment take ship"):
        add("film.subdub","بوابة الترجمة والدبلجة واللجنة: مقاطع مصدر وإشارات ترجمة بنص نهائي ولقطات دبلجة، وسرعة القراءة وملاءمة الدبلجة وقرارات اللجنة وقائمة الشحن تُقاس، والمعلق وغير المغطى وخارج الخط والتداخل يحظرون قبل الشحن.")
    if anyof("رموز عظام وضعيات مفصل حركية أمامية سيل tooncraft symbol bone rig pose joint kinematics"):
        add("film.tooncraft","بوابة رموز وعظام السيل: رموز قابلة لإعادة الاستخدام مربوطة بشجرة عظام ووضعيات مفتاحية تُحلّ بحركية أمامية لكل إطار، واليتيم والدورة والمرجع المجهول وانتهاك حد المفصل يحظرون قبل الشحن.")
    if anyof("خلايا حبر قشر بصل تصدير طبقة مؤلف inkstudio cel onion export gif apng"):
        add("film.inkstudio","بوابة خلايا استوديو الحبر وقشر البصل والتصدير: خلايا إطار-بإطار تُجمَّع إلى تسطيح وأشباح قشر بصل وتعارضات مؤلفين، وعقد تصدير GIF وAPNG وWebM وMP4 وسلسلة PNG يُقاس قبل الشحن.")
    if anyof("تكبير عال نص صغير مقروء كتلة نص خط هدف textzoom magnification readable ohmyshot"):
        add("film.textzoom","بوابة التكبير العالي للنص الصغير: كتل نص معلنة يُشتقّ منها التكبير المطلوب لخط هدف مقروء محصورًا بسقف واتساع الكتلة داخل قصّ مقفل النسبة، والوضوح وترتيب القراءة وزمن الإبقاء تُقاس قبل الشحن.")
    if anyof("حلقة المؤشر ارتداد المؤشر تمايل المؤشر إغلاق الحلقة لحام نقاط طريق ذهاب وإياب cursorloop cursor loop bounce sway closure seam waypoint pingpong repeat recordly"):
        add("film.cursorloop","بوابة حلقة المؤشر والارتداد والتمايل: مقاطع قياس مؤشر معلنة بنقاط طريق ووضع حلقة تكرار وذهاب وإياب وارتداد بتسهيل وتمايل عمودي جيبي يتلاشى عند اللحام تُجمَّع إلى مواضع لكل إطار، وخطأ الإغلاق وانقطاع سرعة اللحام يُقاسان والإغلاق فوق السقف يحظر، والارتدادات والتمايل وطول المسار وذروة السرعة والخمول وتغطية التعليقات تُقاس قبل الشحن.")
    if anyof("مكدس التراجع قص التخطي عمليات تحرير تراجع إعادة تطبيق تقسيم دمج نقل تشذيب undostack undo redo stack skip cut edit operations history apply split merge move trim screenglow"):
        add("film.undostack","بوابة مكدس التراجع وقص التخطي: عمليات تحرير معلنة قص وتخطي وتشذيب وتقسيم ودمج ونقل، وتاريخ تطبيق وتراجع وإعادة يُعاد تشغيله حتميًا والتراجع يستعيد الخط الزمني السابق حرفيًا وعملية جديدة بعده تمسح مكدس الإعادة، وقائمة التحرير النهائية تعيّن المصدر إلى الناتج والتعليقات تُعاد تعيينها قبل الشحن.")
    if anyof("قاعدة الكلام قص الشاشة حشو إعادة كتابة مسرعة صمت رأس متكلم talkingcut talking rule screencast filler retake typing speed silence drop transcript edit"):
        add("film.talkingcut","بوابة قاعدة الكلام: الكلام والحركة بزمن حقيقي والكتابة مسرّعة والصمت والحشو والإعادات المستبدلة تُسقط والأحدث من السطر المكرر يبقى، وقائمة التحرير تعيّن المصدر إلى الناتج والتعليقات تُعاد تعيينها وتغطية الرأس المتكلم تُقاس قبل الشحن.")
    if anyof("وقفات صامتة إزالة الصمت قص الصمت حشوة محفوظة silencecut silent pause removal keep pad energy silence"):
        add("film.silencecut","بوابة إزالة الوقفات الصامتة: فترات صمت معلنة أو مشتقة من عيّنات طاقة تُدمج وتُقصّ إلى حشوة محفوظة والمقاطع الصغيرة تندمج وقائمة التحرير تعيّن المصدر إلى الناتج والتعليقات تُعاد تعيينها مع سقوط وحصر معدودين قبل الشحن.")
    if anyof("نافذة نشطة متابعة تركيز تبديل مصغرة ملء الشاشة winfollow active window follow focus switch minimized fullscreen z-order"):
        add("film.winfollow","بوابة متابعة النافذة النشطة: النوافذ معلنة بمعرّف وتطبيق وعنوان وامتداد نشاط ومستطيل وترتيب عمق، والأعلى غير المصغّرة تقود الكاميرا وملء الشاشة يمسك الإطار الكامل والفجوات تعود إليه، وكل نافذة مؤطَّرة بحشوة وتكبير ملاءمة محصور والمقاطع والمكوث والاحتواء وتغطية التعليقات تُقاس قبل الشحن.")
    if anyof("تكبير مقترح اقتراح قبول رفض تحرير إطار suggestzoom suggested accept reject edit framing preset"):
        add("film.suggestzoom","بوابة التكبير المقترح والإطار: النقرات ودفعات الكتابة تقترح مقاطع تكبير وكل مقترح ينتظر قرار قبول أو رفض أو تحرير والمقبول والمحرَّر وحدهما يقودان الكاميرا، والناتج مؤطَّر على لوحة preset بحشوة وخلفية معلنة والقصّ محصور والاحتواء وتغطية التعليقات تُقاس قبل الشحن.")
    if anyof("عنقود نقرات تهدئة انطلاق عتبة clickcluster cluster cooldown trigger threshold"):
        add("film.clickcluster","بوابة تكبير عنقود النقرات والتهدئة: التكبير ينطلق فقط عند عتبة مكانية-زمنية أو دفعة كتابة، وكل انطلاق حلقة ثبات والتمرير يفرض تصغيرًا ونافذة تهدئة تكبت إعادة الانطلاق، والمركز نابض والقصّ محصور والاحتواء وتغطية التعليقات تُقاس قبل الشحن.")
    if anyof("كاميرا مؤشر استباقية منطقة ميتة نابض lookspring lookahead deadzone spring cursor"):
        add("film.lookspring","بوابة كاميرا المؤشر الاستباقية النابضية: هدف الكاميرا موضع المؤشر بعد زمن استباق، والمنطقة الميتة تثبّت المرساة وتكبت الاهتزاز، والمركز يتبع بنابض درجة ثانية والتكبير لوغاريتمي والقصّ محصور والتقدم والاحتواء وتغطية التعليقات تُقاس قبل الشحن.")
    if anyof("إطارات مفتاحية تخفيف دوران تركيز camkey camera keyframes easing rotation focus cubic-bezier"):
        add("film.camkey","بوابة الكاميرا ذات الإطارات المفتاحية: إطارات معلنة بزمن ومركز وتكبير ودوران وتخفيف لكل مقطع وتركيز، والاستيفاء إطارًا إطارًا والقصّ محصور والثبات والمسافة والذروة واحتواء التركيز تُقاس قبل الشحن.")
    if anyof("إمكانية الوصول هدف مسمى دور شجرة عناصر a11ytarget accessibility target named role elements tree"):
        add("film.a11ytarget","بوابة الأهداف المسمّاة بإمكانية الوصول: النيّات تشير لهدفها بالاسم والدور مقابل شجرة عناصر معلنة، والغموض وبلا حل والمعطّل يُسمّى وقصّ الكاميرا يُفتّ على الهدف واحتواؤه يُقاس قبل الشحن.")
    if anyof("حافة استقرار منطقة ميتة مرساة اهتزاز edgesettle edge settle deadzone anchor jitter suppressed"):
        add("film.edgesettle","بوابة كاميرا الحافة والاستقرار: مرساة تثبت عبر اهتزاز المنطقة الميتة والحركات الدقيقة تُكبت وتُعدّ ولا يعاد تثبيتها إلا عند استقرار بعد خروج أو نقر/مفتاح واحتواء المؤشر يُقاس قبل الشحن.")
    if anyof("منطقة نشطة مستطيلات نشاط قص نشط activeregion active region activity rects crop union padding"):
        add("film.activeregion","بوابة قصّ المنطقة النشطة: مستطيلات نشاط مؤقّتة تتّحد في نافذة النظر وتتوسّع بالحشو وتأخذ نسبة أبعاد الإطار والقصّ يخفّ أسيًّا ويثبت عبر الخمول القصير واحتواء النشاط يُقاس قبل الشحن.")
    if anyof("مقاطع نابضة صلابة تخميد اندماج مقاطع springseg spring segments stiffness damping zeta velvet"):
        add("film.springseg","بوابة مقاطع التكبير النابضة: مقاطع إطارات نقر معلنة لكلٍّ منها نابضه تندمج بقرب المكان والمقياس والنابض والكاميرا نابض درجة ثانية يُقاس تجاوزه واستقراره قبل الشحن.")
    if anyof("كتل تكبير نقرة نقرات يدوية قرص تموج هالة اندماج clickblock click blocks manual pinch ripple halo merge editable"):
        add("film.clickblock","بوابة كتل التكبير عند النقر: كتل تلقائية من النقرات ويدوية معلنة تندمج متداخلاتها والكاميرا تنبض بينها وتموّج النقر ثابت الشاشة مقابل هالة مقيّسة بالمصدر يُقاسان قبل الشحن.")
    if anyof("تكبير استقرار مؤشر استقرارات دفعات كتابة عناقيد نقرات مفتاحية settlezoom settlement cursor settlements typing bursts click clusters keyframes"):
        add("film.settlezoom","بوابة التكبير عند استقرار المؤشر: استقرارات ودفعات كتابة وعناقيد نقرات من سجل المؤشر إلى مفتاحية تكبير مدمجة واحتواء المستقر يُقاس قبل الشحن.")
    if anyof("تكبير عنصر عناصر مكتشف نقرات حشوة احتواء elemzoom element aware zoom detected elements clicks padding containment fit"):
        add("film.elemzoom","بوابة التكبير الواعي بالعنصر: كل نقرة تُحلّ لأصغر عنصر مكتشف حاوٍ والمقياس يُفتّ على العنصر زائد حشوة واحتواؤه يُقاس قبل الشحن.")
    if anyof("تكبير مؤشر نص كتابة مناطق تكبير تتبع caretzoom caret tracking zoom typing regions auto zoom"):
        add("film.caretzoom","بوابة التكبير بتتبع مؤشر النص: نقرات ودفعات كتابة إلى مناطق تكبير ومركز كاميرا يتبع المؤشر بتنعيم واحتواء مقيس قبل الشحن.")
    if anyof("كاميرا نابض تسريع خمول نقرات أهداف تجاوز استقرار springcam spring camera idle speedup clicks overshoot settle"):
        add("film.springcam","بوابة كاميرا النابض: أحداث خام تُعاد توقيتها بتسريع الخمول ونقرات تُجمّع أهدافًا يطاردها نابض درجة ثانية يُقاس تجاوزه واستقراره قبل الشحن.")
    if anyof("تخطيط مسارات متعددة خط زمني مقاطع تداخل فجوات tracklay multi track layout timeline clips overlap gaps edl"):
        add("film.tracklay","بوابة تخطيط المسارات: مسارات ومقاطع بدقة الإطار وتداخلات وفجوات وتغطية وذروة صوت تُقاس قبل الشحن.")
    if anyof("إطار مشروع تسجيل مشاهد كاميرا ويب صورة داخل صورة حجب تركيز recordly project frame scenes webcam picture in picture occlusion padding"):
        add("film.recordly","بوابة إطار مشروع التسجيل: مشاهد بحشوة وزوايا وكاميرا ويب صورة-داخل-صورة حجبها للتركيز ومنطقة التعليق يُقاس قبل الشحن.")
    if anyof("مناطق تركيز عرض صامت ضربات كاميرا قص احتواء معدل التقاط focuszone beat script focus wide zones camera crop containment capture fps"):
        add("film.focuszone","بوابة مناطق تركيز العرض الصامت: ضربات تركيز/واسعة وكاميرا قصّ محصورة داخل المصدر واحتواء ومعدل التقاط قبل الشحن.")
    if anyof("تحرير مشروع تسجيل شاشي مقاطع قص حشوة زوايا مناطق تكبير openscreen project edit clips trim padding corner radius zoom regions cursor smoothing"):
        add("film.openscreen","بوابة تحرير مشروع التسجيل الشاشي: مقاطع مقصوصة ومسرَّعة بحشوة وزوايا ومناطق تكبير مخففة وعيّنات مؤشر مملّسة قبل الشحن.")
    if anyof("تسجيل شاشي كاميرا ملساء بقعة ضوء مؤشر تموجات نقر autokast screencast camera spotlight cursor ripples smoothing"):
        add("film.autokast","بوابة كاميرا وبقعة ضوء التسجيل الشاشي: أحداث مؤشر إلى مسار كاميرا ملساء وبقعة ضوء وتموّجات نقر قبل الشحن.")
    if anyof("ريل سيناريو مسجل مقاطع قص سرعة علامات تنبيهات تكبير مفتاحي demoreel scenario reel segments trim speed marks callouts zoom keyframes chapters"):
        add("film.demoreel","بوابة ريل السيناريو المسجّل: مقاطع مقصوصة ومسرَّعة تُبلّط خط مخرجات بعلامات وتنبيهات وتكبير مفتاحي مستوفى قبل الشحن.")
    if anyof("إعادة تشغيل ستوري بورد مؤشر تكبير تأكيد نقر كتابة aidemo replay cursor zoom assert click type storyboard"):
        add("film.aidemo","بوابة إعادة تشغيل الستوري بورد: خطوات متصفح بمؤشر مستوفى وتكبير تلقائي وتأكيدات قبل الشحن.")
    if anyof("أنيماتيك لوحات بحث زمن كاميرا مستوفاة انتقالات فصول animatic panels seekable seek camera interpolated chapters"):
        add("film.animatic","بوابة الأنيماتيك القابل للبحث: لوحات تُبلّط بدقة الإطار وأي زمن يرجع اللوحة والكاميرا المستوفاة قبل الشحن.")
    if anyof("ستوري بورد ديمو مسرود مخطط لقطة شاشة كود تعليقات demostudio storyboard demo narration diagram screenshot code captions srt manifest"):
        add("film.demostudio","بوابة الستوري بورد إلى ديمو: كلمات السرد تقود التوقيت والمخطط ولقطة الشاشة والتعليقات تُقاس قبل الشحن.")
    if anyof("فيلم عمودي إجرائي مشاهد أشكال إشارات نغمة ضجيج تعليقات vertfilm vertical procedural film scenes shapes cues tone noise captions"):
        add("film.vertfilm","بوابة الفيلم العمودي الإجرائي: مشاهد بلا أصول بأشكال كود وإشارات مولّدة تُقاس على عيّنات حقيقية قبل الشحن.")
    if anyof("لوحة مشتركة حية مشاركون عمليات تقارب لامبورت مؤشر liveboard shared board participants ops convergence lamport cursor"):
        add("film.liveboard","بوابة اللوحة المشتركة الحية: سجل العمليات يُعاد بترتيب لامبورت فيتقارب الجميع والتعارضات والمكرر تُسمّى قبل الشحن.")
    if anyof("تثبيت شبكة إحداثيات نقطة هدف خلية لقطة coordgrid coordinate grid grounding pick target cell screenshot"):
        add("film.coordgrid","بوابة التثبيت على شبكة الإحداثيات: كل نقطة مدّعاة لهدف تُقاس داخل صندوقه وهامشها وبعدها عن المركز وصدق خليتها قبل الشحن.")
    if anyof("خوارزمية قصصية فرز تبديل مصفوفة انقلابات سرد algostory algorithm storyboard sort swap array inversions narration"):
        add("film.algostory","بوابة قصص الخوارزميات: الخطوات تُعاد على المصفوفة الحقيقية والانقلابات والعاطل والسرد تُقاس قبل الشحن.")
    if anyof("سير عمل منطق تدفق مرقم قرار يتيم مسدود دورة flowdesc workflow logic flow decision orphan dead end cycle"):
        add("film.flowdesc","بوابة وصف منطق سير العمل: عقد بأدوار منطقية تُرقَّم طوبولوجيًا وفجواتها تُسمّى ونص تدفق مرقّم يقرأه الوكيل قبل الشحن.")
    if anyof("تراكب شبكي خلايا مسماة رقع gridinspect grid overlay inspection cells patches"):
        add("film.gridinspect","بوابة فحص اللوحة بشبكة مغطاة: عناصر متجهية تُقاس على خلايا مسمّاة ورقع بالمعرّف وتراكب يقرأه الوكيل قبل الشحن.")
    if anyof("دورة إغلاق ملاحظات تثبيت دليل قديم مكرر feedback resolve lifecycle pinned stale evidence wontfix duplicate"):
        add("film.feedback","بوابة دورة ملاحظات المعاينة: بنود مثبّتة على هاش الصورة وإغلاق بدليل وmust المفتوح يحجب قبل الشحن.")
    if anyof("توزيع حتمي بذرة مسافة دنيا كثافة استبعاد منظور scatter deterministic seed min distance falloff exclusions perspective"):
        add("film.scatter","بوابة التوزيع الحتمي: مواضع ببذرة splitmix64 ومسافة دنيا مقيسة وتدرج كثافة واستبعادات ونمو منظور قبل الشحن.")
    if anyof("دليل وضعية هيكل مفاصل تناسب وحدات رأس توازن تقصير poseguide pose guide skeleton joints head units balance foreshorten"):
        add("film.poseguide","بوابة دليل الوضعية: هيكل مفاصل يقاس بوحدات الرأس مقابل أسلوب معلن وتناظر وتوازن وزوايا وتراكب دليل قبل الشحن.")
    if anyof("استوديو فرش مكتبة فرش تناظر معاينة ملاحظات بيني brushstudio brush library symmetry preview feedback tween"):
        add("film.brushstudio","بوابة استوديو الفرش: مكتبة فرش معلنة تتشكل بها البكسلات وتناظر وملاحظات معاينة تقاس على الحبر وإطارات بينية قبل الشحن.")
    if anyof("لوحة رسم صورة معادة فرشاة ضغط خطوة عمياء عرض حي paintback picture-back brush pressure seen_sha blind live view"):
        add("film.paintback","بوابة لوحة الرسم المعيدة للصورة: كل أداة تعيد الصورة والخطوة التالية تؤكد هاشها وطبقات الإنسان مقفلة قبل الشحن.")
    if anyof("سجل كتابة حية تعاونية سبرايت طبقات مقفلة معكوس cosprite cooperative sprite live-write journal human-locked inverse rollback"):
        add("film.cosprite","بوابة سجل كتابة السبرايت التعاونية: طبقات الإنسان مقفلة وكل عملية وكيل مسمّاة بمعكوسها وتراجع قبل الشحن.")
    if anyof("طبقة حبر مشتركة رسم مشترك لقطة استرجاع تراجع inklayer shared ink layer co-drawing snapshot rollback undo"):
        add("film.inklayer","بوابة طبقة حبر مشتركة: خطوط الإنسان مطابقة أولًا وضربات الوكيل إضافة فقط ولقطة واسترجاع قبل الشحن.")
    if anyof("علم توجيه خلطة توقيت ساقطة محاذاة إملائي ملاحة egwhisper predict_timestamps dropped alignment imlai navigation"):
        add("film.egwhisper","بوابة Whisper المصري: علم توجيه وخلطة معلنة وشبكة 20ms وكلمة ساقطة محاذاتها محفوظة النص قبل الشحن.")
    if anyof("طي عربي بحث تشكيل مطابقة إزاحات arabic fold search vocalization"):
        add("text.arabic_fold","بوابة طيّ العربية: بحث متسامح مع التشكيل يسترجع النطاق الأصلي بخريطة إزاحات قبل الإبراز.")
    if anyof("تظليل تعبئة قلم مضلع خطوط hatch penfill fill polygon"):
        add("film.penfill","بوابة تعبئة القلم: خطوط تظليل مقصوصة على المضلع ذهابًا وإيابًا بقياس الحبر قبل الرسم.")
    if anyof("إشارات علامات سينمائية جدول لقطات سبرايت مانيفست cue cinema shot sheet sprite"):
        add("film.cue_mark_audit","دقق الإشارات الصوتية مقابل العلامات وحدود الإيقاع.")
        add("film.cinema_shot","بريف لقطة سينمائية وفحص قواعد البيت قبل الرندر.")
        add("film.shot_sheet","جدول لقطات مجدول إطارًا إطارًا بفحص المجموع والرسومات.")
        add("film.sprite_manifest","مانيفست سبرايت مجمّع ومفحوص قبل الاستخدام.")
    if anyof("gesture انحناء إيماءة action_line"):
        add("visual.action_line","ارسم خط الحركة وقس الانحناء.")
    if anyof("squash استطالة انضغاط"):
        add("motion.area_preserving_squash","حافظ على مساحة الشكل أثناء التشوه.")
    if anyof("sphere كرة تظليل"):
        add("visual.value_sphere","ابدأ بدراسة القيمة الضوئية قبل اللون.")
    if anyof("procedural paper texture paper_surface washi parchment ورق ملمس"):
        add("visual.procedural_paper_surface","Generate a seeded paper surface and pigment mobility map.")
    if anyof("فرينل انعكاس زجاج ماء مبلول مطر مصباح ضباب fresnel optics reflection wet puddle lamp fog glow"):
        add("look.optics_fresnel","احسب الانعكاس بفرينل وتناقص الضوء قبل قرار الإضاءة.")
        add("visual.wet_reflection","انعكاس الشارع المبلول بوزن زاوية النظر.")
        add("visual.lamp_glow","هالة المصباح في الضباب بالمربع العكسي وبير-لامبرت.")
    if anyof("نظرة رمشة تمثيل عين gaze blink acting look"):
        add("motion.acting_beats","رمشة تخفي انتقال العين ثم ثبات، على نبض دقيق.")
    if anyof("ملمس ورق حبيبات قماش grain spectral canvas"):
        add("visual.spectral_grain","ملمس بطيف محدد يُقاس ميله على الناتج.")
    if anyof("واجهة موقع صفحة تصميم سلوب ui ux slop landing dashboard html css tailwind"):
        add("design.slop_audit","افحص علامات الواجهة المولّدة قبل التلميع (unslop).")
    if anyof("رحلة journey ماذا تريد ابدأ start متطلبات requirements خريطة ذهنية mind map"):
        add("journey.start","ابدأ رحلة الوردة: المتطلبات ثم فحص الجهاز ثم خريطة القدرات ثم ماذا تريد.")
    if anyof("الصيغة الذهبية golden formula برومبت طبقات 7-layer 10-layer aesthetic score"):
        add("prompt.golden_formula","بناء وتدقيق برومبت الصيغة الذهبية (7-10 طبقات) مع قواعد الحديد وتقييم جمالي.")
    if anyof("platform dna منصات veo runway midjourney kling sora flux grok nanobanana تكييف"):
        add("prompt.platform_dna","تكييف البرومبت لـ 8 منصات ذكاء اصطناعي مع فحص التوكنات.")
    if anyof("خطاف فيروسي viral hook zeigarnik pattern interrupt أول 3 ثواني"):
        add("prompt.viral_hook","هندسة خطافات الانتباه لأول 3 ثوانٍ وفحص ميزانية الكلمات.")
    if anyof("بروتوكول كونان بوتر فرعوني أكشن conan potter pharaoh tao جروك"):
        add("direct.creative_protocols","تطبيق البروتوكولات التطورية الخمسة على المشهد.")
    if anyof("قصة سينمائية story dna chr- loc- clt- بطاقات شخصيات حوار استمرارية"):
        add("direct.story_dna_protocol","بروتوكول القصة السيادي وتكويد الكيانات وفحص ميزانية الحوار والاستمرارية.")
    if anyof("مجلس الخبراء الجوهرة الزرقاء الجوهرة الذهبية omni council تفكير عميق"):
        add("think.omni_council","بروتوكول التفكير ذو الـ 10 خطوات ومجلس الخبراء السيادي.")
    if anyof("تحليل جنائي بصري forensic deconstruct مربعات الوجوه bbox إطارات الإلهام"):
        add("visual.forensic_deconstruct","المحلل الجنائي البصري ومفكك الفيديو.")
    if anyof("ترسانة الأدوات cinema arsenal خزنة dna backup كل الاكواد"):
        add("think.cinema_arsenal","فهرس أدوات استوديو المخرج الذكي وخزنة DNA ببصمة SHA-256.")
    if anyof("تحسين تكراري iterative refine ثلاث جولات تحسين برومبت"):
        add("prompt.iterative_refine","تحسين البرومبت عبر 3 جولات مرئية مع إصلاح الكلمات العامة وتقرير فرق قبل/بعد.")
    if anyof("خط إنتاج شامل sovereign pipeline بضغطة واحدة مشروع كامل"):
        add("direct.sovereign_pipeline","تشغيل خط الإنتاج السيادي الكامل من الفكرة حتى برومبتات المنصات وبصمة DNA.")
    if anyof("مرساة اتساق consistency anchor تقدم العمر age progression facs انحراف شخصية"):
        add("direct.consistency_anchor","قفل هوية الشخصية بألوان Hex ووحدات FACS ومحاكي تغيّر العمر وفحص الانحراف.")
    if anyof("فيزياء أكشن action physics slow-mo انسياب بطيء 120fps مسار قذف"):
        add("motion.action_physics","حساب مسار الحركة والطاقة الحركية وإطارات الانسياب البطيء 120/240fps.")
    if anyof("هوية بصرية brand identity شعار wcag mockup براند"):
        add("look.brand_identity","تصميم هوية بصرية بتناغم لوني HSL وتدقيق تباين WCAG 2.1 وبرومبتات الشعار والـ Mockups.")
    if anyof("تمديد فيديو veo extend فيلم طويل seamless extend الإطار الأخير"):
        add("direct.veo_extend","تخطيط تمديد مقاطع الفيديو الطويلة بقفل الإطار الأخير وسرعة الكاميرا وجسر الصوت.")
    if anyof("تصيير صورة ستوريبورد png contact sheet إطار بطل إنتاج صور"):
        add("render.sovereign_storyboard_png","تصيير صورة PNG سينمائية فعلية أو شبكة 2x2 بالبروتوكولات.")
    if anyof("تصيير فيديو ريل mp4 إنتاج فيديو فعلي animated reel"):
        add("render.sovereign_reel_mp4","تصيير فيديو MP4 متحرك فعليًا مع صوت محيطي وتدقيق ffprobe.")
    if anyof("نجوم نجمة دعاء نجمي constellation star dua"):
        add("film.constellation_timeline","افحص خط زمن الريل النجمي قبل الرندر.")
    if not selected:
        add("think.retrieve_rules","راجع المواد المعتمدة للعثور على نقطة بداية. هذه ليست إجابة تلقائية.")
    return {"task":task,"type":"plan_only","steps":selected,
            "unavailable":[s["id"] for s in selected if not s["available"]],
            "limits":"اختيار مبدئي من الأدوات المحلية؛ لا توليد فيديو ولا تنفيذ تلقائي لخدمات خارجية."}

def execute(name, payload):
    if name not in HANDLERS: raise ValueError("unknown or unimplemented local capability")
    if not isinstance(payload,dict): raise ValueError("payload must be an object")
    return {"capability":name,"status":"executed_unreviewed","result":HANDLERS[name](payload)}
