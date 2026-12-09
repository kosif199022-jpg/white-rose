"""Deterministic bounded planner over reviewed local handlers only."""
from . import advisor, arabic_copy, audit, audit_controls, beat_map, character_camera, delivery_check, director, drawing, export_hd, film_plan, film_qa, kinetic_words, knowledge, layers, look, look_grade, lrc, lyric_layout, media, montage, motion_craft, production, promo_mj, reader, rig_motion, render_tools, visual, whiteboard_paint

_EXTENSIONS=(advisor,arabic_copy,audit_controls,beat_map,character_camera,delivery_check,director,drawing,export_hd,film_plan,film_qa,kinetic_words,layers,look,look_grade,lrc,lyric_layout,montage,motion_craft,production,promo_mj,reader,render_tools,rig_motion,whiteboard_paint)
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
    else:
        if anyof("كتاب قارئ قراءة مقروء كتب audiobook"):
            add("reader.search","ابحث في نص مصرح به واحتفظ بتوقيت المطابقة.")
            add("reader.seek","حدد المقطع النشط عبر توقيته المدخل.")
            if anyof("ملاحظات علامات تظليل"):add("reader.annotations","أعد سجل العلامات في نتيجة JSON.")
        if anyof("خفض خلفية أجواء ambience ducking"):
            add("audio.ambience_plan","جهّز منحنى خفض الخلفية على الكلام قبل المعالجة.")
        if anyof("إيقاع ضربات BPM نبض beat"):
            add("audio.beat_map","احسب BPM وشبكة الضربات وخريطة توقيت القصة.")
        if anyof("قاعدة قواعد درس دروس بحث مرجع مصادر research"):
            add("think.retrieve_rules","اختَر قاعدة ذات صلة من المواد المعتمدة.")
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
        elif anyof("برومبت prompt برومنت"):
            add("prompt.stages","جهّز برومبتات واضحة للمخرجات المطلوبة.")
        if anyof("برومو promo منشور"):
            add("prompt.promo_post","اكتب منشور برومو بقواعد الدراسة الميدانية.")
        if anyof("midjourney"):
            add("prompt.mj_prompt","اصغ برومبت Midjourney بترتيب الموضوع ثم البارامترات.")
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
        if anyof("قص مونتاج قصات"):
            add("edit.edl","حدّد نطاقات القص وترتيبها من غير فتح الوسائط.")
            if anyof("كلمات ترجمة نص"):add("edit.rebase_words","حافظ على توقيت الكلمات بعد القص.")
        if anyof("اطار إطار إطارات fps"):add("edit.frame_clock","حوّل الزمن لرقم إطار بطريقة دقيقة.")
        if anyof("حبر فرشة فرش طباشير ضغط مائي"):
            add("visual.pressure_png","ارسم بفرش متدرجة الضغط مع حبيبات الورق.")
        if anyof("وايت بورد whiteboard دهان"):
            add("visual.whiteboard_paint","رتّب دهان الوايت بورد وافحص منطق الترتيب.")
        if anyof("مشي شخصية قدم أطراف rig walk"):
            add("rig.solve_sequence","ركّب الأطراف وقيّد نقاط التلامس المحددة.")
            add("rig.contact_qa","قِس انزلاق القدم أثناء التلامس.")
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
        if anyof("توزيع دفعات workers"):add("render.frame_shards","قسّم الإطارات قبل تشغيل العمال.")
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
        if anyof("LRC lrc"):
            add("edit.lrc_import","استورد كلمات موقّتة بالكلمة من ملف LRC.")
        if anyof("تسليم فحص جودة تصدير delivery"):
            add("edit.delivery_check","افحص ملف التسليم قبل إرساله: الأبعاد والإطارات والصوت.")
            add("edit.film_qa","افحص جودة الفيلم فنيًا بقواعد السينما قبل الرندر.")
            if anyof("TikTok تصدير HD"):
                add("edit.export_hd","خطط تصدير TikTok HD وتحقق من الملف بعد التصدير.")
    if not selected:
        add("think.retrieve_rules","راجع المواد المعتمدة للعثور على نقطة بداية. هذه ليست إجابة تلقائية.")
    return {"task":task,"type":"plan_only","steps":selected,
            "unavailable":[s["id"] for s in selected if not s["available"]],
            "limits":"اختيار مبدئي من الأدوات المحلية؛ لا توليد فيديو ولا تنفيذ تلقائي لخدمات خارجية."}

def execute(name, payload):
    if name not in HANDLERS: raise ValueError("unknown or unimplemented local capability")
    if not isinstance(payload,dict): raise ValueError("payload must be an object")
    return {"capability":name,"status":"executed_unreviewed","result":HANDLERS[name](payload)}
