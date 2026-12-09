# تقرير دمج القلم الحي في الوردة البيضاء — 2026-12-09

أمر المالك 03:29: دمج كل قدرات القلم الحي في الوردة البيضاء — تنفيذ حقيقي، مش دروس ولا فهرس.
النتيجة: **12 شريحة منفذة ومسجلة محليًا. القدرات 48 ← 61. الاختبارات 351/351 تمر. لم يُرفع شيء إلى GitHub.**

## الجرد

- القلم: `kosif199022-jpg/living-pen` HEAD **c25b0f1** (1206 كوميت). أُعيد توليد
  `docs/LIVING-PEN-COMPONENT-AUDIT.json` عليه: **6028 مسارًا متتبعًا، 1179 وحدة Python، 0 غير محللة**
  (السابق ثبّت 28fe833).
- الجرد الكامل (131 وحدة محرك مصنفة: موجودة/جزئية/مفقودة/غير قابلة للنقل):
  [docs/LIVING-PEN-FULL-MERGE-INVENTORY.md](docs/LIVING-PEN-FULL-MERGE-INVENTORY.md)
- خريطة المصدر حُدثت: `docs/CAPABILITY-SOURCE-MAP.json` — مدخل living-pen:
  `latest_reviewed_sha: c25b0f1`، والقدرات المنقولة 34 أصلًا.

## المحلي مقابل الريموت (قبل النقل)

قُورن الريموت (main ‏57d4d84‏) مع المحلي ببصمة git blob، وزُامن المحلي مع الريموت أولًا:
- **ريموت فقط (28):** 5 وحدات 0.6.17 (`audio_pulse` نبض طاقة، `burn_captions` ASS + بوابة نسخ،
  `camera_2d` نوافذ كاميرا، `language_layers` تشغيل عمّال أصليين، `transitions` dip_black)
  + 8 عمّال `white_rose/workers/` (Go/Rust/Ruby/C/C++/JS/Perl/Tcl)
  + 5 ملفات smoke v0612–v0616 + `tests/test_caption_copy_gate.py`
  + 7 وثائق MIGRATION-0.6.12–0.6.18 + `releases/0.6.17/` (ZIP + MP4).
- **معدّلة في الريموت (6):** README (حزمة 0.6.18)، `local_draw.py` (دعم camera_2d)،
  `local_edit.py` (transitions + audio_pulse)، `produce.py` (توصيل الوحدات الخمس + نوع لقطة `language`)،
  `tests/test_arabic_copy.py`، `LIVING-PEN-COMPONENT-AUDIT.json`.
- **تحذيران:** نسخة الريموت من `tests/test_arabic_copy.py` تؤكد 46 معالجًا بينما `core.py` في الريموت
  نفسه يسجّل 48 — الاختبار في الريموت قديم وسيفشل هناك؛ النسخة المحلية (48، ثم 61) هي الصحيحة
  وأُبقيت. نص README في الريموت يقول «النواة الـ43» وهو قديم رغم أن الملف أحدث.
- **محلي فقط (7 ملفات أمثلة):** `examples/repaint-study/rebuild/*` و`examples/stroke-studio/*`
  موجودة محليًا وغائبة من الريموت — لم تُحذف؛ تحتاج قرار مالك.
  ثنائيات `releases/0.6.17/` لم تُنزَّل محليًا (غير لازمة للدمج).
- **أثره على الخطة:** لم تُنقل من القلم ما غطّته 0.6.17 أصلًا (ASS من إشارة واحدة، نوافذ الكاميرا،
  dip، نبض الطاقة). النقل غطّى الفجوة فوقها فقط.
- بعد المزامنة وقبل الشرائح: `doctor` ‏48‏، و`test_*.py` ‏57/57‏، وsmoke ‏19‏ (1 متخطَّى).

## الشرائح المنفذة (12) — كلها stdlib (+ ffmpeg/ffprobe حيث يلزم)، بلا نسخ حرفي، بلا copyleft

| # | الشريحة | الوحدة | القدرة | اختبارات | هاش demo JSON |
|---|---|---|---|---|---|
| S1 | استيراد LRC المحسّن (كلمات بالكلمة) | white_rose/lrc.py | edit.lrc_import | 24/24 | a3b5550de065ddc6941f158ca02ea8edf3f52dd0efa9ec2facc093b6614b7536 |
| S2 | المخرج: 102 قاعدة توجيه + نقد | white_rose/director.py | direct.director_rules | 22/22 | 8652ed3de8626e423b8fe6b82dcb637ec27a240d3b78cc60fc10e66f83252aad |
| S3 | خريطة الإيقاع: BPM + شبكة ضربات | white_rose/beat_map.py | audio.beat_map | 22/22 | 3fc316723d25088f887548a2b6d2c2bdcbb635a23d506de57cebb03d2e4121ea |
| S4 | خط أنابيب الفيلم 9 مراحل + brief manifest | white_rose/film_plan.py | direct.film_plan | 18/18 | 1f92323284931a3f4ce502984b547b5436fc23d9d564e6a0516d27e222c752f5 |
| S5 | جودة الفيلم + قواعد السينما الـ 10 + الناقد | white_rose/film_qa.py | edit.film_qa | 30/30 | 50c7f286596392d4593b96a1807faf6b161992cad1b23dc6dd4128ccdaeb7fe9 |
| S6 | تصدير TikTok HD + export doctor | white_rose/export_hd.py | edit.export_hd | 13/13 | 4d139a3bb73ad078664325fc660c54263a8643053de32744fc81773de8c03672 (والفيديو نفسه 138cb042db438bc3d0fcd35c18d1714828c48bb54546331e98e2e2d0a6a9e008) |
| S7 | ترتيب دهان الوايت بورد | white_rose/whiteboard_paint.py | visual.whiteboard_paint | 29/29 | a5d66968a80a13f338500eeb7720ee607e99270eaef2938ad2f6c36ad338c69e |
| S8 | الشخصية + الكاميرا | white_rose/character_camera.py | direct.character_camera | 25/25 | ebf4678220c59a51e6d6eafdcf7a690e79c31e07a06d4c1b45b8574579a95511 |
| S9 | كتابة برومو + برومبت Midjourney | white_rose/promo_mj.py | prompt.promo_post + prompt.mj_prompt | 24/24 | ab1df7063fd0335c350a3cf23720f5f0fa83ae75348e6b6c811ef7384283c1ac |
| S10 | طباعة غنائية: تطويل + قوس/حلقة + كاريوكي + فجوات | white_rose/lyric_layout.py | text.lyric_layout | 17/17 | 8cb8bd62a3cd124c662a0828e4ffff0d41bb2aa01a372294847c731ce87c797f |
| S11 | حرفة الحركة: قوس + parallax + cel + إيماءة + ضغط/تمدد | white_rose/motion_craft.py | motion.craft | 35/35 | 9818aa333ed0fb04e45c3b49d268e9ad948008232641867a5b0de0bc08cd4ae0 |
| S12 | تدرج وإضاءة وأساليب: grade + ظل + LUT | white_rose/look_grade.py | look.grade | 35/35 | 27d4a5a1cab81fd029de3994601019e237e78d66c713eacfb5caf4681f60fa21 |

