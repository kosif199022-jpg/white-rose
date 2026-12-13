#!/usr/bin/env python3
"""Learn Python Quickly (Chris Ford, 2021) — verified code companion.

Lesson: ~/workspace/living-pen-build/teach/scribd/learn-python-quickly-ford.md
Every example below was RUN on Python 3.12.3 and its output verified.
Where the book prints a wrong value, the correct value is asserted here
and the book's claim is shown in a comment marked [BOOK ERROR].
Stdlib only (Pillow is covered as an optional import — skipped if absent).
"""
import json
import keyword
import math
import os
import re
import sys
import tempfile
import threading
import unittest
from pathlib import Path

print("Python:", sys.version.split()[0])

# ---------------------------------------------------------------- 1. Zen
import this  # noqa: F401  (prints the 19 Zen principles)
print("keywords:", len(keyword.kwlist))  # [BOOK ERROR] book says 33; 3.9+ has 35
assert len(keyword.kwlist) == 35
assert "print" not in keyword.kwlist  # [BOOK ERROR] book calls print a keyword

# ------------------------------------------------- 2. Corrected arithmetic
a, b = 42, 33
assert a + b == 75 and a - b == 9 and a * b == 1386
assert a / b == 42 / 33 and abs(a / b - 1.2727272727272727) < 1e-12  # book: 1.272
assert a % b == 9 and a // b == 1 and a ** 2 == 1764
assert 45 + 78 == 123            # [BOOK ERROR] book prints 133
assert 32 + 2.0 == 34.0          # [BOOK ERROR] book prints 64.0
assert 2 + 3 * 4 == 14 and (2 + 3) * 4 == 20  # precedence: () > ** > * > +
print("arithmetic OK:", a + b, a / b, 45 + 78)

# ------------------------------------------------- 3. Strings (corrected)
s = " Python"
assert s[0] == " " and s[1] == "P" and s[-1] == "n"
assert s[2:5] == "yth"           # [BOOK ERROR] book prints 'thon'
assert "Football is a great sport".title() == "Football Is A Great Sport"
assert "Football is a great sport".upper() == "FOOTBALL IS A GREAT SPORT"
# [BOOK ERROR] book invents .Higher() and prints 'FOOTBALL IS A HIGHER SPORT'
assert " Hello world".strip("wo") == " Hello world"  # [BOOK ERROR] book: 'Hell rld'
assert len(" Today is Monday") == 16   # [BOOK ERROR] book prints 13
assert " This month is August".find(" Augu") == 14  # [BOOK ERROR] book: 12
assert " This month is August".find("July") == -1
assert "football is a great game" == "%s is a great game" % "football"
assert "Brazil won FIFA world cup 5 times" == "Brazil won FIFA world cup %d times" % 5
assert " Make  America great again" == "{3} {2} {1} {0}".format(
    "again", "great", " America", " Make")  # [BOOK ERROR] book prints it without spaces
assert f"{'apple':=>10}" == "=====apple"
assert "welcome " * 4 == "welcome welcome welcome welcome "
t = " This is a great"
t += "example"
assert t == " This is a greatexample"  # += adds NO space — book's output adds one
assert " This is a great way to be great".replace("great", "bad") == \
    " This is a bad way to be bad"
assert " Hello world".split("r") == [" Hello wo", "ld"]  # split REMOVES 'r' — book keeps it
assert "-".join(["16", "32", "48", "64"]) == "16-32-48-64"
print("strings OK:", s[2:5], " Hello world".strip("wo"))

# ------------------------------------------------- 4. Casting
x = 32
assert isinstance(float(x), float) and float(x) == 32.0
assert int(32.0) == 32 and int(3.14) == 3 and str(32) == "32"
assert float("32") == 32.0
try:
    int("42x")
    raise AssertionError("should have raised")
except ValueError:
    pass
print("casting OK")

