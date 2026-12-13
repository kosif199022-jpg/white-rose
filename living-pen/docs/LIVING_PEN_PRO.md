# القلم الحي برو / Living Pen Pro

حزمة `engine/living_pen/pro/` بتضيف للقلم الحي أدوات رسم كاملة فوق مسار القلم الأصلي: فُرش بتحس بالضغط، طبقات، حبر ذكي، تعبئة، استيراد وتصدير SVG، ملف طبقات يتفتح في Krita وGIMP وMyPaint، وأدوات مبنية على قواعد الكتب اللي القلم اتعلمها.

`engine/living_pen/pro/` adds a full drawing toolset on top of the original qalam path. Everything below is code with tests (`engine/test_living_pen_pro.py`, 26 tests, in CI). Numpy + Pillow only.

![ورقة الفُرش](pro/pro_brush_sheet.jpg)

## الأجزاء / Parts

| الملف | بيعمل إيه |
|---|---|
| `brushes.py` | 16 فرشة (رصاص 2B و6B، فاين لاينر، قلم حبر، قلم خط عربي، ماركر، فرشة مدورة، فرشة مسطحة، فرشة ناشفة، فحم، طباشير، كرايون، إيربرش، ألوان مائية، ممحاة، تلطيخ). كل فرشة مجموعة أرقام مش صورة: الحجم، الحدّة، الضغط بيغيّر العرض والكثافة، حبيبات الورق، شعيرات بتنشف مع طول الضربة. |
| `layers.py` | طبقات بعشر أوضاع دمج (normal، multiply، screen، overlay، darken، lighten، add، hard_light، soft_light، difference)، وتصدير وقراءة OpenRaster (`.ora`). |
| `smart.py` | تثبيت اليد (خيط مسحوب، متوسط، One-Euro)، تبسيط المسار، ضغط تقديري لضربات الماوس، تمييز الشكل المقصود، تماثل (مرآة، دوراني، ماندالا)، والتقاط خط المنظور. |
| `fill.py` | تعبئة بتحترم الخطوط وبتقفل الفتحات الصغيرة، وتدرّج خطي ودائري. |
| `vector.py` | قراءة SVG (كل أوامر المسار والتحويلات والأشكال الأساسية) وكتابة SVG بعرض متغيّر حسب الضغط. |
| `book_tools.py` | أدوات من قواعد الكتب، كل دالة مكتوب فيها ملف الدرس ورقم القاعدة (الجدول تحت). |
| `knowledge.py` | مستشار الكتب: بحث عربي وإنجليزي في قواعد `teach/` (19,662 قاعدة من 519 ملف درس وقت الكتابة، منها 4,906 في مسار الرسم). |
| `document.py` | مستند JSON واحد للرسمة كلها: ورق، طبقات، وعمليات. |
| `inverse.py` (معدّل) | `paint_curved`: رسم عكسي بضربات منحنية على طريقة Hertzmann 1998 الكاملة. |

## أدوات الكتب / Book tools

القواعد ملخصات بكلامنا من دروس `teach/drawing/`، مش نصوص من الكتب.

| الدالة | الدرس | القواعد | بتعمل إيه |
|---|---|---|---|
| `hatch`, `value_scale` | `rendering-in-pen-and-ink-guptill.md` | 13، 14، 16، 19 | تهشير يدّي الدرجة المطلوبة بتباعد الخطوط وعرضها؛ عند الدرجة الوسطى الخط بعرض الفراغ. |
| `value_study` | `successful-drawing-loomis.md` | 36 | تبسيط الصورة لأربع درجات (أو 2 إلى 9). |
| `light_shadow_gap` | `color-and-light-gurney.md` | 7 | فحص إن بين النور والظل نحو خمس درجات. |
| `gamut_mask` | `color-and-light-gurney.md` | 11، 23 | مثلث على عجلة اللون، وأي لون براه يتسحب لجواه. |
| `light_falloff` | `color-and-light-gurney.md` | 5 | الضوء بيقل مع مربع المسافة. |
| `perspective_grid` | `successful-drawing-loomis.md` | 12، 19، 20 | شبكة منظور بنقطة أو نقطتين أو تلاتة على خط الأفق. |
| `depth_spacing` | `successful-drawing-loomis.md` | 17 | توزيع وحدات متساوية في العمق. |
| `figure_at` | `successful-drawing-loomis.md` | 25، 26 | طول أي شخص واقف من الشخصية المفتاحية وخط الأفق. |
| `screen_divisions` | `framed-ink-2-mateu-mestre.md` | 40 | أثلاث وأنصاف وأرباع الكادر. |
| `copperplate_guides` | `mastering-copperplate-calligraphy-winters.md` | 9، 11، 12 | ورقة إرشاد بنسبة 3:2:3 وميل 55 درجة. |

## المستند / The document

