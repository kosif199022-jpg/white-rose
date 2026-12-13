"""100_page_python_intro.py — verified examples for the fast-reference lesson.

Source (rephrased in our own words, no verbatim copying):
  Introductory Guide to Python Programming (100 Page Python Intro), v1.2,
  Sundeep Agarwal — CC BY-NC-SA 4.0, code under MIT.
  Scribd: https://www.scribd.com/document/687109801/100-page-python-intro

Run: python3 100_page_python_intro.py
All checks are asserts; a clean run prints the demo outputs and "ALL CHECKS PASSED".
"""

import copy
import glob
import math
import random
import re
import string
import subprocess
import sys
import tempfile
from pathlib import Path

CHECKS = 0


def check(cond, label):
    global CHECKS
    CHECKS += 1
    assert cond, label
    return cond


# --- Example 1: numbers, bases, float error (Rules 5-7) ---
print("== numbers ==")
check(32 ** 42 == 1645504557321206042154969182557350504982735865633579863348609024,
      "32**42")
check(5 // 3 == 1 and 5 % 3 == 2 and -5 % 3 == 1 and 5 % -3 == -1, "div/mod signs")
check(0b1000_1111 == 143 and 0o10 == 8 and 0x10 == 16, "bases")
check(1_000_000_000 == 10 ** 9, "underscores")
check(3.14 + 2 != 5.14, "float is approximate")  # 5.140000000000001
print("3.14 + 2 =", 3.14 + 2)
print("0.1 + 0.2 =", 0.1 + 0.2)

# --- Example 2: strings, f-strings, hex input conversion (Rules 8-11) ---
print("== strings ==")
check(r"C:\Documents\blog\monsoon_trip.txt".count("\\") == 3, "raw string")
fruit = "apple"
check(f"{fruit:=>10}" == "=====apple" and f"{fruit:^10}" == "  apple   ",
      "f-string alignment")
num1, num2 = 42, 7
check(f"{num1 + num2 = }" == "num1 + num2 = 49", "f-string = debug")
appx_pi = 22 / 7
check(f"{appx_pi:.5f}" == "3.14286" and f"{appx_pi:.3f}" == "3.143",
      "f-string float specs")
hex_text = "1f"  # book exercise: hex input, add 5, show in hex
check(int(hex_text, 16) + 5 == 36 and format(int(hex_text, 16) + 5, "x") == "24",
      "hex input exercise")
check(type("42") is str and int("42") == 42 and float("45.24e22") == 4.524e23,
      "type conversion")
print("f-string demo:", f"{fruit:=>10}", "|", f"{num1 + num2 = }")

# --- Example 3: functions, print sep/end, docstrings, None (Rules 12-15) ---
print("== functions ==")


def greeting(ip, style="-", spacing=10):
    """Print ip centred between lines of `style` characters."""
    op_length = spacing + len(ip)
    styled_line = style * op_length
    print(styled_line)
    print(f"{ip:^{op_length}}")
    print(styled_line)


greeting("hi")
greeting("hello", style="=")


def num_square(n):
    """Return the square of a number."""
    return n * n


check(num_square(5) == 25 and num_square(3.14) == 9.8596, "num_square")
check(print("hi") is None, "print returns None")
check(num_square.__doc__ == "Return the square of a number.", "docstring")
print("print sep/end demo:", end="")
print("hi", 5, sep=":", end="----\n")

# --- Example 4: control flow — FizzBuzz, nested braces, chaining (Rules 16-21) ---
print("== control flow ==")


def fizzbuzz(n):
    out = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            out.append("FizzBuzz")
        elif i % 3 == 0:
            out.append("Fizz")
        elif i % 5 == 0:
            out.append("Buzz")
        else:
            out.append(str(i))
    return out


fb = fizzbuzz(15)
check(fb[2] == "Fizz" and fb[4] == "Buzz" and fb[14] == "FizzBuzz", "fizzbuzz")


def max_nested_braces(expr):
    """Max nesting depth of {}; -1 if unbalanced or wrongly ordered."""
    max_count = count = 0
    for char in expr:
        if char == "{":
            count += 1
            if count > max_count:
                max_count = count
        elif char == "}":
            if count == 0:
                return -1
            count -= 1
    if count != 0:
        return -1
    return max_count


check(max_nested_braces("a*b") == 0, "braces 0")
check(max_nested_braces("{{a+2}*{{b+{c*d}}+e*d}}") == 4, "braces 4")
check(max_nested_braces("{a}*b{") == -1, "braces unbalanced")
check(max_nested_braces("}a+b{") == -1, "braces wrong order")
check(max_nested_braces("{{a+2}*{b+{c*d}}+e}") == 3, "braces 3")
num = 5
check(3 < num <= 5 and 4 < num > 3, "comparison chaining")
check(list(range(120, 99, -4)) == [120, 116, 112, 108, 104, 100], "range step")
check(0 or 3 == 3 and (1 or 3) == 1, "or returns operand")
check([n for n in range(1, 1001)
       if str(n) == str(n)[::-1] and bin(n)[2:] == bin(n)[2:][::-1]][:5]
      == [1, 3, 5, 7, 9], "binary+decimal palindromes")

# --- Example 5: modules and the __main__ guard (Rules 22-24) ---
print("== modules ==")


def sqr(n):
    return n * n


def fact(n):
    total = 1
    for i in range(2, n + 1):
        total *= i
    return total


check(sqr(12) == 144 and fact(5) == 120 and fact(0) == 1, "sqr/fact")
rng = random.Random(7)
secret = rng.randrange(11)
check(0 <= secret <= 10, "randrange in range")
print("deterministic guess-game secret (seed 7):", secret)
print("__name__ is:", __name__)

# --- Example 6: exceptions, num(), asserts (Rules 26-27, 30) ---
print("== exceptions ==")


def num(ip):
    """Book exercise: int/float/str -> number; else TypeError/ValueError."""
    if isinstance(ip, bool) or not isinstance(ip, (int, float, str)):
        raise TypeError("not a valid input")
    if isinstance(ip, (int, float)):
        return ip
    text = ip.strip()
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        raise ValueError("could not convert string to int or float")


check(num(0x1F) == 31 and num(3.32) == 3.32, "num int/float")
check(num(" \t 52 \t") == 52 and num("3.982e5") == 398200.0, "num str")
for bad, err in ((["1", "2.3"], TypeError), ("foo", ValueError)):
    try:
        num(bad)
        raise AssertionError("should have raised")
    except err:
        pass
check(math.isclose(0.1 + 0.2, 0.3, rel_tol=1e-9), "isclose, not ==")
try:
    3.14 / 0
    raise AssertionError("should have raised")
except ZeroDivisionError as e:
    check(str(e) == "float division by zero", "ZeroDivisionError message")

# --- Example 7: containers — unpacking, sorting, dict, set, copies (Rules 31-37) ---
print("== containers ==")
primes = (2, 3, 5, 7, 11)
check(primes[2:4] == (5, 7) and primes[::-1] == (11, 7, 5, 3, 2), "tuple slicing")
check(primes[-1] == 11 and primes[:3] == (2, 3, 5), "tuple indexing")
a, b, c = 3.14, 42, -100
a, b, c = c, a, b
check((a, b, c) == (-100, 3.14, 42), "unpacking swap")


def min_max(iterable):
    return min(iterable), max(iterable)


small, big = min_max((10, -42, 53.2, -3))
check((small, big) == (-42, 53.2), "return multiple values")
items = [("bus", 10), ("car", 20), ("jeep", 3), ("cycle", 5)]
check(sorted(items, key=lambda e: e[1], reverse=True)
      == [("car", 20), ("bus", 10), ("cycle", 5), ("jeep", 3)], "sort by key")
check(sorted([-1, -4, 309, 4.0, 34, 0.2, 4], key=abs)
      == [0.2, -1, -4, 4.0, 4, 34, 309], "stable sort by abs")
vehicles = ["car", "jeep", "car", "bike", "bus", "car", "bike"]
hist = {}
for v in vehicles:
    hist[v] = hist.get(v, 0) + 1
check(hist == {"car": 3, "jeep": 1, "bike": 2, "bus": 1}, "dict.get counting")
nums = [1, 4, 6, 22, 3, 5, 4, 3, 6, 2, 1, 51, 3, 1]
check(list(dict.fromkeys(nums)) == [1, 4, 6, 22, 3, 5, 2, 51],
      "dedup keeping order via dict")
color_1 = {"teal", "light blue", "green", "yellow"}
color_2 = {"light blue", "black", "dark green", "yellow"}
check(color_1 & color_2 == {"light blue", "yellow"}, "set intersection")
check(color_1 - color_2 == {"teal", "green"}, "set difference")
check(color_1 ^ color_2 == {"green", "dark green", "black", "teal"},
      "set symmetric difference")
marks = {"Rahul": 86, "Ravi": 92, "Rohit": 75, "Rajan": 79}
check(marks.get("Ron", 0) == 0, "dict.get default")
try:
    marks["Ron"]
    raise AssertionError("should have raised")
except KeyError:
    pass
nested = [[1, 3, 2, 10], [1.2, -0.2, 0, 2], [100, 200]]
shallow = nested[:]
shallow[0][0] = "oops"
check(nested[0][0] == "oops", "shallow copy shares inner lists")
deep = copy.deepcopy(nested)
deep[0][0] = "yay"
check(nested[0][0] == "oops" and deep[0][0] == "yay", "deepcopy is independent")

# --- Example 8: text, regex, comprehensions, generators (Rules 38-41) ---
print("== text & generators ==")


def product(seq):
    """Book exercise: product of numbers; TypeError for empty/non-numeric."""
    if not isinstance(seq, (list, tuple, range)) or len(seq) == 0:
        raise TypeError("expected a non-empty sequence of numbers")
    total = 1
    for n in seq:
        if isinstance(n, bool) or not isinstance(n, (int, float)):
            raise TypeError("expected numbers only")
        total *= n
    return total


check(product(range(2, 6)) == 120, "product range")
check(math.isclose(product([-4, 2.3e12, 77.23, 982, 0b101]), -3.48863356e18,
                    rel_tol=1e-7), "product book example")
try:
    product(())
    raise AssertionError("should have raised")
except TypeError:
    pass


def anagram(a, b):
    return sorted(a.lower()) == sorted(b.lower())


check(anagram("god", "Dog") and not anagram("beat", "table")
      and anagram("Beat", "abet"), "anagram")
para = '"Hi", there! How *are* you? All fine here.'
clean = para.translate(str.maketrans("", "", string.punctuation))
check(clean == "Hi there How are you All fine here", "translate strip punct")
check("cared".removesuffix("de") == "cared" and "cared".rstrip("de") == "car",
      "removesuffix vs rstrip")
check(re.findall(r"[^:]+", ":car::jeep::") == ["car", "jeep"], "re.findall")
check(re.sub(r"\b(par|hand)\b", "X", "par spare part hand handy unhanded")
      == "X spare part X handy unhanded", "re.sub whole words")
check(":".join(str(i) for i in (1, "hi", [10, 20], "bye"))
      == "1:hi:[10, 20]:bye", "join via genexpr")


def sort_by_value(d):
    return dict(sorted(d.items(), key=lambda kv: kv[1]))


check(sort_by_value({"Rahul": 86, "Ravi": 92, "Rohit": 75, "Rajan": 79, "Ram": 92})
      == {"Rohit": 75, "Rajan": 79, "Rahul": 86, "Ravi": 92, "Ram": 92},
      "sort_by_value")


def word_slices(s):
    if len(s) < 3:
        return [s]
    return [s[i:j] for i in range(len(s)) for j in range(i + 2, len(s) + 1)]


check(word_slices("i") == ["i"] and word_slices("to") == ["to"], "word_slices short")
check(word_slices("table") == ["ta", "tab", "tabl", "table", "ab", "abl",
                               "able", "bl", "ble", "le"], "word_slices table")
check([n * n if n % 2 == 0 else n ** 3 for n in [321, 1, -4, 0, 5, 2]]
      == [33076161, 1, 16, 0, 125, 4], "square evens cube odds")
vals = (7.1, 1, -4, 8, 5.1, 12)
check(math.isclose(sum(n * n for n in vals if n * n < 50), 43.01),
      "sum squares < 50")
nums7 = [100, 53, 32, 0, 11, 5, 2]
check(sum(n * n for n in nums7 if n % 2 == 0) == 11028, "sum_sqr_evens genexpr")


def fibonacci(n):
    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b


check(list(fibonacci(10)) == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34], "fibonacci gen")
it = iter([1, 2, 3])
check(next(it) == 1 and next(it) == 2, "iterator next")

