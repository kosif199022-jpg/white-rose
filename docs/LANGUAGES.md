# كل لغات البرمجة في الوردة

الوردة تحمل 20 عاملًا أصليًا تحت `white_rose/workers/`، كل عامل يرسم طبقة خطوط بلغة مختلفة:
JavaScript وC وC++ وPerl وTcl وRuby وGo وRust وBash وAWK وJava وPython وjq وTypeScript وLua
وFennel وNadesiko وMETAFONT وMetaPost وPostScript.

| القدرة | ماذا تفعل |
| --- | --- |
| `render.languages` | حالة كل لغة. مع `test: true` يشغّل عامل كل لغة متاحة ويعيد عدد الخطوط وبصمتها. |
| `render.language_layers` | مشهد من 1–8 طبقات بلغات وبذور مختلفة إلى `scene.json`، و`mp4: true` يرسمه فيلمًا عبر FFmpeg. |

الحالات: `tested_ok` (شُغّل فعلًا ونجح)، `detected_not_tested` (البرنامج موجود ولم يُشغَّل)،
`missing_or_not_on_path`، `failed` (مع الخطأ)، `optional_profile_not_configured` لـFennel
وNadesiko (انظر [MIGRATION-FENNEL-LAYER.md](MIGRATION-FENNEL-LAYER.md)).

```sh
echo '{"test": true}' > p.json && python -m white_rose run render.languages p.json
echo '{"scene": {"width": 180, "height": 320, "layers": [{"language": "go", "seed": 3}, {"language": "rust", "seed": 3}]}, "out_dir": "out/lang", "mp4": true}' > q.json
python -m white_rose run render.language_layers q.json
```

`python -m white_rose doctor` يبيّن برامج كل اللغات الموجودة. الوردة لا تثبّت مترجمًا ولا
تنزّل شيئًا، وتشغّل العمال المشحونة معها فقط، لا كود المستخدم.
