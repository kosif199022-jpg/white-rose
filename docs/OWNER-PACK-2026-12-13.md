# حزمة المالك 2026-12-13 — جرد ودمج وتوصيل

القدرات: 399 ← **405**. HEAD قبل الرفع: `3e1df33`. Pin القلم بعد الحكم على
دلتا runs 324–337: `ea6e3f2` (توحيدات film_gate_common/fixtures فقط،
سلوك محفوظ بالبصمة في كل run؛ لا قدرة جديدة ولا مقابل ناقص في الوردة).

## حكم الملفات العشرة

| الملف | الحكم | ما دُمج |
|---|---|---|
| motion-mesh-director.zip | المهارة موجودة أحدث (V4) لكن SKILL.md ناقصة | أُضيفت `skills/motion-mesh-director/SKILL.md`؛ لم تُستبدل السكربتات الأحدث |
| GEMINI_FONTS_LESSON_AR.md | جديد كقواعد | `text.font_rewrite_gate` (إعادة كتابة، حبر، IoU، تغطية، تشكيل) |
| maharat-al-dua-v22.zip | أقدم من V23 المثبتة (124/127 ملفًا مطابقًا) | `film.dua_intake_gate` من قواعد V23؛ لا رجوع بإصدار |
| StarParcel-V6.zip | طبقة QA مدمجة جزئيًا | `film.parcel_qa_gate` |
| dxhmen-fonts-pack.zip | خطوط OFL 1.1 بدائل معاد تسميتها | `text.font_pack_registry` (أدوار+بيان+تراخيص؛ البيناريات تبقى في حزمة المالك) |
| Stormbound-Director-QA.json | تقرير QA | داخل `film.parcel_qa_gate` (cadence/temporal/صوت أصلي) |
| 12…Claude.pdf | قائمة مهارات طرف ثالث (4 صفحات) | `think.external_skill_intake` فقط؛ لا نص منسوخ ولا تثبيت |
| el-ragel-wel-sit.zip | مثبتة (53/54 مطابقًا) | لا رجوع؛ موصولة في دكتور الأدوات |
| AGENT_PLAYBOOK_AR.md | دليل تشغيل دعاء | قواعد عامة في `film.dua_intake_gate`؛ لا مسارات/تعليمات حرفية |
| maharat-al-dua-v19.zip | أقدم بكثير؛ أمثلة J قديمة وملفات محلية | لا دمج (يُبقي V23) |

## التوصيل بالأدوات (فحص فعلي 2026-12-13)

- محلي موثّق: ffmpeg/ffprobe 8.1.2، Python 3.12.3، Node v24.22.1،
  المهارات الست المثبتة + motion-mesh-director.
- لابتوب المالك عبر SSH موثّق: muse-worker@DESKTOP-EUGN3DS،
  Ruby 3.4.12، Blender 5.2.3 LTS، مجلد OpenToonz موجود
  (الرندر headless غير مثبت).
- مكتشف من جرد اللابتوب اليوم: Krita 5.3.4.1، Inkscape 1.4.4، OBS 33.0.0.
- GitHub موثّق قراءة (list_commits)؛ الكتابة واجهة ويب فقط.
- Google Drive: عقد موصول، لم يُفحص في هذا التشغيل.
- التشغيل: `python scripts/toolchain_doctor.py` (مع
  `WHITE_ROSE_SKILLS_DIR` و`--observations` لحالات اللابتوب/الموصلات).

حدود: لا أسرار، لا نصوص كتب/طرف ثالث، لا كوبي لفت مدمج، لا تثبيت مدفوع،
لا نشر تلقائي.