# ------------------------------------------------- 5. Lists / tuples / dicts (corrected)
countries = ["USA", "China", "Russia", "Japan", "South Korea"]
assert countries[0:2] == ["USA", "China"]      # [BOOK ERROR] book prints 3 items
assert countries[2:3] == ["Russia"]            # [BOOK ERROR] book prints 2 items
assert countries[:1] == ["USA"]                # [BOOK ERROR] book prints 2 items
assert countries[2:] == ["Russia", "Japan", "South Korea"]
assert countries[:] == countries and len(countries) == 5
assert [4, 5, 6] + [5, 6, 7] == [4, 5, 6, 5, 6, 7]
assert [4, 5, 6] * 3 == [4, 5, 6, 4, 5, 6, 4, 5, 6]
assert sorted([3, 5, 1, 9, 4]) == [1, 3, 4, 5, 9]  # [BOOK ERROR] book: [1,3,45,9]
assert sorted((3, 34, 43, 2, 12, 56, 67)) == [2, 3, 12, 34, 43, 56, 67]  # a LIST
names = ["USA", "China", "Russia", "Japan", "South Korea"]
names.append("Canada")
assert names[-1] == "Canada"
names.insert(3, "Canada")
assert names[3] == "Canada"
names.remove("Japan")
assert "Japan" not in names
assert names.index("Russia") == 2
del names[0]
assert "China" in names and "Mexico" not in names
first, second, third = ["USA", "China", "Russia"][:3]
assert (first, second, third) == ("USA", "China", "Russia")

sports = ("football", "baseball", "cricket")
assert sports[1] == "baseball"
assert (21, 221, 22112, 32) + ("element", "addition") == \
    (21, 221, 22112, 32, "element", "addition")
assert (21, 221, 22112, 32, 64)[2:4] == (22112, 32)  # [BOOK ERROR] book adds 64
try:
    sports[0] = "x"  # type: ignore[index]
    raise AssertionError("tuples are immutable")
except TypeError:
    pass

movies = {"American Pie": 7, "Schindlers list": 10,
          "Shawshank redemption": 9, "Avatar": 8}
assert max(movies, key=movies.get) == "Schindlers list"
assert min(movies, key=movies.get) == "American Pie"
assert sorted(movies) == ["American Pie", "Avatar", "Schindlers list",
                          "Shawshank redemption"]  # keys only, NOT a dict
print("collections OK:", countries[0:2], max(movies, key=movies.get))

# ------------------------------------------------- 6. Input/output (simulated, no tty)
def greet(age_text: str) -> bool:
    """input() always returns str — convert before comparing (book ch. 6)."""
    age = int(age_text)
    return age >= 18

assert greet("25") is True and greet("17") is False and greet("32") is True
assert "So you are from France!" == "So you are from " + "France" + "!"
assert "a\nb".splitlines() == ["a", "b"]
print("this is a great line", end=" great\n")
print("This is", "Great", sep="-")

# ------------------------------------------------- 7. Control flow + exceptions
def classify(n: int) -> str:
    if n > 0:
        return "positive"
    elif n == 0:
        return "zero"
    return "negative"

assert classify(64) == "positive" and classify(0) == "zero" and classify(-3) == "negative"
assert sum([2, 4, 6, 8, 10]) == 30
assert sum(range(1, 11)) == 55  # book's while-loop sum example, corrected

def divide(value: float) -> float | None:
    try:
        return 64 / value
    except ZeroDivisionError:
        print("A number cannot be divided by zero")
        return None

assert divide(4) == 16.0 and divide(0) is None and divide(16) == 4.0

def reverse_int(value: int) -> int:  # book ch. 7 sample exercise, fixed
    result = 0
    while value > 0:
        result = result * 10 + value % 10
        value //= 10
    return result

assert reverse_int(453) == 354

def evens(numbers):  # book ch. 5 sample exercise: it loops over `list1`, undefined
    return [n for n in numbers if n % 2 == 0]

