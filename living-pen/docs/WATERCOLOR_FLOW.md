# الألوان المائية: المياه الضحلة والـ blooms | Watercolour flow and blooms

`engine/living_pen/wetflow.py` بيكمّل `media.py` بثلاث حاجات من Curtis et al. 1997 كانت نص بس:

1. **حلّال مياه ضحلة:** سرعة لكل خلية جوه المنطقة المبلولة، بتمشي مع ميل سطح الماء (العمق + تضاريس الورق × `slope` − `tilt`)،
   مع احتكاك (`drag`) ولزوجة (`viscosity`) وحمل ذاتي upwind، وخطوات فرعية حسب شرط CFL. الماء والصبغة بيتنقلوا بتدفّقات بين الخلايا،
   فالكمية محفوظة بالتقريب العددي فقط. حافة المنطقة المبلولة حائط. `edge_flow` بيوطّي السطح عند الحافة فالماء والصبغة يروحوا لبرّه (حافة القهوة).
2. **الطبقة الشعرية:** الورق بيشرب الماء لحد سعة كل خلية (من `paper["absorb"]`)، والتشبّع بينتشر من الأرطب للأنشف بعد `sigma`،
   وأي خلية ناشفة تعدّي `delta` بتدخل المنطقة المبلولة. ورق الأرز بيفرش أكتر من الـ hot-press.
3. **إعادة الترطيب والـ blooms:** `rewet()` بينقّط ماء صافي على لون لسه بينشف. الماء بيرفع جزء من الصبغة المترسّبة
   (`desorb`، وأقل للأصباغ الصابغة في `STAINING`، زي حبر السومي)، والجبهة الشعرية بتشيل الصبغة (`bloom`) وتسيبها لما تقف.

![bloom](images/watercolor_bloom.png) ![tilted rice wash](images/watercolor_tilted_rice.png)

## التزجيج والضغط (2026-12-06)

- **التزجيج (`glaze.py`):** كل غسلة ناشفة بتبقى طبقة Kubelka-Munk ليها انعكاس ونفاذية لكل قناة، والطبقات بتتركّب بقاعدة KM
  (مع الانعكاس من تحت لوحده، فالتركيب associative). في البرنامج: `{"op": "glaze"}` بينشّف الغسلة الحالية ويبدأ غسلة جديدة فوقها.
  مثال: `examples/watercolor/glaze.json` (أزرق سيرولين فوق أصفر كادميوم = أخضر).
- **إسقاط الضغط:** `"physics": {"pressure_iters": 40}` بيحل معادلة بواسون جوه المنطقة المبلولة (Gauss-Seidel أحمر/أسود بإرخاء زائد)
  ويشيل تدرّج الضغط من السرعات، فالتباعد بيقل حوالي 100 مرة. اختياري لأنه أبطأ.

![glaze](images/watercolor_glaze.png)

## الأمر

```sh
cd engine
python3 rose.py pen watercolor ../examples/watercolor/bloom.json --out bloom.png --approve-write
```

البرنامج JSON: `width`، `height` (8..1024)، `paper` (`cold_press` / `hot_press` / `rice`)، `seed`، `physics` (أي معامل من
`FlowState`)، و`ops` بالترتيب: `stroke` (نقط، `radius`، `pigment`، `amount`، `water`)، `rewet` (نقط، `radius`، `water`)، `run` (`steps`، المجموع لحد 5000).
الورقة بتنشف في الآخر. الإيصال فيه `sha256` وتقرير الفيزياء (الخطوات، الخطوات الفرعية، الصبغة الكلية). الأمر مابيكتبش فوق ملف موجود.

## في الكود

```python
from living_pen import paper, wetflow
s = wetflow.FlowState(paper.make_paper(160, 160, seed=1))
s.stroke([(80, 80)], 40, "french_ultramarine", 0.6)
s.run(160)
s.rewet([(80, 80)], 12, 1.5)
s.run(1500).dry()
img = s.render()                 # RGB uint8
print(s.report())                # pigment total is unchanged from stroke to dry
```

## الحدود

3 نطاقات RGB بس، قيم K/S من جدول Curtis مش مقيسة، إعادة ترطيب طبقة تحت طبقة مش متعملة، ومفيش GPU.
صورة 200×140 بتاخد حوالي 9 ثواني على CPU واحد.
