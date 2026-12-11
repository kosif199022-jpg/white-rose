"""Verified code for the OpenStax Introduction to Python Programming lesson.
Every check below was executed; all must pass. Run: python3 introduction_to_python_programming.py
"""
import math
import os
import tempfile

# --- Example 1: types, precedence, float round-off, // and % (Rules 2, 5, 6) ---
assert 1 + 2 * 3 == 7 and (1 + 2) * 3 == 9          # precedence (book Table 1.4)
assert 2 ** 4 == 16 and -4 ** 2 == -16              # ** binds tighter than unary -
assert 7 / 4 == 1.75 and 7 // 4 == 1 and 7 % 4 == 3
assert abs((0.1 + 0.2) - 0.3) > 0                   # float round-off: never == on floats
assert round(0.1 + 0.2, 1) == 0.3
assert int("32") == 32 and float("12.0") == 12.0 and str(10) == "10"
assert type(1) is int and type(2.0) is float and type("32") is str
assert "1" + "0" == "10" and "Ha" * 3 == "HaHaHa"   # string +/* are concat/repeat
print("ex1 types/precedence/floats OK")

# --- Example 2: while needs progress; for over containers; range end-exclusive (Rules 16, 17) ---
fib = [1, 1]
while fib[-1] + fib[-2] < 20:                        # book Fibonacci example, Ch.5
    fib.append(fib[-1] + fib[-2])
assert fib == [1, 1, 2, 3, 5, 8, 13]
assert list(range(4)) == [0, 1, 2, 3]               # end-exclusive
assert list(range(1, 7, 2)) == [1, 3, 5]
assert [c for c in "A string"] and sum(1 for _ in "A string") == 8
evens = [n for n in range(1, 21) if n % 2 == 0]
assert evens == [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
print("ex2 loops/range OK:", fib)

# --- Example 3: functions, scope, keyword args, module-style conversions (Rules 19, 21, 22) ---
def cel2fah(c):
    """Celsius to Fahrenheit (book Ch.7 conversion module)."""
    return 9 / 5 * c + 32

def km2mi(km, *, rounded=1):
    """Kilometres to miles; keyword-only precision."""
    return round(km / 1.60934, rounded)

assert cel2fah(0) == 32 and cel2fah(20) == 68
assert km2mi(180) == 111.8
assert km2mi(180, rounded=0) == 112.0

def scope_demo():
    x = "local"          # local shadows, does not touch the global
    return x

x = "global"
assert scope_demo() == "local" and x == "global"
assert math.sqrt(25) == 5.0 and math.pi > 3.14
print("ex3 functions/scope OK")

# --- Example 4: dicts, comprehensions, classes, inheritance, recursion (Rules 25, 27-30) ---
prices = {"apple": 2, "banana": 3, "orange": 4}
assert prices["banana"] == 3 and prices.get("pineapple", -1) == -1
assert list(prices.keys()) == ["apple", "banana", "orange"]
prices["pineapple"] = 1
assert prices.pop("banana") == 3 and "banana" not in prices
squares = {n: n * n for n in range(5)}               # dict comprehension
assert squares == {0: 0, 1: 1, 2: 4, 3: 9, 4: 16}
assert sorted([3, 1, 2], reverse=True) == [3, 2, 1]


class Plant:
    def __init__(self, name):
        self.name = name

    def describe(self):
        return f"a plant called {self.name}"


class Daffodil(Plant):                               # is-a: Daffodil is a Plant
    def describe(self):
        return "a daffodil, " + super().describe()


d = Daffodil("Sunny")
assert isinstance(d, Plant) and d.describe() == "a daffodil, a plant called Sunny"


def binary_search(lst, low, high, key):              # book Example 12.3
    if high >= low:
        mid = (high + low) // 2
        if lst[mid] == key:
            return mid
        if key > lst[mid]:
            return binary_search(lst, mid + 1, high, key)
        return binary_search(lst, low, mid - 1, key)
    return "Not found"


in_list = [1, 3, 13, 16, 19, 22, 27, 32, 48, 66, 78, 99, 111, 122]
assert binary_search(in_list, 0, len(in_list) - 1, 48) == 8
assert binary_search(in_list, 0, len(in_list) - 1, 86) == "Not found"

moves = []
def three_towers(n, src, dst, tmp):
    if n == 1:
        moves.append((1, src, dst))
        return
    three_towers(n - 1, src, tmp, dst)
    moves.append((n, src, dst))
    three_towers(n - 1, tmp, dst, src)

three_towers(3, "t1", "t3", "t2")
assert len(moves) == 7 == 2 ** 3 - 1                 # book: 3 rings -> 7 moves
print("ex4 dicts/classes/recursion OK:", moves[0], "...", len(moves), "moves")

# --- Example 5: files (r/w/a, close, CSV) + NumPy/Pandas mini-EDA (Rules 31, 32) ---
with tempfile.TemporaryDirectory() as td:
    path = os.path.join(td, "scores.csv")
    with open(path, "w") as f:                       # 'w' creates/overwrites
        f.write("name,score\nEmma,15\nGireeja,28\nSophia,22\n")
    with open(path) as f:
        lines = f.readlines()
    assert lines[0].strip() == "name,score" and len(lines) == 4
    with open(path, "a") as f:                       # 'a' appends, keeps old content
        f.write("Omar,31\n")
    with open(path) as f:
        assert f.read().count("\n") == 5

    import numpy as np
    import pandas as pd

    arr = np.array([[1, 2], [3, 4]])
    assert (2 * arr == np.array([[2, 4], [6, 8]])).all()   # book Ch.15 Q4 answer (b)
    assert np.zeros((2, 3)).shape == (2, 3)
    df = pd.read_csv(path)
    assert list(df.columns) == ["name", "score"] and len(df) == 4
    assert df["score"].mean() == 24.0 and df["score"].max() == 31
    assert df.sort_values("score").iloc[0]["name"] == "Emma"
    print("ex5 files/numpy/pandas OK: mean score =", df["score"].mean())

print("ALL CHECKS PASSED")