assert evens([22, 32, 11, 53, 98]) == [22, 32, 98]
print("control flow OK:", classify(64), reverse_int(453), evens([22, 32, 11, 53, 98]))

# ------------------------------------------------- 8. Functions, scope, modules
def welcome(name: str = "friend") -> str:
    """Greet by name; default keeps the call working with no argument."""
    return f"Hi, {name.title()}! We give you a warm welcome to our software"

assert welcome("tom").startswith("Hi, Tom!")
assert welcome().startswith("Hi, Friend!")

def sports(country: str, number: int = 5) -> str:
    # [BOOK ERROR] book concatenates str + int (TypeError); convert explicitly.
    return country + " has won FIFA " + str(number) + " times"

assert sports("Brazil") == "Brazil has won FIFA 5 times"
assert sports("Argentina", 4) == "Argentina has won FIFA 4 times"
assert sports(number=4, country="France") == "France has won FIFA 4 times"

BRINJAL = "global"

def read_global() -> str:
    return BRINJAL  # functions READ globals freely

def shadow() -> str:
    brinjal = "local"  # same name, separate local — no conflict
    return brinjal

assert read_global() == "global" and shadow() == "local" and BRINJAL == "global"

_counter = {"n": 0}

def bump() -> None:
    global _counter
    _counter["n"] += 1

bump()
assert _counter["n"] == 1
assert math.pi > 3.14 and abs(math.pi - 3.141592653589793) < 1e-15
assert abs(-67) == 67 and round(12.3) == 12 and round(12.6) == 13
assert max(4, 8, 87) == 87 and sum((6, 8, 45, 34, 23)) == 116
print("functions OK:", welcome("grace"), sports("Brazil"))

# ------------------------------------------------- 9. Classes, inheritance, __str__/__repr__
class Cat:
    """A cat breed record. __init__ is NOT mandatory (book claims it is)."""
    species = "Felis catus"  # class variable: shared by every Cat

    def __init__(self, breed: str, age: int):
        self.breed = breed      # instance variables: per-object
        self.age = age

    def meow(self) -> str:
        return f"{self.breed} cats meow loudly"

    def __str__(self) -> str:
        return f"{self.breed} cat, {self.age} years old"

    def __repr__(self) -> str:
        return f"Cat({self.breed!r}, {self.age!r})"

class Kitten(Cat):  # inheritance: child reuses parent, overrides meow
    def meow(self) -> str:
        return f"{self.breed} kitten mews softly"

    @classmethod
    def from_age(cls, breed: str, age: int) -> "Kitten":
        return cls(breed, age)

    @staticmethod
    def is_kitten(age: int) -> bool:
        return age < 1

whiskers = Cat("Siamese", 3)
assert whiskers.meow() == "Siamese cats meow loudly"
assert str(whiskers) == "Siamese cat, 3 years old"
assert repr(whiskers) == "Cat('Siamese', 3)"
assert Cat.species == "Felis catus" and whiskers.species == "Felis catus"
assert Kitten.from_age("Persian", 0).meow() == "Persian kitten mews softly"
assert Kitten.is_kitten(0) is True and Kitten.is_kitten(3) is False

class Shape:  # book ch. 10 shapes example, rebuilt correctly (Heron, not square!)
    def __init__(self, sides):
        self.sides = list(sides)

class Triangle(Shape):
    def area(self) -> float:
        a, b, c = self.sides
        s = (a + b + c) / 2
        return math.sqrt(s * (s - a) * (s - b) * (s - c))

assert abs(Triangle([3, 4, 5]).area() - 6.0) < 1e-9
print("classes OK:", whiskers, Triangle([3, 4, 5]).area())

# ------------------------------------------------- 10. Files (temp dir, always closed)
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "example.txt"
    p.write_text("This is about working in the write mode\n", encoding="utf-8")
    with p.open("a", encoding="utf-8") as f:
        f.write("We are now appending new content to the file\n")
    text = p.read_text(encoding="utf-8")
    assert "working in the write mode" in text and "appending" in text
    lines = p.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert Path(tmp).exists()
    print("files OK:", lines)

