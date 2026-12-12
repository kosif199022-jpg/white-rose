# فحص تداخل طبقتين بعد إسقاط الكاميرا

صدّر كل عنصر لوحده إلى تسلسل PNG من نوع RGBA، بنفس مقاس الكادر والكاميرا والتوقيت، دون خلفية أو ظلال أو مؤثرات. سمِّ الإطارات مثل `frame_000000.png` ورتّبها في مجلدين منفصلين. يقبل الفحص نطاقًا يبدأ برقم آخر بشرط أن يكون متصلًا ومتطابقًا في المجلدين.

```sh
python -m white_rose.silhouette_audit dragon_masks bear_masks --threshold 160
```

يقيس الحد المشترك في قناعَي الشفافية بالبكسل، لا مجرد تداخل مستطيلي الإحاطة. يسجل لكل تجاوز رقمه وعدد بكسلاته وأصغر صندوق يحيطه، مع تجميع الإطارات المتتابعة. إحداثيات الصندوق تبدأ من يسار الكادر العلوي، وحداه الأخيران غير مشمولين. قيمة `--allowed-overlap` اختيارية للتلامس المقصود. الخرج JSON؛ رمز ٠ للفحص الواضح، ١ للتداخل أو غياب أي إطار يظهر فيه العنصران معًا، و٢ للمدخل غير الصالح.

هذا فحص في مستوى الصورة وليس إثبات اصطدام مجسّمين. قد يتداخل عنصران على الشاشة وهما على عمقين مختلفين، وقد تغيب ملامسة حدثت بين إطارين. افحص المقاطع التي يُفترض أن تبقى فيها الشخصيات منفصلة، وراجع مشاهد الحجب المقصود بعينك. لمساحات الحركة ثلاثية الأبعاد راجع أيضًا [فحص الحيّز في Blender](FRAME-CLEARANCE.md).

استلهام سير العمل من [First Rain](https://joodframe.com/en/blog/first-rain-code-short) عند تثبيت خطة المهارة [7400701](https://github.com/drkhaledalrefay-coder/code-animation-film-skill/tree/74007016051542dd0c6ce48a13b9ca82af51bf41). هذه أداة مستقلة لا تستورد ملفات المصدر ولا تفحص فيديو مسطّحًا بحد ذاته.

When both subjects should remain visible through a specific shot or action beat,
pass its inclusive frame IDs, for example `--require-visible 60 68`. Repeat the
option to cover separate beats without requiring either subject to be visible
during an insert. A frame in a required range fails if either mask has no
pixel at the selected alpha threshold. The JSON report lists missing
visibility separately from actual overlap. Checking projected masks does not
measure 3D visibility, off-camera geometry, or visibility behind other layers.
