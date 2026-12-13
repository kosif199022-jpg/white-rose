# python_hasoub_arabic.py
# كود مصاحب لدرس «البرمجة بلغة بايثون» — ليزا تاغليفيري، ترجمة أكاديمية حسوب
# كود أصلي كتبناه نحن لإثبات مفاهيم الكتاب (الفصول 13–22): القواميس، الشرطيات،
# الحلقات، الدوال، الوحدات، الأصناف، الوراثة، التعددية الشكلية، التنقيح، بايثون 2 ضد 3.
# يُنفَّذ هكذا:  python3 python_hasoub_arabic.py
# كل الاختبارات تأكيدات (assert)؛ إن نجح التشغيل بلا خطأ فكل شيء صحيح.

import logging
import math
import random

# ---------------------------------------------------------------- الفصل 13: القواميس
sammy = {"username": "sammy-shark", "online": True, "followers": 987}

assert sammy["username"] == "sammy-shark"
assert sammy.get("points") is None  # مفتاح غير موجود -> None بلا خطأ

# keys() / values() / items() تعيد عروضًا تكرارية
assert set(sammy.keys()) == {"username", "online", "followers"}
assert 987 in sammy.values()
assert ("followers", 987) in sammy.items()

# مفاتيح مشتركة بين قاموسين عبر تقاطع المجموعات
jesse = {"username": "JOctopus", "online": False, "points": 723}
assert set(sammy.keys()) & set(jesse.keys()) == {"username", "online"}

# إضافة وتغيير: dict[key] = value و update()
sammy["followers"] = 1000
assert sammy["followers"] == 1000
jesse.update({"followers": 481})
assert jesse["followers"] == 481

# حذف: del و clear() و del الكامل
del jesse["points"]
assert "points" not in jesse
tmp = {"a": 1}
tmp.clear()
assert tmp == {}

# التكرار على القاموس يمر على المفاتيح؛ items() تعطي الأزواج
profile_lines = [f"{k}: {v}" for k, v in sorted(sammy.items())]
assert profile_lines[0] == "followers: 1000"

# ---------------------------------------------------------------- الفصل 14: الشرطيات
def grade_letter(grade):
    """تعليمة elif المتسلسلة من الكتاب: 90=A، 80=B+، 70=B، 65=B-، وإلا F."""
    if grade >= 90:
        return "A"
    elif grade >= 80:
        return "B+"
    elif grade >= 70:
        return "B"
    elif grade >= 65:
        return "B-"
    else:
        return "F"

assert grade_letter(92) == "A"
assert grade_letter(85) == "B+"
assert grade_letter(70) == "B"
assert grade_letter(67) == "B-"
assert grade_letter(60) == "F"

def pass_or_fail(grade):
    # تعليمة if متشعبة: نتحقق أولًا من النجاح ثم من العلامة التفصيلية
    if grade >= 65:
        if grade > 96:
            return "A+"
        elif grade > 93:
            return "A"
        elif grade >= 90:
            return "A-"
        return "pass"
    else:
        return "fail"

assert pass_or_fail(97) == "A+"
assert pass_or_fail(95) == "A"
assert pass_or_fail(90) == "A-"
assert pass_or_fail(70) == "pass"
assert pass_or_fail(60) == "fail"

# المعاملات المنطقية مع الشرطيات
assert (grade_letter(88) == "B+") and (grade_letter(88) != "A")
assert (grade_letter(50) == "F") or (grade_letter(99) == "A")

# ---------------------------------------------------------------- الفصل 15: الحلقات
def guess_game(secret, guesses, limit=5):
    """لعبة تخمين الأرقام من الكتاب: حلقة while بعدّاد و break عند الإصابة."""
    tries = 0
    for guess in guesses:
        if tries >= limit:
            break
        tries += 1
        if guess < secret:
            hint = "too low"
        elif guess > secret:
            hint = "too high"
        else:
            return True, tries, "correct"
        _ = hint  # التلميح يُطبع في برنامج الكتاب؛ هنا نكتفي بتسجيله
    return False, tries, "not guessed"

assert guess_game(12, [18, 5, 12]) == (True, 3, "correct")
assert guess_game(12, [1, 2, 3, 4, 5, 6])[0] is False

# حلقة for مع range(start, stop, step) — النهاية مستثناة دائمًا
assert list(range(6)) == [0, 1, 2, 3, 4, 5]
assert list(range(20, 25)) == [20, 21, 22, 23, 24]
assert list(range(0, 15, 3)) == [0, 3, 6, 9, 12]
assert list(range(100, 0, -10)) == [100, 90, 80, 70, 60, 50, 40, 30, 20, 10]