ملفات كل شريحة: الوحدة + `tests/test_<name>.py` + `examples/<name>_demo.json` +
`pending_registration/<name>.json` (بقيت كسجل بعد التسجيل المركزي).

## التسجيل المركزي (بعد التنفيذ المتوازي)

- `white_rose/core.py`: استيراد الوحدات الـ 12 + إضافتها إلى `_EXTENSIONS` + فروع `plan()`
  لمحفزاتها (مع صيغ البادئات العربية بـ/و لأن `tokens()` لا يجرّدها — اكتُشف باختبارين
  فاشلين لـ plan وأُصلح: LRC مستقل + `بتطويل/وقوس/وكاريوكي`).
- `docs/capabilities.v0.6.11.json` و`docs/capabilities.v0.6.10.json` أُعيد توليدهما من السجل الحي: **61 قدرة**.
- اختبار عدّ المسجلين في `tests/test_arabic_copy.py` حُدّث 48 ← 61.
- التحقق النهائي: `doctor` ‏61‏؛ `test_*.py` ‏351/351‏؛ `smoke_v061*.py` ‏19‏ (1 متخطَّى)؛
  10 فحوصات `plan()` للقدرات الجديدة كلها تمر؛ `execute("edit.lrc_import", …)` يعمل.

## ما لم يُنقل ولماذا

- **الرندر الفعلي للفيلم** (`film_pipeline.py` ‏40,062‏ سطرًا: رسم إطارات بـ PIL/NumPy، تجميع، تصدير):
  نُقل الهيكل والتخطيط والفحص فقط (S4)؛ الرندر شريحة تنفيذ لاحقة.
- **رسم الشخصيات بالبكسل** (`film_character.py` walker/sprites) وتطبيق حركات الكاميرا على صور
  (Pillow): التخطيط والقيم الحتمية فقط (S8)؛ البكسل موجود أصلًا في الوردة (`camera_2d` + `local_draw`).
- **مطابقة HarfBuzz الكاملة** (GPOS/GSUB، ‏19,346‏ كسر سطر): غير قابلة للنقل بـ stdlib؛
  التطويل والقوس والكاريوكي (S10) نموذج تخطيط، والعرض الحقيقي ملك للعارض المشكَّل.
- **التحليل الطيفي للإيقاع** (STFT، kick/snare، أقسام intro/build/drop/outro) ومحاذاة الموجتين ±6 ث:
  تحتاج FFT/librosa؛ S3 غلاف RMS زمني + BPM + شبكة. المحاذاة شريحة لاحقة إن طُلبت.
- **Blender + MCP** (`blender_bridge.py`): غير مثبّت؛ نموذج فقط.
- **خدمات مدفوعة/خارجية** (`prompts_v28.py`، توليد صور/فيديو): خارج النواة المحلية المجانية؛
  وتوليد الفيديو بالذكاء الاصطناعي محظور إقليميًا (HTTP 403) أصلًا، والمخرج في القلم
  يكتب برومبتات وينقد فقط ولا يولّد.
- **الوحدات V20–V28 العامة** (محاسبة، تطبيقات، قواعد بيانات…): مساعدات موضوعية عامة؛
  تُنقل عند طلب إنتاجي محدد، لا دفعة واحدة.
- **الشبكة وWhatsApp وترحيل بيانات المالك**: خارج نطاق قدرات الفيلم.

## قرارات تحتاج المالك (سُجلت ولم توقف العمل)

1. رفع كل هذا على main في الريموت أم يبقى محليًا؟ (التغييرات كلها محلية حتى الآن.)
2. ملفات الأمثلة الـ 7 المحلية الغائبة من الريموت (`examples/repaint-study/rebuild/*`،
   `examples/stroke-studio/*`): مخرجات مولّدة أم ملفات مفقودة من الريموت؟
3. اختبار `test_arabic_copy.py` في الريموت يؤكد 46 (قديم) — يُصلَّح في الرفع القادم مع عدّ 61.
4. الرندر الفعلي للفيلم (S4 تخطيط فقط) ومحاذاة الموجة ±6 ث: شريحتان لاحقتان إن طُلبتا.
