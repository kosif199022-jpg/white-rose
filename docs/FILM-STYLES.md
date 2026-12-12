# أساليب الأفلام بالكود

ثلاث قدرات تجعل لكل فيلم أسلوبًا واضحًا وفيلمًا تجريبيًا مصنوعًا بالكود فقط، بلا نموذج فيديو:

| القدرة | ماذا تفعل |
| --- | --- |
| `film.style_library` | 12 أسلوبًا أصليًا للوردة، لكل منها لوحة ألوان وخلفية ونمط حركة وكاميرا وخط وقواعد افعل/لا تفعل. بحث بـ`query` أو `pattern`. |
| `film.style_custom` | أسلوبك الخاص: يتحقق من الحقول ويقيس تباين كل لون مع الخلفية (3:1 على الأقل للون واحد) ويعيد بصمة SHA-256. يرفض حقول `prompt` و`guide` و`style_text`. |
| `film.style_demo` | يرسم فيلمًا قصيرًا (1–12 ثانية) إطارًا إطارًا بـPillow، ويكتب بصمة لكل إطار وتقرير `report.json`، ثم MP4 عبر FFmpeg إن وُجد. |

الأنماط: `drift` و`rain` و`orbit` و`scan` و`waves` و`petals` و`bloom` و`stripes`.
حركات الكاميرا: `static` و`push_in` و`pull_out` و`pan_left` و`pan_right` و`sway`.

```sh
echo '{"query": "rain"}' > q.json && python -m white_rose run film.style_library q.json
echo '{"style": "first-rain-dust", "out_dir": "out/rain", "seconds": 4}' > p.json
python -m white_rose run film.style_demo p.json
```

أسلوب خاص:

```json
{"style": {"name": "My Dawn", "palette": ["#ffffff", "#ffcc66"], "background": "#101820",
           "pattern": "drift", "camera": "push_in", "do": ["slow rise"], "dont": ["neon"]},
 "out_dir": "out/dawn"}
```

## القبول

- نفس الأسلوب والبذرة والمقاس يعطي نفس بصمة البكسلات `film_pixels_sha256`؛ تغيير البذرة يغيّرها.
- `out_dir` يجب أن يكون مجلدًا جديدًا أو فارغًا؛ لا يُكتب فوق أي ملف.
- عند غياب FFmpeg يكون `mp4` فارغًا مع السبب، والإطارات موجودة.

## المصدر والحقوق

الفكرة مدروسة من [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar/tree/439b98af08b04400f8fd8a8dd19cd773c0c96532)
(الالتزام `439b98a`). ترخيصه مختلط: الكود MIT، والأدلة وبرومبتات الأساليب CC BY-NC 4.0
(غير تجاري)، والأفلام التجريبية CC BY 4.0 مع مواد طرف ثالث. لم يُنقل منه أي كود أو برومبت
أو دليل أو صورة أو صوت أو فيلم. الأساليب الاثنا عشر وأسماؤها وراسمها مكتوبة للوردة من الصفر.