# for على قائمة وسلسلة نصية وقاموس
sharks = ["hammerhead", "great white", "dogfish"]
assert [s.upper() for s in sharks] == ["HAMMERHEAD", "GREAT WHITE", "DOGFISH"]
assert list("Sammy") == ["S", "a", "m", "m", "y"]

# حلقات for متشعبة: قائمة من قوائم
list_of_lists = [["hammerhead", "great white"], [0, 1, 2], [9.9, 8.8]]
flat = [item for sub in list_of_lists for item in sub]
assert flat == ["hammerhead", "great white", 0, 1, 2, 9.9, 8.8]

# break / continue / pass داخل حلقة واحدة
def loop_control():
    out_break, out_continue, out_pass = [], [], []
    for number in range(1, 11):
        if number == 5:
            break
        out_break.append(number)
    for number in range(1, 11):
        if number == 5:
            continue
        out_continue.append(number)
    for number in range(1, 11):
        if number == 5:
            pass  # تتجاهل الشرط وتكمل كأن شيئًا لم يكن
        out_pass.append(number)
    return out_break, out_continue, out_pass

b, c, p = loop_control()
assert b == [1, 2, 3, 4]
assert c == [1, 2, 3, 4, 6, 7, 8, 9, 10]
assert p == list(range(1, 11))

# ---------------------------------------------------------------- الفصل 16: الدوال
def hello():
    return "مرحبا بالعالم!"

assert hello() == "مرحبا بالعالم!"

def add_numbers(x, y, z):
    """المعاملات موضعية؛ return تعيد صفًا (tuple) عند تعدد القيم."""
    a, b, c = x + y, x + z, y + z
    return a, b, c

assert add_numbers(1, 2, 3) == (3, 4, 5)

def profile_info(username, followers=1):
    """وسائط مسماة + قيمة افتراضية للمعامل."""
    return f"Username: {username}\nFollowers: {followers}"

assert profile_info("sammyshark", 945).endswith("945")
assert profile_info("JOctopus").endswith("1")
assert profile_info(followers=820, username="cameron-catfish").startswith("Username: cameron-catfish")

def square(x):
    y = x ** 2
    return y

assert square(3) == 9

def no_return():
    x = 5  # بلا return -> تعيد None

assert no_return() is None

def multiply(*args):
    """*args: عدد متغير من الوسائط غير المسماة في صف."""
    z = 1
    for num in args:
        z *= num
    return z

assert multiply(4, 5) == 20
assert multiply(2, 3, 4) == 24
assert multiply(3, 5, 10, 6) == 900

def print_kwargs(**kwargs):
    """**kwargs: عدد متغير من الوسائط المسماة في قاموس."""
    return dict(kwargs)

assert print_kwargs(kwargs_1="Shark", kwargs_2=4.5, kwargs_3=True) == {
    "kwargs_1": "Shark", "kwargs_2": 4.5, "kwargs_3": True}

def example_order(arg_1, arg_2, *args, kw_1="shark", **kwargs):
    """ترتيب الوسائط الصحيح: عادية، *args، مسماة، **kwargs."""
    return arg_1, arg_2, args, kw_1, kwargs

assert example_order(1, 2, 3, 4, kw_1="blobfish", extra="x") == (
    1, 2, (3, 4), "blobfish", {"extra": "x"})

# فكّ الحزم عند الاستدعاء: * للقوائم والصفوف، ** للقواميس
def some_args(arg_1, arg_2, arg_3):
    return arg_1, arg_2, arg_3

assert some_args(*("Sammy", "Casey", "Alex")) == ("Sammy", "Casey", "Alex")
assert some_args(1, *[2, 3]) == (1, 2, 3)
assert some_args(**{"arg_1": "Val", "arg_2": "Harper", "arg_3": "Remy"}) == (
    "Val", "Harper", "Remy")

# main() والحارس __name__ == "__main__" — النطاق العام مقابل المحلي
GLOBAL_NAME = "sammy"

def main():
    local_name = "local"
    assert GLOBAL_NAME == "sammy"
    assert local_name == "local"
    return "main ran"

assert main() == "main ran"
assert __name__ in ("__main__", "python_hasoub_arabic")

# ---------------------------------------------------------------- الفصل 17: الوحدات
# الوحدة math من المكتبة القياسية؛ random لتوليد أعداد عشوائية
assert math.pi == 3.141592653589793
assert math.sqrt(16) == 4.0
random.seed(42)
draw = random.randint(1, 25)
assert 1 <= draw <= 25

