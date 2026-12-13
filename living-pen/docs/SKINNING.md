# تحريك الرسمة بهيكل عظمي | Skeleton skinning

`engine/living_pen/skin.py` بيحرّك أي رسمة من هيكل عظمي ثنائي الأبعاد:

1. **شبكة** مثلثات على البكسلات المرسومة (`animate.grid_mesh`).
2. **أوزان «حرارة العظام»** (Baran & Popović 2007، Pinocchio) في 2D: لكل عظمة حل `(L + H) w = H p` على الشبكة،
   فالأوزان ناعمة، موجبة، ومجموعها 1. العضمة البعيدة تقريبًا مالهاش تأثير (أقل من 0.01 في الاختبار). شرط الرؤية بتاع Pinocchio مش متعمل.
3. **حركية أمامية:** كل عظمة بتلف بزاويتها حوالين رأسها بعد ما أبوها اتحرك، والجذر ممكن يتنقل.
4. **LBS** (مزج خطي)، وبعده تحسين اختياري (`refine`) بحلّال **Igarashi 2005**: النقط اللي تابعة لعظمة واحدة بتفضل مكانها،
   والباقي بيتحل بحيث المثلثات تفضل جامدة، فالمفاصل بتلين أقل.

![pose](images/skin_arm_pose.png)

## الأمر

```sh
cd engine
python3 rose.py pen skin ../examples/skin/arm_pose.json --out arm.png --approve-write
```

الـ JSON: `image` (مسار محلي نسبةً لملف الـ JSON)، `bones` (كل عظمة: `name`، `parent`، `head`، `tail` بالبكسل، الأب قبل الابن)،
`pose` (زاوية بالراديان لكل عظمة، الموجب مع عقارب الساعة على الشاشة)، `root_offset`، `step` (3..64)، `refine`، `pad` (هامش شفاف للأطراف اللي بتطلع برّه).
الإيصال فيه عدد النقط والمثلثات ومقياس الجمود (`rigidity`، 0 = جامد تمامًا).

## في الكود

```python
from living_pen import animate, skin
V, T = animate.grid_mesh(W, H, 8, mask)
sk = skin.Skin(V, T, bones)
Q = sk.deform({"fore": -0.8}, refine=True)
frame = animate.warp(image, V, T, Q)
```

`animate.Igarashi(V, T, handles).solve(targets)` متاح لوحده كمان: خطوتين خطيتين متحسبين مرة واحدة، من غير تكرار زي ARAP.