# --- Example 9: files and external commands (Rules 42-44) ---
print("== files & subprocess ==")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "numbers.txt"
    p.write_text("8, 53, 3.14, 84\n73e2\n100\n2937\n", encoding="ascii")
    total = 0.0
    with open(p, mode="r", encoding="ascii") as f:
        for line in f:
            for token in line.replace(",", " ").split():
                total += float(token)
    check(math.isclose(total, 10485.14), "file numbers sum (book exercise)")
    out = Path(tmp) / "out.txt"
    with open(out, mode="w", encoding="ascii") as f:
        f.write("this is a sample line of text\n")
        f.write("yet another line\n")
    check(out.read_text(encoding="ascii").count("\n") == 2, "write lines")
    check(sorted(glob.glob(str(Path(tmp) / "*.txt"))) == sorted([str(p), str(out)]),
          "glob")
    check([q.name for q in Path(tmp).glob("*.txt")] and True, "pathlib glob")
    fh = open(p)
    check(fh.closed is False, "open filehandle")
    fh.close()
    check(fh.closed is True, "closed filehandle")
    proc = subprocess.run(("echo", "hello"), capture_output=True, text=True)
    check(proc.returncode == 0 and proc.stdout == "hello\n", "subprocess.run")
    check(subprocess.check_output(("echo", "hi"), text=True) == "hi\n",
          "check_output")
    print("file sum:", total, "| subprocess stdout:", proc.stdout.strip())

if __name__ == "__main__":
    print(f"\nALL CHECKS PASSED ({CHECKS} asserts) on Python {sys.version.split()[0]}")