# استيراد عنصر محدد باسم مباشر (from ... import) واسم مستعار (as)
from math import pi as PI_ALIAS
from random import randint as draw_number

assert PI_ALIAS == math.pi
assert 1 <= draw_number(1, 25) <= 25

# الوحدة هي ملف .py؛ هذا الملف نفسه وحدة: دواله وأصنافه قابلة للاستيراد
assert callable(hello) and callable(add_numbers)

# ---------------------------------------------------------------- الفصل 18: الأصناف والكائنات
class Shark:
    """الصنف نموذج؛ الكائن نسخة منه. متغير الصنف مشترك، ومتغير النسخة خاص."""
    animal_type = "fish"      # متغير صنف
    location = "ocean"        # متغير صنف

    def __init__(self, name, age):
        self.name = name      # متغير نسخة
        self.age = age         # متغير نسخة

    def swim(self):
        return f"{self.name} is swimming."

    def be_awesome(self):
        return f"{self.name} is being awesome."

sammy_shark = Shark("Sammy", 5)
stevie = Shark("Stevie", 8)
assert sammy_shark.swim() == "Sammy is swimming."
assert stevie.be_awesome() == "Stevie is being awesome."
assert sammy_shark.animal_type == stevie.animal_type == "fish"
assert sammy_shark.name != stevie.name and sammy_shark.age != stevie.age
# self يُمرَّر تلقائيًا؛ لا نمرره نحن عند الاستدعاء

# ---------------------------------------------------------------- الفصل 19: الوراثة
class Fish:
    def __init__(self, first_name, last_name="Fish", skeleton="bone", eyelids=False):
        self.first_name = first_name
        self.last_name = last_name
        self.skeleton = skeleton
        self.eyelids = eyelids

    def swim(self):
        return "The fish is swimming."

    def swim_backwards(self):
        return "The fish can swim backwards."

class Trout(Fish):
    pass  # يرث كل شيء من Fish بلا إضافة

class Clownfish(Fish):
    def live_with_anemone(self):
        return "The clownfish is coexisting with sea anemone."

class SharkFish(Fish):
    """إعادة تعريف (override) للباني وتابع swim_backwards."""
    def __init__(self, first_name, last_name="Shark",
                 skeleton="cartilage", eyelids=True):
        self.first_name = first_name
        self.last_name = last_name
        self.skeleton = skeleton
        self.eyelids = eyelids

    def swim_backwards(self):
        return "The shark cannot swim backwards, but can sink backwards."

class TroutWithSuper(Fish):
    """super() يستدعي باني الصنف الأساسي بعد إضافة خاصية فرعية."""
    def __init__(self, first_name="Terry", water="freshwater"):
        self.water = water
        super().__init__(first_name)

terry = Trout("Terry")
assert terry.first_name == "Terry" and terry.last_name == "Fish"
assert terry.skeleton == "bone" and terry.eyelids is False
assert terry.swim() == "The fish is swimming."
assert terry.swim_backwards() == "The fish can swim backwards."

casey = Clownfish("Casey")
assert casey.live_with_anemone() == "The clownfish is coexisting with sea anemone."
try:
    terry.live_with_anemone()
    raise AssertionError("Trout must not have live_with_anemone")
except AttributeError:
    pass  # التابع خاص بالصنف الفرعي Clownfish فقط

sammy_fish = SharkFish("Sammy")
assert sammy_fish.last_name == "Shark"
assert sammy_fish.skeleton == "cartilage" and sammy_fish.eyelids is True
assert sammy_fish.swim() == "The fish is swimming."  # موروث بلا تغيير
assert sammy_fish.swim_backwards().startswith("The shark cannot")

terry2 = TroutWithSuper()
assert terry2.first_name == "Terry" and terry2.last_name == "Fish"
assert terry2.water == "freshwater" and terry2.eyelids is False

# وراثة متعددة: صنف يرث من صنفين؛ عند تعارض التابع يُستخدم الأول في القائمة
class Coral:
    def community(self):
        return "Coral lives in a community."

class Anemone:
    def protect_clownfish(self):
        return "The anemone is protecting the clownfish."

class CoralReef(Coral, Anemone):
    pass

reef = CoralReef()
assert reef.community() == "Coral lives in a community."
assert reef.protect_clownfish() == "The anemone is protecting the clownfish."
assert isinstance(reef, Coral) and isinstance(reef, Anemone)

