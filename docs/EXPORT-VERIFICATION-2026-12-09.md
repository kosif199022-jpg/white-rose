# تحقق تصدير الفيديو — Stroke + Repaint (v0.6.11)

تاريخ التحقق: 2026-12-09 — البيئة: Python 3.12.3، ffmpeg 8.1.2 (Lavf62.12.102 / Lavc62.28.102)، x264 core 164 r3108.
لم يُرفع أي شيء إلى GitHub ولم يُستخدم المتصفح.

## 1) فيديو الـ Stroke

الأوامر (من جذر `~/workspace/white-rose`، و`python` غير موجود فاستُخدم `python3`):

```sh
python3 -m white_rose.produce examples/stroke-studio/production.json /tmp/rose-stroke-studio.mp4
```

النتيجة:

| البند | الإيصال `docs/STROKE-STUDIO-RECEIPT.json` | إخراجي |
|---|---|---|
| frames | 72 | 72 |
| fps | 20 | 20 |
| الأبعاد | 252×448 | 252×448 |
| الصوت | none | none |
| decode_verified | true | true |
| sha256 | `600af20259671bc5f185a9ab5f2517f284cf84618ce939ebde8607d5d91f6226` | `96ab4178f9c6a83d737c2c22c3b07c8eb293af89695dcaba2a0d735b268a9914` |
| stroke_schedule | الجدول الزمني كاملًا (58 ضربة) | **مطابق تمامًا (dict-equal)** |

- **ليس byte-identical** (الهاش مختلف).
- **مقارنة الفريمات مع الأصل غير ممكنة**: ملف `White-Rose-Stroke-Studio.mp4` الأصلي **غير موجود على القرص إطلاقًا** — بحث كامل في `~/workspace` لم يجده، ولا في `releases/0.6.11/` ولا داخل `White-Rose-Standalone-0.6.11.zip` (الـ zip فيه بس `rose.json` و`production.json` و`make_scene.py`).
- لكن `rose.json` المحلي مطابق بايتًا لنسخة الـ zip (`fe654e97…`)، وجدول الضربات مطابق للإيصال، وتشغيلتان متتاليتان على نفس الجهاز أعطتا نفس الهاش بايتًا (`96ab4178…` مرتين) — يعني البايبلاين حتمي على نفس الجهاز.
- فحص بصري: الفريم 0 ورقة فارغة، والفريم 71 الوردة كاملة (3 وردات + سيقان + أوراق) — المحتوى صحيح.

## 2) فيديو الـ Repaint

الأوامر:

```sh
python3 -m white_rose.repaint examples/repaint-study/reference.png /tmp/repaint-test --max-side 144 --strokes 96
python3 -m white_rose.produce examples/repaint-study/rebuild/production.json /tmp/repaint-demo.mp4
```

إعادة الـ fit: **مطابقة كاملة** — كل حقول `rebuild/receipt.json` متطابقة
(width 120، height 144، strokes 96، initial_sse 439660328، final_sse 35199888،
الـ passes الثلاثة، `reference_rgb_sha256 4a9ae2db…`، `render_rgb_sha256 3456194e…`)،
و`scene.json` مطابق بايتًا لنسخة الـ rebuild.

الفيديو مقابل `releases/0.6.11/White-Rose-Repaint.mp4`:

| البند | الأصل | إخراجي |
|---|---|---|
| frames / fps / الأبعاد | 64 / 16 / 240×288 | 64 / 16 / 240×288 |
| الصوت | none | none |
| sha256 الملف | `a6e98007dec7fffb4db63ee2047c9ee23deb012e202bee529482084d4307b515` | `f2c752af0e0ec9d722716a1540caff2f4a188bed85420ca194c9063a68145f84` |
| framemd5 (كل الفريمات) | md5 `3f4f3f4e7e9437f143781cbb8184af06` | **نفس الـ md5 — فريمات متطابقة** |
| خام H.264 (annexb) | sha256 `e6606956aa8a6e4d960b0ff0e41800bd5e1aa88571c920d652d6753a26350b80` | **نفس الـ sha256 — البتستريم متطابق بايتًا** |

## 3) لماذا يختلف هاش الملف رغم تطابق الفيديو؟

الفرق كله في **حاوية MP4 فقط**، وليس في الفيديو:

- الأصل مُشفر بـ ffmpeg 7.x: `Lavf61.7.103` / `Lavc61.19.101`.
- إخراجي بـ ffmpeg 8.1.2: `Lavf62.12.102` / `Lavc62.28.102`.
- نواة x264 واحدة في الاثنين: `core 164 r3108`.
- سلاسل إصدار المكتبة دي مكتوبة في رأس الـ MP4، فهي بتغيّر حجم الـ moov بايت واحد
  (1577 مقابل 1578) وبتحرّك كل الأوفستات اللي بعدها — عشان كده الهاش مختلف
  رغم أن البتستريم نفسه متطابق بايتًا (مُثبت في الـ repaint).
- لا يوجد `creation_time` مضمّن (mvhd creation_time = 0)، فالملف حتمي على نفس الجهاز.

نفس التفسير ينطبق على الأرجح على هاش الـ stroke (`600af202…` اتعمل بـ Lavf61)،
لكن ده **استنتاج بالقياس مش إثبات** — إثبات فريمات الـ stroke محتاج الملف الأصلي نفسه.

## 4) إصلاحات

**لا يوجد أي إصلاح.** الكود اشتغل من أول مرة بالأوامر الموثقة، ولم أعدّل أي ملف في `white_rose/`.

## 5) فجوات معروفة

- فيديو الـ stroke **بدون صوت أصلًا** (`sound: null` في `production.json`، والإيصال يقول `audio: none`) — ده سلوك موثّق مش عطل، ومفيش صوت مخترع.
- فيديو الـ repaint برضه بدون صوت.
- الملف الأصلي `White-Rose-Stroke-Studio.mp4` غير موجود على القرص، فمقارنة الفريمات
  مع الأصل مستحيلة حاليًا؛ المقارنة المتاحة هي الميتاداتا + جدول الضربات فقط.
- الهاش البايتي للملف مش قابل لإعادة الإنتاج عبر إصدارات ffmpeg مختلفة
  (سلاسل Lavf/Lavc في الحاوية) — المقارنة الصح هي framemd5 / البتستريم الخام،
  مش sha256 الملف.

## ملفات الإثبات (في /tmp)

- `/tmp/rose-stroke-studio.mp4` + `/tmp/rose-stroke-studio.receipt.json`
- `/tmp/repaint-demo.mp4` + `/tmp/repaint-demo.receipt.json`
- `/tmp/repaint-test/` (scene.json + preview.png + receipt.json من إعادة الـ fit)
- `/tmp/repaint-mine.h264` و`/tmp/repaint-orig.h264` (البتستريم الخام المتطابق)
- `/tmp/fmd5-mine.txt` و`/tmp/fmd5-orig.txt` (framemd5 المتطابق)
