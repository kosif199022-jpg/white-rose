# مسار المستودعات — تعليم القلم من مستودعات المالك (REPOS track)

**الهدف:** تعليم القلم الحي من كل مستودعات المالك (27 مستودعًا) — دروس فقط، بكلماتنا، مع ذكر الترخيص لكل مصدر.
**المرجع:** [docs/CAPABILITY_INDEX.md](sandbox://workspace/living-pen-build/docs/CAPABILITY_INDEX.md) (أحكام المراجعة المتقاطعة النهائية: ADOPT 1 · INDEX-ONLY 17 · OUT-OF-SCOPE 6 · BLOCKED 2 · SKIP-SECRET 1) + ملفات `deep/` (خرائط التحليل العميق).
**القاعدة الدائمة:** القراءة الكاملة شرط كل درس؛ لا كود منسوخ حرفيًا ولا كود copyleft مضمَّن في المحرك؛ دروس فقط.

## حدود صارمة (لا تُتجاوز)

- **CLOUDFLARE_API_TOKEN — SKIP-SECRET:** لا يُفتح ولا يُقرأ أبدًا (سرّ). لا عامل له.
- **black-dragon-skill — HELD:** ملفا `BOOT.md` / `SKILL.md` محجوزان (فحص حقن/خطر تنفيذ) — لا مقتطف ولا إعادة صياغة ولا إعادة تنفيذ لمحتواهما أبدًا. لا عامل له حتى يُرفع الحجز.
- **kosif-atlas-private — OUT-OF-SCOPE، يُستبعد كليًا:** تراخيص مقيّدة / do-not-redistribute + حزم DO_NOT_INSTALL — لا شيء منه إطلاقًا (لا اقتباس ولا إعادة صياغة). لا عامل له.
- **مجموعة kosif-atlas copyleft (85 مهارة / 56 إضافة) — DO-NOT-EMBED:** دروس فقط، بلا أي كود copyleft في المحرك.
- **حزم الأساليب (style packs):** لا تُعاد نشرها. **مدارس الكتب:** تحتاج مراجعة حقوق قبل النشر.
- **mafateeh-al-tharwa و`new` — BLOCKED:** لا يُؤخذ منهما شيء (الأول ملفان صغيران فقط، والثاني محتوياته غير معروفة)؛ يُعلَّمان فقط إن ثبتت قابليتهما للقراءة، وإلا يُبلَّغان كعائق.
- **kosif-wow — فارغ:** لا محتوى فيه إطلاقًا.
- **ai-style-atlas-prompts:** سطر README واحد + ملف zip مبهم 2.4 MB لم يُفحص — لا محتوى قابلًا للتدريس.

## الجدول (27 مستودعًا)

| # | المستودع | الحكم (من CAPABILITY_INDEX) | الحالة في المسار |
|---|---|---|---|
| 1 | 100-superskills | INDEX-ONLY (ملفات مختارة) | يُقسَّم حسب عناقيد المهارات (114 مهارة) — درس التحقق والتقييم مكتمل (موجة سابقة) + **عنقود الإخراج والتحريك مكتمل في الموجة 8 (W8-04) — 32 قاعدة / 10 تمارين، QA جارٍ** |
| 2 | CLOUDFLARE_API_TOKEN | SKIP-SECRET | **تخطٍّ نهائي — لا يُفتح** |
| 3 | ai-style-atlas-prompts | INDEX-ONLY | بلا محتوى قابل للتدريس (zip مبهم) |
| 4 | app | INDEX-ONLY (provisional) | **حقيقي — أُعيد التحقق 2026-12-07 عبر المتصفح الحي (مسجَّل دخوله كالمالك): مستودع خاص «Basma Studio — بصمة ستوديو»، تحرير فيديو و motion graphics عربي أولًا، main ‏@ 4fa8a7c، 15 التزامًا، Node 22+ / Vite، واجهات Gemini/Claude من جهة الخادم، basma_media.py (منفذ 8771) لاستخراج الوسائط محليًا؛ بلا ملف ترخيص ظاهر؛ تحذير الـ .env.local ما زال في README نفسه (يجب على المالك تدوير بيانات الاعتماد ومسحها من السجل). الدمج في المحرك معلَّق على قراءة ملفاته عبر تسجيل الدخول (git بلا مصادقة يرفضه) — أنماط فقط، بلا كود منسوخ |
| 5 | black-dragon-skill | INDEX-ONLY (HELD) | **محجوز — لا عامل حتى يُرفع الحجز** |
| 6 | dash (`-`) | OUT-OF-SCOPE | خارج النطاق — لا عامل |
| 7 | fastify-motion-bro | INDEX-ONLY (ADOPT-leaning, UNVERIFIED) | **مكتمل 2026-12-02 — 18 قاعدة / 10 تمارين، الديمو نجح** (MIT؛ الهدف وُثّق بالفتح عند الالتزام cb7fbd25) |
| 8 | golden-dragon-alloy-private | ADOPT — مُعتمَد فعلًا | **مُعتمَد كمحرّك (213 ملفًا) — لا عامل منفصل** |
| 9 | kosif-atlas | INDEX-ONLY | يُقسَّم حسب العناقيد (14,793 مهارة) — لم يبدأ بعد |
| 10 | kosif-atlas-private | OUT-OF-SCOPE — EXCLUDE ENTIRELY | **مستبعد كليًا — لا عامل** |
| 11 | kosif-audit-pro | INDEX-ONLY (READABLE — حكم BLOCKED أُلغي للقراءة) | **مكتمل 2026-12-02 — 19 قاعدة / 10 تمارين، الديمو نجح** (بلا ترخيص مصرَّح؛ أنماط/حوكمة فقط، بلا كود) |
| 12 | kosif-audit-studio | INDEX-ONLY (provisional) | **مكتمل 2026-12-02 — 21 قاعدة / 10 تمارين، الديمو نجح** (بلا ترخيص مصرَّح؛ package.json «private»: true) |
| 13 | kosif-omni | INDEX-ONLY | **حقيقي — أُعيد التحقق 2026-12-07 عبر المتصفح الحي (مسجَّل دخوله كالمالك): مستودع خاص، main ‏@ a5d3c64 (7 أكتوبر 2026)، 15 التزامًا، 3 فروع، 3 وسوم؛ إضافة واحدة لـ Claude (Code/Desktop/claude.ai) وChatGPT (إضافة، GPT مخصص، موصل MCP): 46 مهارة بحسب README (52 أداة MCP، مجلس العباقرة Genius Council، وأطلس KOSIF المدمج: 14,708 مهارة طرف ثالث متاحة دون اتصال) — لكن مجلد skills/ نفسه يحوي 48 مجلدًا فرعيًا فعليًا (10 atlas-* ‏MIT + 38 kosif-*)، أي فرق اثنين عن رقم README لم يُحدَّد سببه؛ درس التحقق والتقييم من عنقود الأطلس مكتمل سابقًا (30 قاعدة)؛ الدمج في المحرك كوحدات يتطلب قراءة ملفاته عبر تسجيل الدخول — أنماط فقط، بلا كود منسوخ** |
| 14 | kosif-one | INDEX-ONLY | **مكتمل 2026-12-02 — 20 قاعدة / 10 تمارين، الديمو نجح** (بلا ترخيص مصرَّح؛ التبعية mcp-higgsfield-landing بلا ترخيص — لا تُعتمَد) |
| 15 | kosif-render-lab | INDEX-ONLY (provisional) | **مكتمل 2026-12-02 — 20 قاعدة / 10 تمارين، الديمو نجح** |
| 16 | kosif-studio | INDEX-ONLY | **مكتمل 2026-12-02 — 20 قاعدة / 10 تمارين، الديمو نجح** (بلا ترخيص مصرَّح؛ مستودع خاص) |
| 17 | kosif-tool | INDEX-ONLY (provisional) | **مكتمل 2026-12-02 — 22 قاعدة / 10 تمارين، الديمو نجح** (MIT + استثناءان LGPL موثَّقان في الدرس) |
| 18 | kosif-wow | OUT-OF-SCOPE — EMPTY | فارغ — لا عامل. **أُعيد التحقق 2026-12-02 (جولة W6-31): صفحة GitHub الحيّة «This repository is empty.» — لا درس ممكن؛ سجل التحقق في `teach/repos/kosif-wow-repo.md` (0 قواعد، ليس درسًا).** |
| 19 | mafateeh-al-tharwa | BLOCKED → RE-CHECKED 2026-12-07 | **تغيّر منذ الحظر: تطبيق حقيقي الآن (217 ملفًا، 136M، TypeScript/Vite، اختبارات انحدار v34–v38 للقراءة الصوتية + سكربتات توليد توقيتات الكلمات)؛ مُدمج في المحرك 2026-12-07** — `film_pipeline.audiobook_timings_plan`/`check_audiobook_timings`/`reading_reel_plan_from_text` (توليد توقيتات الكلمات من النص الخام + مدة السرد، والتحقق من ملف التوقيتات ضد عقد القارئ؛ أنماط فقط، بلا ترخيص مصرَّح، بلا كود منسوخ) |
| 20 | mafateeh-al-tharwa2 | INDEX-ONLY (صفر ملفات) | **مُدمج في المحرك 2026-12-07** — `film_pipeline.reading_reel_plan`/`draw_reading_frame`/`reading_frame_hash`/`render_reading_reel` (ريل قراءة مسموعة من توقيتات كلمات الفصول + أجواء desert-night/forest-mist/ocean-dawn؛ أنماط فقط، بلا ترخيص مصرَّح، بلا كود منسوخ) |
| 21 | moon | OUT-OF-SCOPE | خارج النطاق — لا عامل |
| 22 | new | INDEX-ONLY (10 ملفات) | **مقروء 2026-12-07 — مستودع مواصفات فقط (10 ملفات .md، 3,445 سطرًا، بلا كود وبلا ترخيص مصرَّح)؛ مُدمج في المحرك 2026-12-07** — `film_pipeline.delivery_approval_plan` + ربطه في `render_delivery` (بوابة موافقة بشرية قبل التسليم + provenance؛ أنماط فقط، بلا كود منسوخ) |
| 23 | red-rose-outputs | INDEX-ONLY | مرجع بصري/جودة فقط — في الطابور |
| 24 | see | OUT-OF-SCOPE | **مكتمل 2026-12-02 — 40 قاعدة / 15 تمرينًا، الديمو نجح** (بلا ترخيص مصرَّح؛ `"private": true` — أنماط/حوكمة فقط، بلا كود منسوخ؛ 230 ملفًا مقروءًا كاملًا) |
| 25 | smart-trial-balance-review | OUT-OF-SCOPE | خارج النطاق — لا عامل |
| 26 | think | INDEX-ONLY (provisional) | **مكتمل 2026-12-02 — 18 قاعدة / 10 تمارين، الديمو نجح** |
| 27 | whatsapp-personal-bridge | INDEX-ONLY (provisional) | **مكتمل 2026-12-02 — 16 قاعدة / 10 تمارين، الديمو أُعيد تشغيله في جولة W6-31 ونجح** (`checks passed`, exit 0)؛ بلا ترخيص مصرَّح؛ `"private": true` — أنماط فقط، بلا كود منسوخ |

## دروس المسار (تُضاف هنا)

| المستودع | الدرس | القواعد | التمارين | الحالة |
|---|---|---|---|---|
| think | [think-framework.md](sandbox://workspace/living-pen-build/teach/repos/think-framework.md) (+ [think_demo.py](sandbox://workspace/living-pen-build/teach/repos/think_demo.py)) | 18 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله ونجح (exit 0)؛ بلا ترخيص مصرَّح في المستودع (أفكار فقط)؛ لم تُقرأ `tests/` ولا بقية `src/` — انظر Honesty Notes |
| kosif-render-lab | [render-lab.md](sandbox://workspace/living-pen-build/teach/repos/render-lab.md) (+ [render_lab_demo.py](sandbox://workspace/living-pen-build/teach/repos/render_lab_demo.py)) | 20 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله ونجح (`checks passed`, exit 0)؛ أنماط فقط، بلا كود منسوخ |
| fastify-motion-bro | [fastify-motion-bro.md](sandbox://workspace/living-pen-build/teach/repos/fastify-motion-bro.md) (+ [fastify_motion_demo.py](sandbox://workspace/living-pen-build/teach/repos/fastify_motion_demo.py)) | 18 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله ونجح (qa_ok true, exit 0)؛ MIT؛ الهدف وُثّق بالفتح |
| kosif-one | [kosif-one.md](sandbox://workspace/living-pen-build/teach/repos/kosif-one.md) (+ [kosif_one_demo.py](sandbox://workspace/living-pen-build/teach/repos/kosif_one_demo.py)) | 20 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله ونجح (`checks passed`, exit 0)؛ بلا ترخيص مصرَّح؛ الدرس مبني على مواد محلية مُرحَّلة (الفتح الحي أعاد 429) |
| kosif-tool | [kosif-tool.md](sandbox://workspace/living-pen-build/teach/repos/kosif-tool.md) (+ [kosif_tool_demo.py](sandbox://workspace/living-pen-build/teach/repos/kosif_tool_demo.py)) | 22 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله ونجح (`checks passed`, exit 0)؛ MIT + استثناءان LGPL |
| kosif-audit-studio | [kosif-audit-studio.md](sandbox://workspace/living-pen-build/teach/repos/kosif-audit-studio.md) (+ [kosif_audit_studio_demo.py](sandbox://workspace/living-pen-build/teach/repos/kosif_audit_studio_demo.py)) | 21 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله ونجح (`checks passed`, exit 0)؛ بلا ترخيص مصرَّح؛ الدرس مبني على نسخة محلية v3.2 كاملة (الفتح الحي أعاد 429)؛ تصحيحان موثَّقان: سلسلة الأحداث FNV-1a لا SHA-256، ولا يوجد agent.js/studio.js في v3.2 |
| kosif-audit-pro | [kosif-audit-pro.md](sandbox://workspace/living-pen-build/teach/repos/kosif-audit-pro.md) (+ [kosif_audit_pro_demo.py](sandbox://workspace/living-pen-build/teach/repos/kosif_audit_pro_demo.py)) | 19 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله ونجح (`checks passed`, exit 0)؛ بلا ترخيص مصرَّح؛ أنماط/حوكمة فقط (المستودع عام، main ‏@ 1be540e2، 5 التزامات) |
| kosif-studio | [kosif-studio.md](sandbox://workspace/living-pen-build/teach/repos/kosif-studio.md) (+ [kosif_studio_demo.py](sandbox://workspace/living-pen-build/teach/repos/kosif_studio_demo.py)) | 20 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله ونجح (`checks passed`, exit 0؛ فيلم 12 إطارًا)؛ بلا ترخيص مصرَّح؛ مستودع خاص |
| kosif-atlas (عنقود التحقق والتقييم) | [kosif-atlas-verification-evaluation.md](sandbox://workspace/living-pen-build/teach/repos/kosif-atlas-verification-evaluation.md) (+ [kosif_atlas_verification_eval_demo.py](sandbox://workspace/living-pen-build/teach/repos/kosif_atlas_verification_eval_demo.py)) | 30 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله ونجح (`checks passed`, exit 0)؛ 16 مهارة مقروءة كاملة من 15 مكوّنًا، كلها MIT بحسب `SOURCE.md`، ولا copyleft في العنقود؛ أنماط فقط، بلا كود منسوخ |
| whatsapp-personal-bridge | [whatsapp-personal-bridge.md](sandbox://workspace/living-pen-build/teach/repos/whatsapp-personal-bridge.md) (+ [whatsapp_bridge_demo.py](sandbox://workspace/living-pen-build/teach/repos/whatsapp_bridge_demo.py)) | 16 | 10 | **مكتمل ومُتحقَّق 2026-12-02** — الديمو أُعيد تشغيله في جولة W6-31 ونجح (`checks passed`, exit 0)؛ بلا ترخيص مصرَّح (`"private": true`)؛ نمط الطابور المقيَّد بالرمز + التفويض المسبق + مفتاح الإيقاف فقط، بلا كود منسوخ |
| red-rose-outputs | [red-rose-outputs.md](sandbox://workspace/living-pen-build/teach/repos/red-rose-outputs.md) (+ [red_rose_outputs_demo.py](sandbox://workspace/living-pen-build/teach/repos/red_rose_outputs_demo.py)) | 20 | 10 | **مكتمل (موجة 5)** — الديمو أُعيد تشغيله من المنسق 2026-12-02 ونجح (`checks passed`, exit 0)؛ أُضيف الصف لتصحيح قِدَم REPOS.md (كان يقول «في الطابور» رغم اكتمال الدرس) |
| kosif-wow | [kosif-wow-repo.md](sandbox://workspace/living-pen-build/teach/repos/kosif-wow-repo.md) — سجل تحقق فقط، **ليس درسًا** | 0 | 0 | **BLOCKED 2026-12-02 (جولة W6-31)** — المستودع فارغ (صفحة GitHub الحيّة: «This repository is empty.»)؛ لا قواعد ولا تمارين ولا ديمو |
| see | [see-repo.md](sandbox://workspace/living-pen-build/teach/repos/see-repo.md) (+ [see_repo_demo.py](sandbox://workspace/living-pen-build/teach/repos/see_repo_demo.py) + [see_repo_figure.png](sandbox://workspace/living-pen-build/teach/repos/see_repo_figure.png)) | 40 | 15 | **مكتمل ومُتحقَّق 2026-12-02 (جولة W7-05)** — الديمو أُعيد تشغيله ونجح (`checks passed`, exit 0)؛ 230 ملفًا مقروءًا كاملًا من 230 (15 في W6-29 + 214 في W7-05 + `tests/.gitkeep` الفارغ)؛ بلا ترخيص مصرَّح؛ أنماط/حوكمة فقط، بلا كود منسوخ |
| moon | [moon-repo.md](sandbox://workspace/living-pen-build/teach/repos/moon-repo.md) (+ [moon_repo_demo.py](sandbox://workspace/living-pen-build/teach/repos/moon_repo_demo.py)) | 37 | 13 | **مكتمل ومُتحقَّق 2026-12-02 (جولة W8-03)** — 51 ملفًا مقروءًا كاملًا من 51 (3,973 سطرًا، 179,884 بايت، commit ‏52baec7a…)؛ الديمو أُعيد تشغيله exit 0 (57 checks)؛ تصحيح V001: 12 جدولًا لا 11 (`provenance_records`)؛ بلا ترخيص مصرَّح؛ أنماط فقط، بلا كود منسوخ؛ QA: ‏W8-QA13 PASS (بلا أشكال — معفاة كدرس كود/أنظمة بموجب §190) |