# ---------------------------------------------------------------- الفصل 20: التعددية الشكلية
class PolyShark:
    def swim(self):
        return "القرش يسبح."
    def swim_backwards(self):
        return "لا يمكن للقرش أن يسبح إلى الوراء، لكن يمكنه أن يغوص إلى الوراء."
    def skeleton(self):
        return "هيكل القرش مصنوع من الغضروف."

class PolyClownfish:
    def swim(self):
        return "سمكة المهرج تسبح."
    def swim_backwards(self):
        return "يمكن لسمكة المهرج أن تسبح إلى الخلف."
    def skeleton(self):
        return "هيكل سمكة المهرج مصنوع من العظام."

# نفس الواجهة، سلوك مختلف لكل صنف — دون أن نهتم بنوع الكائن (Duck Typing)
def in_the_pacific(fish):
    return fish.swim()

poly_sammy = PolyShark()
poly_casey = PolyClownfish()
assert in_the_pacific(poly_sammy) == "القرش يسبح."
assert in_the_pacific(poly_casey) == "سمكة المهرج تسبح."
assert [f.swim() for f in (poly_sammy, poly_casey)] == [
    "القرش يسبح.", "سمكة المهرج تسبح."]
assert poly_sammy.skeleton() != poly_casey.skeleton()

# ---------------------------------------------------------------- الفصل 21: التنقيح (pdb / code / logging)
# logging بدل print للتنقيح: مستويات، وملف، وطابع زمني
logging.basicConfig(level=logging.DEBUG,
                    format="%(levelname)s:%(name)s:%(message)s")
log = logging.getLogger("hasoub_lesson")
log.debug("Pizza created: artichoke ($15)")
log.info("Made 1 artichoke pizza(s)")
log.warning("Account balance below 0")
# مستويات logging: DEBUG=10, INFO=20, WARNING=30, ERROR=40, CRITICAL=50
assert logging.DEBUG == 10 and logging.INFO == 20
assert logging.WARNING == 30 and logging.ERROR == 40
assert logging.CRITICAL == 50
assert logging.getLogger("hasoub_lesson").getEffectiveLevel() == logging.DEBUG

# تسجيل إلى ملف: basicConfig(filename=...) يجمع السجل عبر التشغيلات
import os
log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "python_hasoub_arabic.log")
file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
file_handler.setFormatter(logging.Formatter(
    "%(asctime)s:%(levelname)s:%(message)s"))
file_log = logging.getLogger("hasoub_file")
file_log.addHandler(file_handler)
file_log.setLevel(logging.DEBUG)
file_log.debug("Pizza created: Sicilian ($18)")
file_handler.close()
with open(log_path, encoding="utf-8") as fh:
    content = fh.read()
assert "Pizza created: Sicilian ($18)" in content
assert "DEBUG" in content
os.remove(log_path)

# ---------------------------------------------------------------- الفصل 22: بايثون 2 ضد بايثون 3
# في بايثون 3: print دالة، / قسمة حقيقية، // قسمة تقريبية، يونيكود افتراضي
assert 5 / 2 == 2.5
assert 5 // 2 == 2
assert 5.0 / 2.0 == 2.5
# في بايثون 2 كان 5 / 2 == 2 (قسمة صحيحة) — وهذا أكبر فخ عند الترحيل
assert "مرحبا بالعالم!" == "مرحبا بالعالم!"  # يونيكود افتراضي في بايثون 3
# exec و raise و except صارت دوال/صياغة بأقواس في بايثون 3
namespace = {}
exec("result = 355 / 113", namespace)
assert abs(namespace["result"] - 3.1415929203539825) < 1e-12
# تنسيق السلاسل: % قديم، .format() و f-string حديث
i, s = 355, "pi"
assert "%d %s" % (i, s) == "355 pi"
assert "{} {}".format(i, s) == "355 pi"
assert f"{i} {s}" == "355 pi"
assert "{:d}/{:d}={:f}".format(355, 113, 355 / 113).startswith("355/113=3.141593")
# الأصناف في بايثون 3 لا تحتاج (object)؛ والـ metaclass كلمة مفتاحية
class MyClass:
    pass
assert MyClass.__bases__ == (object,)
# repr() بدل علامة الاقتباس المائلة `` في بايثون 2
assert repr(355 / 113).startswith("3.1415929203539825")

# ---------------------------------------------------------------- خاتمة التشغيل
print("OK: dicts, conditionals, loops, functions, modules, classes, "
      "inheritance, polymorphism, logging, py2-vs-py3 — all assertions passed.")
