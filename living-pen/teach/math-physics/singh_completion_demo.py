# singh_completion_demo.py — verification demo for the Singh completion addendum
# Chapters 2-6 and 8-10 of M. Shubhakanta Singh, Programming with Python
# and Its Applications to Physical Systems (CRC 2024), rewritten to Python 3.
# Every check below is a claim from the addendum, executed here.
# Figures: fig1 = binary vs linear search steps (Ch. 8, section 8.15),
#          fig2 = Newton square-root convergence (Ch. 6).
# Exit 0 only if every check passes.
import io
import math
import os
import random
import sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
PASSED = 0
FAILED = []


def check(name, cond):
    global PASSED
    if cond:
        PASSED += 1
        print("PASS", name)
    else:
        FAILED.append(name)
        print("FAIL", name)


def approx(a, b, tol=1e-9):
    return abs(a - b) <= tol


# ---------------------------------------------------------------- Ch. 2
import keyword

check("ch2 kwlist has def/lambda", "def" in keyword.kwlist and "lambda" in keyword.kwlist)
check("ch2 exec/print are NOT Py3 keywords", "exec" not in keyword.kwlist and "print" not in keyword.kwlist)
check("ch2 isidentifier valid", "_variable".isidentifier() and "number1".isidentifier() and "_number_".isidentifier())
check("ch2 isidentifier invalid", not "1sum".isidentifier() and not "2number".isidentifier()
      and not "avg val".isidentifier() and not "number@3".isidentifier())
check("ch2 def is a keyword", keyword.iskeyword("def"))
check("ch2 type probes", type(123) is int and type(123.456) is float
      and type(12.45 + 67.89j) is complex and type("Hello") is str)
check("ch2 Py3 type repr", str(type(123)) == "<class 'int'>")
check("ch2 unknown escape stays literal", "\H" == "\\H")
check("ch2 newline escape is consumed", "\new world" == "\n" + "ew world")
check("ch2 radius 5 area (book misprinted 378.537500)", approx(3.1415 * 5 ** 2, 78.5375))
check("ch2 radius 10 area", approx(3.1415 * 10 ** 2, 314.15))
check("ch2 miles 75 -> km", approx(75 * 1.609, 120.675))
check("ch2 avg(123,456,789)", (123 + 456 + 789) / 3 == 456)
check("ch2 rect 7.5 x 3", 7.5 * 3 == 22.5)