# ------------------------------------------------- 11. Advanced: recursion, lambda, dicts
def factorial(n: int) -> int:  # book's factorial stops at 1 — 0! must be 1
    if n <= 1:
        return 1
    return n * factorial(n - 1)

assert factorial(4) == 24 and factorial(0) == 1 and factorial(5) == 120
double = lambda result: result * 2  # noqa: E731 — one expression only
assert double(5) == 10
assert sorted(movies.items(), key=lambda kv: kv[1])[-1][0] == "Schindlers list"

def count_case(s: str) -> dict:  # book ch. 8 sample exercise, fixed
    d = {"Upper": 0, "Lower": 0}
    for c in s:
        if c.isupper():
            d["Upper"] += 1
        elif c.islower():
            d["Lower"] += 1
    return d

assert count_case("This is great") == {"Upper": 1, "Lower": 10}

class Power:  # book ch. 8 pow exercise: claimed pow(2,-3) == -8. It is 0.125.
    @staticmethod
    def pow(x, n):
        if n == 0:
            return 1
        if n < 0:
            return 1 / Power.pow(x, -n)
        if n % 2 == 0:
            half = Power.pow(x, n // 2)
            return half * half
        return x * Power.pow(x, n - 1)

assert Power.pow(2, 10) == 1024 and Power.pow(2, -3) == 0.125 and Power.pow(5, 0) == 1
print("advanced OK:", factorial(4), Power.pow(2, -3))

# ------------------------------------------------- 12. Regex, JSON, sys, iterators/generators
m = re.search(r"example", "This is an example")
assert m and m.group(0) == "example"
assert re.findall(r"\d+", "age 25 and 32") == ["25", "32"]
data = {"title": "Learn Python Quickly", "author": "Chris Ford", "year": 2021}
blob = json.dumps(data)
assert json.loads(blob) == data
assert "json" in sys.modules and isinstance(sys.path, list)
it = iter(["x", "y", "z"])
assert [next(it), next(it), next(it)] == ["x", "y", "z"]

def countdown(n):
    while n > 0:
        yield n
        n -= 1

assert list(countdown(3)) == [3, 2, 1]
print("regex/json/iterators OK:", m.group(0), list(countdown(3)))

# ------------------------------------------------- 13. Threading (daemon corrected)
# [BOOK ERROR] book says daemon threads "will not exit" — backwards:
# daemon threads are ABANDONED when the main program ends; non-daemon
# threads keep the program alive until they finish.
done = []

def worker():
    done.append("worked")

t = threading.Thread(target=worker, daemon=True)
t.start()
t.join()
assert done == ["worked"] and not t.is_alive()
print("threading OK")

# ------------------------------------------------- 14. Pillow (optional — stdlib lesson, no hard dependency)
try:
    from PIL import Image  # type: ignore
    img = Image.new("RGB", (4, 3), color=(232, 342 % 256, 212))
    assert img.size == (4, 3)
    print("pillow OK (installed):", img.size, img.mode)
except ImportError:
    print("pillow not installed in this environment — skipped (book: pip install pillow)")

# ------------------------------------------------- 15. Unit testing (book ch. 12)
class TestFordLesson(unittest.TestCase):
    def test_evens(self):
        self.assertEqual(evens([22, 32, 11, 53, 98]), [22, 32, 98])

    def test_reverse(self):
        self.assertEqual(reverse_int(453), 354)

    def test_factorial(self):
        self.assertEqual(factorial(5), 120)

    def test_pow(self):
        self.assertEqual(Power.pow(2, -3), 0.125)

    def test_triangle(self):
        self.assertAlmostEqual(Triangle([3, 4, 5]).area(), 6.0)

if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestFordLesson)
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    assert result.wasSuccessful()
    print("ALL VERIFIED — learn_python_quickly_ford.py passed")