```json
{"width": 640, "height": 640, "seed": 7, "paper": {"preset": "cold_press"},
 "layers": [
  {"name": "wash", "blend": "multiply", "ops": [
    {"op": "wash", "points": [[250,300],[400,320]], "radius": 78, "pigment": "quinacridone_rose"}]},
  {"name": "ink", "ops": [
    {"op": "stroke", "brush": "ink_pen", "points": [[320,300],[286,238],[320,180]], "pressure": [0.3,0.9,0.5],
     "symmetry": {"mode": "radial", "center": [320,330], "count": 8}},
    {"op": "shape", "kind": "circle", "center": [320,330], "radius": 28, "fill": [224,170,60]},
    {"op": "fill", "at": [100,100], "color": [200,60,60], "gap": 2},
    {"op": "hatch", "polygon": [[70,560],[570,560],[570,600],[70,600]], "value": 0.4}]}]}
```

العمليات: `stroke`، `shape` (line، rectangle، circle، ellipse، polygon، star، arc)، `fill`، `gradient`، `hatch`، `guides` (halves، thirds، quarters، perspective، copperplate)، `svg`، `wash`، `clear`.
الحدود: اللوحة لحد 4096 بكسل للضلع و9 ميجابكسل، 32 طبقة، 4000 عملية، 400 ألف نقطة.

![المثال](pro/pro_sample.jpg)

## التشغيل / How to use it

```bash
# سطر الأوامر (الكتابة محتاجة --approve-write ومابتكتبش فوق ملف موجود)
python3 engine/rose.py pen pro sample --out drawing.json --approve-write
python3 engine/rose.py pen pro render drawing.json --out drawing.png --approve-write   # أو .ora أو .svg
python3 engine/rose.py pen pro paint photo.jpg --out painted.png --strokes strokes.json --approve-write
python3 engine/rose.py pen pro value-study photo.jpg --levels 4 --out values.png --approve-write
python3 engine/rose.py pen pro advise "التهشير بالحبر" -k 5
python3 engine/rose.py pen pro recognize points.json
python3 engine/rose.py pen pro brushes
python3 engine/rose.py pen pro books

# أمثلة جاهزة
python3 examples/pro_demo.py
```

- **الاستوديو:** `python scripts/start-studio.py` وبعدين افتح `/draw` (أو زر «لوحة الرسم برو»). ارسم بالقلم أو الماوس أو الإصبع؛ بعد كل ضربة المحرك بيرسمها بالفرشة الحقيقية. فيه فُرش، طبقات، تماثل، تصحيح الشكل، تعبئة، غسلة مائية، ورق، خطوط إرشاد، تراجع وإعادة، بحث في قواعد الكتب، وتنزيل PNG وORA وSVG.
- **MCP:** خمس أدوات جديدة جنب التلاتة القديمة: `living_pen_pro_brushes`، `living_pen_pro_sample`، `living_pen_pro_draw` (PNG أو SVG)، `living_pen_pro_recognize`، `living_pen_pro_advise`. كلها من غير قراءة أو كتابة ملفات.
- **بايثون:**

```python
from living_pen.pro import document, knowledge
png = document.export(document.sample(), "png")
rules = knowledge.advise("منظور بنقطتين", k=5, track="drawing")
```

## اللي اتقاس / Measured

- **تمييز الأشكال** (300 محاولة لكل شكل، رعشة 2.5 بكسل): خط 100%، دايرة 100%، مثلث 99%، مستطيل 96%، قطع ناقص 94% إلى 99%، خماسي 81%، سداسي 42% (الباقي بيتقري دايرة).
- **بعد كشف الأركان من قمم زاوية الانعطاف** (50 محاولة لكل شكل، رعشة 2 بكسل): خماسي 98%، سداسي 100%، ثماني 66%، والسبعة أشكال مع بعض 95% (كانت 71%). برعشة 4 بكسل: 83% (كانت 60%)، والثماني لسه بيتقري دايرة غالبًا.
- **الرسم العكسي** على صورة 240 بكسل: الضربات المنحنية 1431 ضربة وخطأ 14.06، والمستقيمة 1696 ضربة وخطأ 14.37 (البداية 63.29).
- **الحتمية:** نفس المستند ونفس الـ seed بيطلعوا نفس البكسلات (مختبَر على لينكس بس).

## اللي مش متعمل / Not done

- الخط العربي اليدوي بمقاييس ابن مقلة، والرسم العكسي التفاضلي، وحلّال المياه الضحلة للحبر: لسه زي ما هم في صندوق الحالة.
- فرشة التلطيخ بتسحب اللون على طبقتها بس، ومفيش خلط ألوان بين الطبقات.
- `vector.read_svg` مابيقراش CSS stylesheets ولا `<use>` ولا النص ولا التدرجات.
- تصدير SVG بيطلّع هندسة الضربات بعرضها، من غير حبيبات الورق والغسلات والتعبئة.
- ملف ORA اتراجع بقراءته تاني وبمطابقة بنيته للمواصفة؛ فتحه في Krita وGIMP لسه ماتجرّبش.
- لوحة `/draw` مقاسها ثابت 800×600.