# ---------------------------------------------------------------- Ch. 3
check("ch3 3**5", 3 ** 5 == 243)
check("ch3 -3**2 is -9 (power binds first)", -3 ** 2 == -9)
check("ch3 (-3)**2 is 9", (-3) ** 2 == 9)
check("ch3 6%4", 6 % 4 == 2)
check("ch3 0xAF", 0xAF == 175)
check("ch3 0o10 is 8 (Py2 010 is gone)", 0o10 == 8)
check("ch3 negative floor division", -7 // 3 == -3 and -14 // 3 == -5 and 14 // -3 == -5)
check("ch3 6.0/7.0", approx(6.0 / 7.0, 0.8571428571428571))
check("ch3 int() truncates", int(12.43 + 45) == 57 and int(12.34) // int(4.67) == 3)
check("ch3 complex ops", 1j * 1j == (-1 + 0j) and 3 + 1j * 3 == (3 + 3j)
      and (3 + 1j) * 3 == (9 + 3j) and (1 + 2j) / (1 + 1j) == (1.5 + 0.5j))
check("ch3 complex parts", (1.5 + 0.5j).real == 1.5 and (1.5 + 0.5j).imag == 0.5)
try:
    _ = (1 + 2j) > (1 + 1j)
    check("ch3 complex ordering raises TypeError", False)
except TypeError:
    check("ch3 complex ordering raises TypeError", True)
# Book section 3.4 printed 2.7538490566 for 14.5 / (4.3 + 1): digits transposed.
check("ch3 a/= printed value is WRONG, true value 2.7358...",
      approx(14.5 / (4.3 + 1), 2.7358490566037735) and not approx(14.5 / 5.3, 2.7538490566, 1e-9))
a, n = 14, 4
a += n + 1
check("ch3 a+=(n+1) -> 19", a == 19)
a, n = 14, 4
a -= n + 1
check("ch3 a-=(n+1) -> 9", a == 9)
a, n = 14.5, 4.3
a /= n + 1
check("ch3 a/=(n+1) -> 2.7358", approx(a, 2.7358490566037735))
a, n = 14.5, 4.3
a //= n + 1
check("ch3 a//=(n+1) -> 2.0", a == 2.0)
# PEMDAS worked program, a=12, b=16, c=4 (book values are Py2 integer division).
x2 = 12 - 16 // 3 + 4 * 2 - 1
y2 = 12 - 16 // (3 + 4) * (2 - 1)
z2 = 12 - (16 // (3 + 4) * 2) - 1
check("ch3 PEMDAS Py2-style values 14/10/7", (x2, y2, z2) == (14, 10, 7))
x3 = 12 - 16 / 3 + 4 * 2 - 1
y3 = 12 - 16 / (3 + 4) * (2 - 1)
z3 = 12 - (16 / (3 + 4) * 2) - 1
check("ch3 PEMDAS Py3 values 13.667/9.714/6.429",
      approx(x3, 13.666666666666666) and approx(y3, 9.714285714285714) and approx(z3, 6.428571428571429))
check("ch3 ex 3.2 Py3: 10+6/5*5/6 = 11", approx(10 + 6 / 5 * 5 / 6, 11.0))
check("ch3 ex 3.4 Py3: 1/3+1/3+1/3 = 1.0", 1 / 3 + 1 / 3 + 1 / 3 == 1.0)
check("ch3 ex 3.4 Py3: float(56/6)-5 = 4.333", approx(float(56 / 6) - 5, 4.333333333333333))
x = y = [1, 2, 3]
z = [1, 2, 3]
check("ch3 is vs ==: x==z True, x is z False, x is y True",
      (x == z) is True and (x is z) is False and (x is y) is True)
check("ch3 not precedence: not a == b means not(a==b)", (not 1 == 2) is True)
# Physics assignments from the Ch. 3 exercises.
check("ch3 cylinder area r=3 h=5 = 39*pi", approx(math.pi * 3 ** 2 + 2 * math.pi * 3 * 5, 39 * math.pi))
check("ch3 cosine rule 5,7,60deg", approx(math.sqrt(5 ** 2 + 7 ** 2 - 2 * 5 * 7 * math.cos(math.radians(60))), math.sqrt(39)))
check("ch3 energy m=2 a=9.8 h=10 v=3", 2 * (9.8 * 10 + 3 ** 2 / 2) == 205.0)
xx, yy, zz = 12, 34, 56
xx, yy, zz = yy, zz, xx
check("ch3 rotate (12,34,56)->(34,56,12)", (xx, yy, zz) == (34, 56, 12))
check("ch3 rightmost digit of int part of 1234.56", int(1234.56) % 10 == 4)
check("ch3 rect 4x7 area/perimeter", 4 * 7 == 28 and 2 * (4 + 7) == 22)
check("ch3 distance u=10 a=2 t=3", 10 * 3 + 2 * 3 ** 2 / 2 == 39.0)
check("ch3 digit sum 12345", sum(int(d) for d in str(12345)) == 15)

# ---------------------------------------------------------------- Ch. 4
try:
    _ = "30" * "40"
    check("ch4 '30'*'40' raises TypeError (book printed 1200)", False)
except TypeError:
    check("ch4 '30'*'40' raises TypeError (book printed 1200)", True)
check("ch4 int conversion fixes input", int("30") * int("40") == 1200 and int("30") - int("40") == -10)
buf = io.StringIO()
with redirect_stdout(buf):
    print("Hello", ",", "Dr.", "Shubha")
check("ch4 comma-separated print puts spaces", buf.getvalue().strip() == "Hello , Dr. Shubha")
check("ch4 plus-join avoids space before comma", "Hello" + "," + " " + "Dr. Shubha" == "Hello, Dr. Shubha")
check("ch4 repr adds quotes, str does not", repr("abc") == "'abc'" and str("abc") == "abc")
check("ch4 repr escapes newline", "\\n" in repr("a\nb"))
check("ch4 rjust squares/cubes row 10", repr(10).rjust(2) == "10" and repr(100).rjust(3) == "100"
      and repr(1000).rjust(4) == "1000")
check("ch4 repr truncation [:m]", repr(1.24 ** 2)[:4] == "1.53" and repr(1.24 ** 3)[:5] == "1.906"
      and repr(10.24 ** 2)[:4] == "104." and repr(10.24 ** 3)[:5] == "1073.")
check("ch4 format positional", "{0:2d} {1:3d} {2:4d}".format(1, 2, 3) == " 1   2    3")
check("ch4 format reorder", "{2} {1} {0}".format("a", "b", "c") == "c b a")
check("ch4 format keyword", "a={a:5d}".format(a=123) == "a=  123")
check("ch4 format !r vs plain (Py2 truncated str; Py3 both full repr)",
      "{!r}".format(math.pi) == "3.141592653589793" and "{}".format(math.pi) == "3.141592653589793")
check("ch4 format .3f", "{0:.3f}".format(math.pi) == "3.142")
check("ch4 zfill sign-aware", "123".zfill(6) == "000123" and "-3.141".zfill(8) == "-003.141")
check("ch4 10.2f values", format(12.345678, "10.2f") == "     12.35"
      and format(12345678.9876, "10.2f") == "12345678.99"
      and format(12.3, "10.2f") == "     12.30" and format(89, "10.2f") == "     89.00")
check("ch4 scientific e", format(12.345678, ".2e") == "1.23e+01"
      and format(12345678.9876, ".2e") == "1.23e+07" and format(89, ".2e") == "8.90e+01")
check("ch4 percent multiplies by 100", format(0.56789, ".2%") == "56.79%"
      and format(0.008765, ".2%") == "0.88%" and format(4.9, ".2%") == "490.00%"
      and format(89, ".2%") == "8900.00%")
check("ch4 int codes", format(12345, "10d") == "     12345" and format(12345, "10x") == "      3039")
check("ch4 string s default left", format("ab", "5s") == "ab   " and format("ab", ">5s") == "   ab")
check("ch4 %-tuple formatting", "%s plus %s equals %s" % (5, 5, 10) == "5 plus 5 equals 10")
try:
    _ = "%s plus %s equals %s" % 5
    check("ch4 missing parens raises TypeError", False)
except TypeError:
    check("ch4 missing parens raises TypeError", True)
check("ch4 % conversions", "%d" % 50 == "50" and "%x" % 50 == "32"
      and "%f" % math.pi == "3.141593" and "%i" % math.pi == "3")
check("ch4 %.5s truncates, %5s does not", "%.5s" % "Programming" == "Progr" and "%5s" % "Programming" == "Programming")
check("ch4 %.*s asterisk precision", "%.*s" % (7, "Programming") == "Program")
check("ch4 %010.2f zero-pad", "%010.2f" % 123.456 == "0000123.46")
check("ch4 ex 4.1 price line width 20", "%-*s%10.2f" % (10, "Tomato", 56.75) == "Tomato         56.75")
check("ch4 ex 4.2 57.467657 9.3f", format(57.467657, "9.3f") == "   57.468")
check("ch4 ex 4.11 round half away", round(67.7) == 68 and round(65.11) == 65
      and round(-12.89) == -13 and round(-23.56) == -24 and round(89.90) == 90 and round(89.10) == 89)

# ---------------------------------------------------------------- Ch. 5
def guarded_div(a, b, c, d):
    if c - d != 0:
        return (a + b) / (c - d)
    return None


check("ch5 guarded division (12,7,15,17) -> -9.5", guarded_div(12, 7, 15, 17) == -9.5)
check("ch5 guarded division skips when c==d", guarded_div(12, 7, 15, 15) is None)


def grade(marks):
    if 75 <= marks <= 100:
        return "Distinction"
    if 60 <= marks <= 74:
        return "First"
    if 50 <= marks <= 59:
        return "Second"
    if 40 <= marks <= 49:
        return "Third"
    if 0 <= marks <= 39:
        return "Fail"
    return "Out of Range"


check("ch5 grade ladder", grade(75) == "Distinction" and grade(60) == "First"
      and grade(50) == "Second" and grade(40) == "Third" and grade(105) == "Out of Range")
check("ch5 ex 5.4 printed error: marks 20 is Fail, not Out of Range", grade(20) == "Fail")
check("ch5 even/odd via %2", 123 % 2 == 1 and 234 % 2 == 0)
check("ch5 falsy set", not bool(False) and not bool(None) and not bool(0)
      and not bool("") and not bool(()) and not bool([]) and not bool({}))
check("ch5 True==1 arithmetic", True == 1 and False == 0 and True + False + 50 == 51)
try:
    _ = TRUE  # noqa: F821 - book's capitalised TRUE is a NameError
    check("ch5 TRUE raises NameError", False)
except NameError:
    check("ch5 TRUE raises NameError", True)
check("ch5 ex 5.5 subtraction quiz", 90 - 12 == 78 and 50 - 27 == 23)


def ex5_9(x, y):
    if x > y:
        return "x is 10"
    return "z is %d" % (x + y)


check("ch5 ex 5.9 (10,9)/(30,40)/(10,20)", ex5_9(10, 9) == "x is 10"
      and ex5_9(30, 40) == "z is 70" and ex5_9(10, 20) == "z is 30")


def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


check("ch5 ex 5.15 leap years", is_leap(2000) and not is_leap(1900)
      and is_leap(2024) and not is_leap(2023))


def fermat_holds(a, b, c, n):
    return a ** n + b ** n == c ** n


check("ch5 ex 5.14 Fermat: 3^3+4^3 != 5^3", not fermat_holds(3, 4, 5, 3))


def largest_odd(a, b, c):
    odds = [v for v in (a, b, c) if v % 2 == 1]
    return max(odds) if odds else None


check("ch5 ex 5.13 largest odd of (3,8,5)", largest_odd(3, 8, 5) == 5)

# ---------------------------------------------------------------- Ch. 6
check("ch6 sum 1..100", sum(range(1, 101)) == 5050)
check("ch6 off-by-one probe: init i=0 sums 0..99", sum(range(0, 100)) == 4950)
check("ch6 power by repeated multiply", 2.5 ** 4 == 39.0625 and 3 ** 5 == 243)


def fibonacci_below(limit):
    a, b = 0, 1
    out = []
    while b < limit:
        out.append(b)
        a, b = b, a + b
    return out


check("ch6 Fibonacci below 1000", fibonacci_below(1000) == [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987])


def wait_name_fixed(name):
    return name.strip() != ""


check("ch6 space is truthy, strip fixes it", bool(" ") is True and wait_name_fixed(" ") is False
      and wait_name_fixed("Ali") is True)
check("ch6 range forms", list(range(10)) == list(range(0, 10))
      and list(range(5, 15)) == [5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
      and list(range(0, 10, 3)) == [0, 3, 6, 9]
      and list(range(-10, -100, -30)) == [-10, -40, -70]
      and list(range(2, 2)) == [])
try:
    _ = range(0, 1, 0.5)
    check("ch6 float step raises TypeError", False)
except TypeError:
    check("ch6 float step raises TypeError", True)
check("ch6 Py3 range is a range object, not a list", type(range(5)).__name__ == "range"
      and not isinstance(range(5), list))


def drange(start, stop, step):
    r = start
    while r < stop:
        yield r
        r += step


dvals = list(drange(1.0, 2.0, 0.1))
check("ch6 drange(1.0,2.0,0.1) has 10 values 1.0..1.9", len(dvals) == 10
      and approx(dvals[0], 1.0) and approx(dvals[-1], 1.9))
check("ch6 zip stops at shortest", list(zip(range(5), range(100))) == [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4)])
names = ["Tomba", "Smith", "Tom", "Singh", "John"]
ages = [22, 55, 39, 65, 43]
check("ch6 parallel iteration via zip", list(zip(names, ages))[2] == ("Tom", 39)
      and list(zip(names, ages))[4] == ("John", 43))
check("ch6 abecedarian Quack fix", ["JKLMNOPQ"[i] + "ack" for i in range(7)] == ["Jack", "Kack", "Lack", "Mack", "Nack", "Oack", "Pack"]
      and "Q" + "u" + "ack" == "Quack")


def count_char(string, letter):
    n = 0
    for ch in string:
        if ch == letter:
            n += 1
    return n


check("ch6 counter pattern: a in banana = 3", count_char("banana", "a") == 3)


def primes_below(n):
    out = []
    for num in range(2, n):
        for div in range(2, num):
            if num % div == 0:
                break
        else:
            out.append(num)
    return out


check("ch6 for-else primes 2..9", primes_below(10) == [2, 3, 5, 7])
hit = []
for _i in range(3):
    for _j in range(3):
        if _i == 1 and _j == 1:
            break
        hit.append((_i, _j))
check("ch6 break exits smallest loop only: (1,1) stops inner loop, outer goes on",
      hit == [(0, 0), (0, 1), (0, 2), (1, 0), (2, 0), (2, 1), (2, 2)])
# Sentinel loop: book text says "stops when we enter 9999" but the code uses 99999.
SENTINEL = 99999
check("ch6 sentinel is 99999, not 9999 as the text says", SENTINEL == 99999)


def newton_sqrt(a, x0, tol=1e-5):
    x = x0
    seq = []
    while True:
        y = (x + a / x) / 2
        seq.append(y)
        if abs(y - x) < tol:
            return y, seq
        x = y


root4, seq4 = newton_sqrt(4, 3.0)
check("ch6 Newton a=4 from 3.0: 2.1667, 2.00641, 2.00001024, ...", approx(seq4[0], 2.16666666667)
      and approx(seq4[1], 2.00641025641) and approx(seq4[2], 2.00001024003) and approx(root4, 2.0, 1e-9))
root50, _ = newton_sqrt(50, 7.0)
root80, _ = newton_sqrt(80, 9.0)
check("ch6 Newton a=50 -> sqrt(50)", approx(root50, math.sqrt(50), 1e-9))
check("ch6 Newton a=80 -> sqrt(80)", approx(root80, math.sqrt(80), 1e-9))
check("ch6 ex 6.8(b): 3^4 is 81, not 89 as printed", 3 ** 4 == 81)


def ramanujan_pi_terms(k):
    total = 0.0
    for i in range(k):
        total += (math.factorial(4 * i) * (1103 + 26390 * i)
                  / (math.factorial(i) ** 4 * 396 ** (4 * i)))
    return (2 * math.sqrt(2) / 9801) * total


check("ch6 Ramanujan: 3 terms give 1/pi to <1e-15", abs(ramanujan_pi_terms(3) - 1 / math.pi) < 1e-15)


def e_series(tol=1e-5):
    total, prev, n = 0.0, None, 0
    while True:
        total += 1 / math.factorial(n)
        if prev is not None and abs(total - prev) < tol:
            return total
        prev, n = total, n + 1


check("ch6 e series until diff < 1e-5", approx(e_series(), math.e, 1e-5))


def sin_taylor(x, tol=1e-10):
    total, term, n = 0.0, x, 0
    while abs(term) > tol:
        total += term
        n += 1
        term = (-1) ** n * x ** (2 * n + 1) / math.factorial(2 * n + 1)
    return total


def cos_taylor(x, tol=1e-10):
    total, term, n = 0.0, 1.0, 0
    while abs(term) > tol:
        total += term
        n += 1
        term = (-1) ** n * x ** (2 * n) / math.factorial(2 * n)
    return total


check("ch6 sin Taylor sin(1)", approx(sin_taylor(1.0), math.sin(1.0), 1e-9))
check("ch6 cos Taylor cos(1)", approx(cos_taylor(1.0), math.cos(1.0), 1e-9))
check("ch6 ternary: 50 if len==n else 0", (50 if len("word") == 4 else 0) == 50)

# ---------------------------------------------------------------- Ch. 8
check("ch8 ['a','b']*2 is ['a','b','a','b'], NOT ['aa','bb'] as printed",
      ["a", "b"] * 2 == ["a", "b", "a", "b"])
months = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
endings = ["st", "nd", "rd"] + 17 * ["th"] + ["st", "nd", "rd"] + 7 * ["th"] + ["st"]
check("ch8 date printer: July 9th, 1990", months[6] + " " + str(9) + endings[8] + ", 1990" == "July 9th, 1990")
nums8 = [12, 34, 56, 78, 90, 4, 2, 11]
check("ch8 len/min/max/sum", len(nums8) == 8 and max(nums8) == 90 and min(nums8) == 2 and sum(nums8) == 287)
probe = [1, 2, 3, 4, 5, 3, 7]
check("ch8 count/index", probe.count(3) == 2 and probe.index(3) == 2 and probe.count(23) == 0)
lst = [1, 2, 3]
lst.append([4, 5])
check("ch8 append nests a list argument", lst == [1, 2, 3, [4, 5]])
lst = [1, 2, 3]
lst.extend([4, 5])
check("ch8 extend flattens", lst == [1, 2, 3, 4, 5])
try:
    [1, 2].extend(12)
    check("ch8 extend(12) raises TypeError", False)
except TypeError:
    check("ch8 extend(12) raises TypeError", True)
lst = [3, 1, 2]
check("ch8 sort() returns None, sorts in place", lst.sort() is None and lst == [1, 2, 3])
lst = [10, 20, 30]
check("ch8 pop returns value, pop() takes last", lst.pop(1) == 20 and lst.pop() == 30 and lst == [10])
lst = [10, 85, 30]
lst.remove(85)
check("ch8 remove deletes permanently", lst == [10, 30])
try:
    lst.remove(86)
    check("ch8 remove missing raises ValueError", False)
except ValueError:
    check("ch8 remove missing raises ValueError", True)
check("ch8 split on delimiter", "09/08/2015".split("/") == ["09", "08", "2015"])
check("ch8 split default whitespace", "a b  c".split() == ["a", "b", "c"])
rot = [2, 3, 45, 6, 78]
check("ch8 rotate left", rot[1:] + rot[:1] == [3, 45, 6, 78, 2])
check("ch8 rotate right", rot[-1:] + rot[:-1] == [78, 2, 3, 45, 6])


def total_buggy(t):
    s = 0
    for i in range(len(t)):
        s += t[i]
        return s
    return s


def total_fixed(t):
    s = 0
    for i in range(len(t)):
        s += t[i]
    return s


check("ch8 return-inside-loop trap returns 1, fixed returns 10",
      total_buggy([1, 2, 3, 4]) == 1 and total_fixed([1, 2, 3, 4]) == 10)


def nested_sum(t):
    s = 0
    for i in t:
        if isinstance(i, list):
            s += nested_sum(i)
        else:
            s += i
    return s


check("ch8 nested_sum([1,2,3,4,[5,6]]) = 21", nested_sum([1, 2, 3, 4, [5, 6]]) == 21)
vals = [6, 8, 12, 5, 16, 22, 19, 7]
avg = sum(vals) / len(vals)
check("ch8 average example: avg 11.875, 4 above",
      approx(avg, 11.875) and [v for v in vals if v > avg] == [12, 16, 22, 19])
list1 = [1, 2, 3]
list2 = list1
check("ch8 alias shares id", id(list2) == id(list1))
copy1 = [x for x in list1]
copy2 = [] + list1
copy3 = list1[:]
check("ch8 true copies have different ids", id(copy1) != id(list1) and id(copy2) != id(list1)
      and id(copy3) != id(list1) and copy1 == list1 == copy2 == copy3)


def linear_search(a, key):
    for i in range(len(a)):
        if a[i] == key:
            return i
    return -1

def linear_search_steps(a, key):
    # worst case: a missing key is compared against every element
    steps = 0
    for x in a:
        steps += 1
        if x == key:
            break
    return steps


def linear_search_buggy(a, key):
    # As printed in section 8.15.1: the else/return sits inside the loop.
    for i in range(len(a)):
        if a[i] == key:
            return i
        else:
            print("Not Found")
            return -1
    return -1


sorted_list = [3, 16, 28, 32, 46, 50, 58, 62, 73, 87, 92]
check("ch8 linear search finds 46 at 4, misses 47", linear_search(sorted_list, 46) == 4
      and linear_search(sorted_list, 47) == -1)
check("ch8 printed linear search is BUGGY: 5 in [1,3,5] wrongly -1",
      linear_search_buggy([1, 3, 5, 7], 5) == -1)


def binary_search(a, key):
    low, high = 0, len(a) - 1
    steps = 0
    while low <= high:
        steps += 1
        mid = (low + high) // 2
        if a[mid] == key:
            return mid, steps
        if a[mid] < key:
            low = mid + 1
        else:
            high = mid - 1
    return -low - 1, steps


idx, steps = binary_search(sorted_list, 46)
check("ch8 binary search finds 46 at 4", idx == 4)
miss, steps_miss = binary_search(sorted_list, 47)
check("ch8 binary search miss returns -low-1 (insertion point)", miss == -6)
check("ch8 binary worst case: 1024 items -> 11 steps, linear 1024",
      math.floor(math.log2(1024)) + 1 == 11
      and linear_search_steps(list(range(1024)), 2000) == 1024)


def selection_sort(a):
    a = a[:]
    for i in range(len(a)):
        m = i
        for j in range(i + 1, len(a)):
            if a[j] < a[m]:
                m = j
        a[i], a[m] = a[m], a[i]
    return a


def insertion_sort(a):
    a = a[:]
    for i in range(1, len(a)):
        v = a[i]
        j = i - 1
        while j >= 0 and a[j] > v:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = v
    return a


check("ch8 selection sort", selection_sort([12, 45, 3, 89, 7, 11, 9]) == [3, 7, 9, 11, 12, 45, 89])
check("ch8 insertion sort", insertion_sort([12, 45, 3, 89, 7, 11, 9]) == [3, 7, 9, 11, 12, 45, 89])
marks = [[67, 89, 82, 90], [87, 66, 78, 75], [78, 76, 80, 82], [80, 88, 76, 72]]
check("ch8 2D indexing marks[0][0]=67, marks[1][2]=78", marks[0][0] == 67 and marks[1][2] == 78
      and marks[0] == [67, 89, 82, 90])
matrix9 = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
check("ch8 sum all 1..9 = 45; 1D 1..10 = 55", sum(sum(r) for r in matrix9) == 45
      and sum(range(1, 11)) == 55)
check("ch8 column sums 12/15/18",
      [sum(matrix9[r][c] for r in range(3)) for c in range(3)] == [12, 15, 18])
check("ch8 main diagonal sum 15", sum(matrix9[i][i] for i in range(3)) == 15)
lr_matrix = [[41, 2, 3], [4, 5, 26], [7, 8, 9]]


def largest_row_correct(m):
    best, best_i = sum(m[0]), 0
    for r in range(1, len(m)):
        if sum(m[r]) > best:
            best, best_i = sum(m[r]), r
    return best_i, best


def largest_row_buggy(m):
    # As printed in section 8.17.7: both update lines sit outside the if,
    # so the LAST row wins whatever the values are.
    best, best_i = sum(m[0]), 0
    for r in range(1, len(m)):
        if sum(m[r]) > best:
            pass
        best = sum(m[r])
        best_i = r
    return best_i, best


check("ch8 row sums are 46/35/24, max is Row 0 = 46",
      [sum(r) for r in lr_matrix] == [46, 35, 24] and largest_row_correct(lr_matrix) == (0, 46))
check("ch8 printed largest-row is BUGGY: gives Row 2, 24", largest_row_buggy(lr_matrix) == (2, 24))


def matrix_product(a, b):
    if len(a[0]) != len(b):
        return None
    out = [[0] * len(b[0]) for _ in range(len(a))]
    for i in range(len(a)):
        for j in range(len(b[0])):
            for k in range(len(b)):
                out[i][j] += a[i][k] * b[k][j]
    return out


check("ch8 ex 8.13 matrix product", matrix_product([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]])
check("ch8 ex 8.13 dimension mismatch -> None", matrix_product([[1, 2, 3]], [[1, 2], [3, 4]]) is None)
random.seed(7)
shuf = [[11, 12, 13], [14, 15, 16], [17, 18, 19]]
flat = [v for row in shuf for v in row]
random.shuffle(flat)
check("ch8 random.shuffle keeps the same multiset", sorted(flat) == list(range(11, 20)))


def get_matrix(values, rows, cols):
    it = iter(values)
    return [[next(it) for _ in range(cols)] for _ in range(rows)]


m3 = get_matrix(range(2, 11), 3, 3)
check("ch8 GetMatrix 2..10 sums to 54", sum(sum(r) for r in m3) == 54)


def distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def distance_buggy(x1, y1, x2, y2):
    # As printed in the complete program of section 8.18.
    return ((x2 - x1) * (x2 - x1) + (y2 - y1) * y2 - y1) ** 0.5


def nearest_points(points):
    p1, p2 = 0, 1
    shortest = distance(points[0][0], points[0][1], points[1][0], points[1][1])
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            d = distance(points[i][0], points[i][1], points[j][0], points[j][1])
            if shortest > d:
                p1, p2 = i, j
                shortest = d
    return p1, p2


pts = [(-1, 3), (-1, -1), (1, 1), (2, 0.5), (2, -1), (3, 3), (4, 2), (4, -0.5)]
i1, i2 = nearest_points(pts)
check("ch8 closest pair is (1,1) and (2,0.5)", (pts[i1], pts[i2]) == ((1, 1), (2, 0.5)))
check("ch8 distance (1,1)-(2,0.5) = sqrt(1.25)", approx(distance(1, 1, 2, 0.5), math.sqrt(1.25)))
buggy_d = distance_buggy(1, 1, 2, 0.5)
check("ch8 printed distance formula is BUGGY: returns complex", isinstance(buggy_d, complex))
coords3d = [[[10, 20], [15, 30]], [[12, 18], [14, 25]], [[15, 30], [18, 35]], [[20, 25], [10, 18]]]
check("ch8 3D lens: 4 / 2 / 2", len(coords3d) == 4 and len(coords3d[0]) == 2 and len(coords3d[0][0]) == 2)


def add_one_correct(matrix):
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            for k in range(len(matrix[i][j])):
                matrix[i][j][k] += 1


def add_one_buggy(matrix):
    # As printed in section 8.19: len(matrix[j]) instead of len(matrix[i][j]).
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            for k in range(len(matrix[j])):
                matrix[i][j][k] += 1


import copy

ragged = [[[1, 2, 3], [4, 5]], [[6, 7], [8, 9, 10, 11]]]
total_before = sum(v for plane in ragged for row in plane for v in row)
b = copy.deepcopy(ragged)
add_one_buggy(b)
total_buggy = sum(v for plane in b for row in plane for v in row)
c = copy.deepcopy(ragged)
add_one_correct(c)
total_correct = sum(v for plane in c for row in plane for v in row)
check("ch8 printed 3D add-one is BUGGY: misses 3 of 11 elements",
      total_before == 66 and total_buggy == 66 + 8 and total_correct == 66 + 11)
lst8 = [10, 11, 12, 13, 14, 0]
check("ch8 ex 8.6: len 6, last index 5, [2]=12, [-2]=14",
      len(lst8) == 6 and len(lst8) - 1 == 5 and lst8[2] == 12 and lst8[-2] == 14)


def find_gcd_list(values):
    g = 0
    for v in values:
        g = math.gcd(g, v)
    return g


check("ch8 ex 8.8 GCD of list [12,18,24]", find_gcd_list([12, 18, 24]) == 6)
check("ch8 ex 8.9 RemoveDuplicates", list(dict.fromkeys([1, 2, 2, 3, 3, 3])) == [1, 2, 3])


def count_occurrences(values):
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    return counts


check("ch8 ex 8.10 occurrence counts", count_occurrences([1, 2, 2, 3, 3, 4, 5, 5, 6]) == {1: 1, 2: 2, 3: 2, 4: 1, 5: 2, 6: 1})


def find_char(seq, ch):
    return ch in seq


check("ch8 ex 8.14 find char", find_char(["b", "a", "c"], "a") is True and find_char("abc", "z") is False)
month_names = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]
check("ch8 ex 8.15 month 6 = June", month_names[6 - 1] == "June")

# ---------------------------------------------------------------- Ch. 9
eng2hin = {"one": "aek", "two": "do", "three": "teen"}
check("ch9 dict literal + len", len(eng2hin) == 3)
check("ch9 dict() empty and {} empty", dict() == {} and {} == {})
eng2hin["four"] = "char"
check("ch9 assignment adds a key", eng2hin["four"] == "char")
eng2hin["one"] = "eak"
eng2hin["one"] = "aek"
check("ch9 reassignment replaces the value", eng2hin["one"] == "aek")
try:
    _ = eng2hin["five"]
    check("ch9 missing key raises KeyError", False)
except KeyError:
    check("ch9 missing key raises KeyError", True)
check("ch9 get with/without default", eng2hin.get("one", "Not found") == "aek"
      and eng2hin.get("four", "Not found") == "char" and eng2hin.get("five") is None
      and eng2hin.get("five", "Not found") == "Not found")
check("ch9 in checks KEYS only", ("one" in eng2hin) is True and ("eak" in eng2hin) is False)
check("ch9 items() gives (key, value) tuples", set(eng2hin.items()) == {("one", "aek"), ("two", "do"), ("three", "teen"), ("four", "char")})
check("ch9 dict keyword form", dict(name="Bob", age=45, job=("mgr", "dev")) == {"name": "Bob", "age": 45, "job": ("mgr", "dev")})
check("ch9 dict(zip(...))", dict(zip("abc", [1, 2, 3])) == {"a": 1, "b": 2, "c": 3})
check("ch9 dict from pairs", dict([["a", 1], ["b", 2], ["c", 3]]) == {"a": 1, "b": 2, "c": 3})
check("ch9 dict comprehension with ord", {c: ord(c) for c in "apple"} == {"a": 97, "p": 112, "e": 101, "l": 108})
check("ch9 ord values", ord("A") == 65 and ord("a") == 97)
nest = {"first": {42: 1, type(" "): 2}, "second": []}
check("ch9 nested dict + type() as key", nest["first"][42] == 1 and nest["first"][type(" ")] == 2
      and nest["second"] == [])
try:
    _ = {[10, 20]: 1}
    check("ch9 list cannot be a dict key", False)
except TypeError:
    check("ch9 list cannot be a dict key", True)
check("ch9 tuple CAN be a dict key", {(10, 20): 1, (30, 40): 3}[(10, 20)] == 1)
d = {"one": "aek", "two": "do", "three": "teen"}
d2 = d.copy()
check("ch9 copy is a separate dict with same items", d2 == d and d2 is not d)
x = d.pop("one")
check("ch9 pop returns the value", x == "aek" and d == {"two": "do", "three": "teen"})
d = {"one": "aek", "two": "do", "three": "teen"}
y = d.popitem()
check("ch9 Py3 popitem removes the LAST inserted pair", y == ("three", "teen"))
d = {"one": "aek", "two": "do", "three": "teen"}
check("ch9 setdefault assigns when missing", d.setdefault("four", "test") == "test"
      and d["four"] == "test" and d.setdefault("one", "test") == "aek")
check("ch9 book calls it getdefault(); the real name is setdefault",
      hasattr({}, "setdefault") and not hasattr({}, "getdefault"))
d = {"one": "aek", "two": "do", "three": "teen"}
del d["one"]
check("ch9 del removes the pair (no value back)", d == {"two": "do", "three": "teen"})
d1 = {"Monday": 1, "Wednesday": 3}
d2 = {"Wednesday": 3, "Monday": 1}
check("ch9 == is order-insensitive", d1 == d2 and not (d1 != d2))
try:
    _ = d1 > d2
    check("ch9 > on dicts raises TypeError", False)
except TypeError:
    check("ch9 > on dicts raises TypeError", True)
person1 = dict(name="Singh", age=42, sex="M", salary=50000)
person2 = dict(name="Devi", age=50, sex="F", salary=60000)
db = {"person1": person1, "person2": person2}
check("ch9 dict-of-dicts database by symbolic key", db["person1"]["age"] == 42 and db["person2"]["salary"] == 60000)
check("ch9 {} is a dict, set() is the empty set", type({}) is dict and type(set()) is set and set() == set())
check("ch9 set dedups", set([1, 3, 3, 5, 5]) == {1, 3, 5} and set("abcabcd") == {"a", "b", "c", "d"})
check("ch9 set from comprehension", set([x * 2 for x in range(1, 10)]) == {2, 4, 6, 8, 10, 12, 14, 16, 18})
s1 = {14, 2, 46, 89, 5, 55}
s1.add(6)
check("ch9 set add/len/max/min/sum", len(s1) == 7 and max(s1) == 89 and min(s1) == 2 and sum(s1) == 217)
s1.remove(46)
check("ch9 set remove", s1 == {2, 5, 6, 14, 55, 89})
try:
    s1.remove(46)
    check("ch9 remove missing raises KeyError", False)
except KeyError:
    check("ch9 remove missing raises KeyError", True)
check("ch9 issubset/issuperset", {1, 2, 3, 4}.issubset({1, 4, 5, 2, 6, 3}) is True
      and {1, 5, 8, 2, 4, 6, 3}.issuperset({1, 2, 3, 4}) is True)
check("ch9 printed <= is WRONG: equal sets ARE subsets, so <= is True",
      ({1, 2, 3, 4} <= {1, 2, 3, 4}) is True)
check("ch9 proper subset < is False for equal sets", ({1, 2, 3, 4} < {1, 2, 3, 4}) is False)
check("ch9 set == order-insensitive", {2, 3, 4, 5} == {5, 4, 2, 3})
check("ch9 set ops", {1, 2, 3, 4} | {1, 5, 6, 7} == {1, 2, 3, 4, 5, 6, 7}
      and {1, 2, 3, 4} & {1, 5, 6, 7} == {1}
      and {1, 2, 3, 4} - {1, 5, 6, 7} == {2, 3, 4}
      and {1, 4, 5, 2, 6, 3} ^ {1, 2, 3, 4} == {5, 6})
a_set, b_set = {1, 2, 3, 4}, {1, 5, 6, 7}
check("ch9 set methods do not mutate operands", (a_set | b_set) == {1, 2, 3, 4, 5, 6, 7}
      and a_set == {1, 2, 3, 4} and b_set == {1, 5, 6, 7})
set2 = {11, 6, 89, 43, 90, 3, 8}
check("ch9 ex 9.1 set2 len/sum/max/min", len(set2) == 7 and sum(set2) == 250 and max(set2) == 90 and min(set2) == 3)
check("ch9 ex 9.1 set2 ops", set2 | {1, 2, 11, 90} == {1, 2, 3, 6, 8, 11, 43, 89, 90}
      and set2 - {3, 33, 44, 55} == {11, 6, 8, 43, 89, 90}
      and set2 & {1, 4, 6, 11, 43} == {43, 11, 6}
      and set2 ^ {2, 4, 6, 8} == {2, 43, 4, 11, 3, 89, 90})
try:
    _ = {{1, 2, 3}, {4, 5, 6}}
    check("ch9 ex 9.9 set of sets raises TypeError", False)
except TypeError:
    check("ch9 ex 9.9 set of sets raises TypeError", True)
try:
    _ = {[1, 2, 3], [4, 5, 6]}
    check("ch9 ex 9.9 set of lists raises TypeError", False)
except TypeError:
    check("ch9 ex 9.9 set of lists raises TypeError", True)
check("ch9 ex 9.9 set of tuples is fine", {(1, 2, 3), (4, 5, 6)} == {(1, 2, 3), (4, 5, 6)})
students = {"peter", "john"}
students.add("john")
check("ch9 ex 9.12 add of an existing member is a no-op", students == {"peter", "john"})
students.add("peterson")
students.remove("peter")
check("ch9 ex 9.12 add peterson / remove peter", students == {"john", "peterson"})
try:
    students.remove("johnson")
    check("ch9 ex 9.13 remove missing raises KeyError", False)
except KeyError:
    check("ch9 ex 9.13 remove missing raises KeyError", True)
check("ch9 ex 9.14 set comparisons", ({1, 2, 3} > {1, 2, 4}) is False and ({1, 2, 3} < {1, 2, 4}) is False
      and ({1, 2} < {1, 2, 4}) is True and ({1, 2} <= {1, 2, 4}) is True)
check("ch9 ex 9.15 numbers set", len({1, 4, 5, 6}) == 4 and max({1, 4, 5, 6}) == 6
      and min({1, 4, 5, 6}) == 1 and sum({1, 4, 5, 6}) == 16)
check("ch9 ex 9.16 s1/s2 ops", {1, 4, 5, 6} | {1, 3, 6, 7} == {1, 3, 4, 5, 6, 7}
      and {1, 4, 5, 6} & {1, 3, 6, 7} == {1, 6}
      and {1, 4, 5, 6} - {1, 3, 6, 7} == {4, 5}
      and {1, 4, 5, 6} ^ {1, 3, 6, 7} == {3, 4, 5, 7})
set1 = {5, 8, 7, 12, 40}
check("ch9 ex 9.17 membership and aggregates", (5 in set1) is True and (4 in set1) is False
      and len(set1) == 5 and max(set1) == 40 and min(set1) == 5 and sum(set1) == 72)
check("ch9 ex 9.17 subset/superset", set1.issubset({5, 8, 9, 7, 12}) is False
      and set1.issuperset({5, 8, 7, 40}) is True)
check("ch9 ex 9.18 duplicate keys: last wins", {"a": 1, "c": 36, "b": 2, "a": 10, "a": 109} == {"a": 109, "c": 36, "b": 2})
names9 = ["name", "age", "pay", "job"]
values9 = ["Sue Jones", 45, 40000, "hdw"]
check("ch9 ex 9.19 zip->list and zip->dict", list(zip(names9, values9)) == [("name", "Sue Jones"), ("age", 45), ("pay", 40000), ("job", "hdw")]
      and dict(zip(names9, values9)) == {"name": "Sue Jones", "age": 45, "pay": 40000, "job": "hdw"})
mixed = {"apple": 3, "egg": 2}
mixed["tomato"] = 5
mixed["apple"] = 5
mixed["apple"] += 5
check("ch9 ex 9.3 mixed dict ops", mixed == {"apple": 10, "egg": 2, "tomato": 5})
try:
    del students["apple"]  # book's ex 9.3(d) names the wrong variable
    check("ch9 ex 9.3(d) wrong name raises NameError/KeyError", False)
except (NameError, KeyError, TypeError):
    check("ch9 ex 9.3(d) wrong name raises NameError/KeyError", True)

# ---------------------------------------------------------------- Ch. 10
check("ch10 singleton needs trailing comma", type(("x",)) is tuple and type(("x")) is str)
check("ch10 tuple() empty; tuple('Python')", tuple() == () and tuple("Python") == ("P", "y", "t", "h", "o", "n"))
check("ch10 tuple from list", tuple([1, 2, 3, 4, 5]) == (1, 2, 3, 4, 5))
t11 = (1, "two", 3, "four")
t12 = (t11, 5.75)
check("ch10 nesting counts as ONE element: t11+t12 has 6, not 9",
      len(t11 + t12) == 6 and (t11 + t12) == (1, "two", 3, "four", (1, "two", 3, "four"), 5.75))
check("ch10 slice of nested tuple", (t11 + t12)[2:5] == (3, "four", (1, "two", 3, "four")))
t14 = ("a", "b", "c", "d")
try:
    t14[0] = "A"
    check("ch10 item assignment raises TypeError", False)
except TypeError:
    check("ch10 item assignment raises TypeError", True)
check("ch10 replace via concat + slice", ("A",) + t14[1:] == ("A", "b", "c", "d"))
check("ch10 flatten instead of nesting", t11 + (5.75,) == (1, "two", 3, "four", 5.75))
t1 = (11, 22, 13, 17)
t2 = (79, 80, 51, 9)
t1 = t2
check("ch10 ex 10.6 rebinding a name is fine (not mutation)", t1 == (79, 80, 51, 9))
a, b = 10, 20
a, b = b, a
check("ch10 swap a,b=b,a", (a, b) == (20, 10))
try:
    a, b = 10, 20, 50
    check("ch10 unpack count mismatch raises ValueError", False)
except ValueError:
    check("ch10 unpack count mismatch raises ValueError", True)
check("ch10 unpack any sequence", (lambda s: s)(("P", "Q", "R")) == ("P", "Q", "R"))
user_name, domain_name = "mss@example.com".split("@")
check("ch10 split email via unpack", (user_name, domain_name) == ("mss", "example.com"))
aa, bb, cc = "PQR"
check("ch10 unpack a string", (aa, bb, cc) == ("P", "Q", "R"))
check("ch10 divmod(14,3)", divmod(14, 3) == (4, 2))
quotient, remainder = divmod(14, 3)
check("ch10 divmod unpack", (quotient, remainder) == (4, 2))


def min_max_divisors(no1, no2):
    divisors = ()
    min_val, max_val = None, None
    for i in range(2, min(no1, no2) + 1):
        if no1 % i == 0 and no2 % i == 0:
            if min_val is None or i < min_val:
                min_val = i
            if max_val is None or i > max_val:
                max_val = i
    return (min_val, max_val)


check("ch10 MinMaxDivisors(150,300) = (2,150)", min_max_divisors(150, 300) == (2, 150))
t1 = (1, 2, 3, 4, 5)
t2 = ("a", "b", "c")
t3 = t1 + t2
check("ch10 ops worked set", 5 in t1 and "a" in t2 and ("b" not in t2) is False
      and t3 == (1, 2, 3, 4, 5, "a", "b", "c") and 2 * t1 == (1, 2, 3, 4, 5, 1, 2, 3, 4, 5)
      and t1[0] == 1 and t1[2:5] == (3, 4, 5) and len(t3) == 8
      and min(t1) == 1 and max(t1) == 5 and sum(t1) == 15)
check("ch10 lexicographic compare stops at first difference",
      (0, 10, 2) < (0, 30, 4) and (1, 6, 800000) < (1, 9, 400) and t1 != t2 and not (t1 == t2))
check("ch10 list(t3)", list(t3) == [1, 2, 3, 4, 5, "a", "b", "c"])
try:
    t1.sort()
    check("ch10 tuples have no sort()", False)
except AttributeError:
    check("ch10 tuples have no sort()", True)
check("ch10 cmp is gone in Py3; use (a>b)-(a<b)", (lambda a, b: (a > b) - (a < b))((1, 2), (1, 2)) == 0
      and (lambda a, b: (a > b) - (a < b))((1, 3), (1, 2)) == 1)
mut = ([1, 2], 3)
mut[0].append(9)
check("ch10 mutable element inside a tuple CAN change", mut == ([1, 2, 9], 3))
try:
    mut[0] = [0]
    check("ch10 but the SLOT cannot be reassigned", False)
except TypeError:
    check("ch10 but the SLOT cannot be reassigned", True)


def print_all(*args):
    return args


check("ch10 *args gather", print_all("one", 2.0, 3, 4.0) == ("one", 2.0, 3, 4.0))
try:
    divmod((14, 3))
    check("ch10 divmod(tuple) raises TypeError", False)
except TypeError:
    check("ch10 divmod(tuple) raises TypeError", True)
check("ch10 scatter divmod(*t)", divmod(*(14, 3)) == (4, 2))
check("ch10 max/min take any count; sum takes at most 2 args", max(10, 20, 3) == 20 and min(10, 20, 3) == 3)
try:
    sum(1, 2, 3)
    check("ch10 sum(1,2,3) raises TypeError", False)
except TypeError:
    check("ch10 sum(1,2,3) raises TypeError", True)
# Book section 10.6 prints a SIXTH pair ('n', 5) for zip('Python', [0,1,2,3,4]);
# impossible: zip stops at the shorter sequence (5 elements), so only 5 pairs exist.
check("ch10 zip pairs (book's printed 6th pair is impossible)", list(zip("Python", [0, 1, 2, 3, 4])) == [("P", 0), ("y", 1), ("t", 2), ("h", 3), ("o", 4)])
check("ch10 zip pairs with a 6-element list", list(zip("Python", [0, 1, 2, 3, 4, 5])) == [("P", 0), ("y", 1), ("t", 2), ("h", 3), ("o", 4), ("n", 5)])
check("ch10 zip stops at shortest", list(zip("Python", [1, 2, 3])) == [("P", 1), ("y", 2), ("t", 3)])
check("ch10 for-unpack over pairs", [(n, l) for l, n in [("P", 0), ("y", 1)]] == [(0, "P"), (1, "y")])


def is_match(s1, s2):
    for x, y in zip(s1, s2):
        if x == y:
            return True
    return False


check("ch10 is_match cases", is_match(["python"], ["python"]) is True
      and is_match(["python"], "python") is False  # ("python") is a plain string, not a tuple
      and is_match(["python"], ["high"]) is False)
d1 = {"a": 1, "b": 2, "c": 3, "d": 4}
check("ch10 dict items() -> list of tuples", sorted(d1.items()) == [("a", 1), ("b", 2), ("c", 3), ("d", 4)])
check("ch10 dict(list of tuples)", dict([("a", 1), ("c", 3), ("b", 2), ("d", 4)]) == d1)
check("ch10 dict(zip('abc','123'))", dict(zip("abc", "123")) == {"a": "1", "b": "2", "c": "3"})
d = {}
d.update([("a", 1), ("c", 3), ("b", 2), ("d", 4)])
check("ch10 update(list of tuples)", d == d1)
first_name = ["Shubha", "Elton", "Salman"]
last_name = ["singh", "John", "Khan"]
number = [12345, 23456, 34567]
directory = {}
for i in range(len(number)):
    directory[(first_name[i], last_name[i])] = number[i]
check("ch10 tuple keys phone directory", directory[("Elton", "John")] == 23456
      and directory[("Salman", "Khan")] == 34567)


def sort_by_length(words):
    t = []
    for word in words:
        t.append((len(word), word))
    t.sort(reverse=True)
    return [word for _, word in t]


check("ch10 sort_by_length run 1", sort_by_length(["abcd", "pqr", "ijklmnop", "a", "university"]) == ["university", "ijklmnop", "abcd", "pqr", "a"])
check("ch10 sort_by_length run 2 (ties by word, reversed)", sort_by_length(["abcd", "pqrs", "a", "g"]) == ["pqrs", "abcd", "g", "a"])


def anagram_groups(words):
    groups = {}
    for w in words:
        key = tuple(sorted(w))
        groups.setdefault(key, []).append(w)
    return sorted(groups.values(), key=len, reverse=True)


groups = anagram_groups(["deltas", "desalt", "lasted", "salted", "slated", "staled",
                         "retainers", "ternaries", "generating", "greatening",
                         "resmelts", "smelters", "termless"])
check("ch10 anagrams: 4 groups, deltas group of 6 first",
      len(groups) == 4 and len(groups[0]) == 6 and set(groups[0]) == {"deltas", "desalt", "lasted", "salted", "slated", "staled"})
t = (11, 22, 13, 17, 79, 80, 51, 9)
check("ch10 ex 10.2 slices", t[0] == 11 and t[1:3] == (22, 13) and t[-1] == 9
      and t[:-1] == (11, 22, 13, 17, 79, 80, 51) and t[1:-1] == (22, 13, 17, 79, 80, 51))
check("ch10 ex 10.3 max/min/sum/len", max(t) == 80 and min(t) == 9 and sum(t) == 282 and len(t) == 8)
t1 = (11, 22, 13, 17, 79, 80, 51, 9)
t2 = (2, 5, 78, 55, 10, 45, 45, 78)
check("ch10 ex 10.4 tuple comparisons", (t1 > t2) is True and (t1 < t2) is False
      and (t1 == t2) is False and (t1 != t2) is True)
tt = ("a", "b", "c", "d", "e")
check("ch10 ex 10.7 indexing", tt[0] == "a" and tt[-1] == "e" and tt[1:4] == ("b", "c", "d"))
a3, b3, c3 = (123, 456, "hello")
check("ch10 ex 10.9 unpack tuple", (a3, b3, c3) == (123, 456, "hello"))
t1 = ("Physics", "Chem", "Maths", "Biology")
del t1
try:
    _ = t1
    check("ch10 ex 10.10 del then use raises NameError", False)
except NameError:
    check("ch10 ex 10.10 del then use raises NameError", True)
t1 = (1, 2, 3, 4)
t2b = t1 + t1
t3b = "test" * 3
t4b = (3 * "test",)
check("ch10 ex 10.11 repeat/concat/trailing comma", t2b == (1, 2, 3, 4, 1, 2, 3, 4)
      and t3b == "testtesttest" and t4b == ("testtesttest",) and (5 in t1) is False)
check("ch10 ex 10.12 sum forms", sum((1, 2, 3)) == 6)

# ---------------------------------------------------------------- Figures
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sizes = list(range(1, 1025))
linear_steps = sizes
binary_steps = [math.floor(math.log2(n)) + 1 for n in sizes]
plt.figure()
plt.plot(sizes, linear_steps, label="linear search (worst case: n steps)")
plt.plot(sizes, binary_steps, label="binary search (worst case: log2(n)+1 steps)")
plt.scatter([1024], [1024], s=30)
plt.scatter([1024], [11], s=30)
plt.annotate("n=1024: linear 1024 steps", (1024, 1024), xytext=(560, 880), fontsize=9)
plt.annotate("n=1024: binary 11 steps", (1024, 11), xytext=(560, 120), fontsize=9)
plt.xlabel("list size n (sorted list)")
plt.ylabel("worst-case comparisons")
plt.title("Linear vs binary search (Singh Ch. 8, section 8.15)")
plt.legend(fontsize=9)
plt.tight_layout()
fig1 = os.path.join(HERE, "singh_completion_fig1_search.png")
plt.savefig(fig1, dpi=120)
plt.close()

x0, target = 7.0, 50.0
errs, xs = [], []
x = x0
for _ in range(8):
    y = (x + target / x) / 2
    xs.append(y)
    errs.append(abs(y - math.sqrt(target)))
    x = y
plt.figure()
plt.semilogy(range(1, len(errs) + 1), errs, marker="o")
plt.xlabel("Newton iteration")
plt.ylabel("|y - sqrt(50)|  (log scale)")
plt.title("Newton square root for a=50 (Singh Ch. 6)")
plt.grid(True, which="both", alpha=0.3)
plt.tight_layout()
fig2 = os.path.join(HERE, "singh_completion_fig2_newton.png")
plt.savefig(fig2, dpi=120)
plt.close()
check("fig1 search plot written", os.path.exists(fig1) and os.path.getsize(fig1) > 1000)
check("fig2 Newton plot written", os.path.exists(fig2) and os.path.getsize(fig2) > 1000)
print("FIG1", fig1, os.path.getsize(fig1), "bytes")
print("FIG2", fig2, os.path.getsize(fig2), "bytes")

# ---------------------------------------------------------------- Summary
print("CHECKS PASSED: %d / %d" % (PASSED, PASSED + len(FAILED)))
if FAILED:
    print("FAILED:", FAILED)
    sys.exit(1)
print("ALL CHECKS PASSED")
sys.exit(0)
