"""Warm-up drills from 'Python for Absolute Beginners' (Theobald, 2021).

Covers: arithmetic + operator precedence, comments, variables & naming,
print/f-strings, basic + compound data types, indexing/slicing, methods,
functions, comparisons, if/elif/else, for/while loops, range, map/filter/lambda,
list comprehensions, and a tiny OOP taste (class + __init__ + inheritance).

Run: python3 python_absolute_beginners_warmup.py
All asserts must pass; any failure raises AssertionError.
"""

# --- 1) Arithmetic, precedence, parentheses -------------------------------
assert 2 + 1 == 3
assert 2 * 3 + 1 == 7          # multiplication before addition
assert (2 + 2) / 4 == 1.0
assert 10 % 3 == 1             # modulo = remainder
assert 10 // 3 == 3            # floor division drops the remainder
assert 2 ** 5 == 32            # exponent
# Book's investment challenge: $10,000 at 4% for 5 years
assert abs(10000 * 1.04 ** 5 - 12166.529024) < 0.01

# --- 2) Variables: = assigns, == compares; names are case-sensitive -------
tax_rate = 0.2
annual_income = 50000
assert tax_rate * annual_income == 10000.0
assert (2 + 2) == 4            # == asks a question, = stores a value
Data = "upper"
data = "lower"
assert Data != data            # case-sensitive: two different variables
savings = 10000
savings = 20000                # re-assigning overwrites the old value
assert savings == 20000

# --- 3) print, f-strings, \n and \t ----------------------------------------
name = "Mike"
assert f"Hello {name}" == "Hello Mike"
assert "Bank account:\n3000".splitlines() == ["Bank account:", "3000"]
assert "Bank account:\t3000".split("\t") == ["Bank account:", "3000"]

# --- 4) Basic types + type() + conversion ----------------------------------
assert type(8) is int
assert type(7.7) is float
assert type("31") is str       # "31" is text: no maths inside quotes
assert type(True) is bool
assert (1 == 2) is False
assert (1 < 3) is True
assert int("42") + 1 == 43
assert float(3) == 3.0
assert str(10000) + "!" == "10000!"
try:
    "price: " + 10000          # str + int -> TypeError (classic beginner bug)
    raise SystemExit("BUG: str + int should have raised TypeError")
except TypeError:
    pass

# --- 5) Compound types: list, tuple, dict, set ------------------------------
stocks = [["Apple", 150.0], ["Tesla", 250.0], ["Boeing", 200.0]]
assert stocks[1] == ["Tesla", 250.0]        # indexing starts at 0
assert stocks[-1] == ["Boeing", 200.0]      # negative index: from the end
assert stocks[0][1] == 150.0                # chained indexing into a nested list
assert stocks[0:2] == [["Apple", 150.0], ["Tesla", 250.0]]  # slice: end excluded
stocks[2][1] = 300                          # lists are mutable
assert stocks[2][1] == 300
stocks.append(["Coinbase", 297.64])
assert stocks[-1][0] == "Coinbase"
assert stocks.pop() == ["Coinbase", 297.64]
assert "Tesla" in [row[0] for row in stocks]
assert stocks.index(["Apple", 150.0]) == 0
assert [1, 2, 2, 3].count(2) == 2

coords = ("Amazon", 3, False)               # tuple: ordered, immutable
assert coords[0] == "Amazon" and coords[0:2] == ("Amazon", 3)
try:
    coords[0] = "eBay"                      # tuples refuse item assignment
    raise SystemExit("BUG: tuple assignment should have raised TypeError")
except TypeError:
    pass

capitals = {"Germany": "Berlin", "France": "Paris"}
assert capitals["Germany"] == "Berlin"      # lookup by key, not by position
capitals["Germany"] = "Frankfurt"           # update by key
assert capitals["Germany"] == "Frankfurt"
del capitals["France"]
assert list(capitals.keys()) == ["Germany"]
assert list(capitals.values()) == ["Frankfurt"]
nested = {"Germany": {"capital": "Berlin", "gdp": 4.0}}
assert nested["Germany"]["gdp"] == 4.0

tags = {"gold", "silver", "gold"}           # set: unique elements only
assert tags == {"gold", "silver"}
tags.add("copper")
assert len(tags) == 3
tags.add("gold")                            # duplicate silently ignored
assert len(tags) == 3
assert set([1, 1, 2, 2, 3]) == {1, 2, 3}    # set() de-duplicates a list

# --- 6) Methods vs functions -------------------------------------------------
assert "python".capitalize() == "Python"
assert "hello world".replace("world", "Python") == "hello Python"
assert "a b c".split() == ["a", "b", "c"]
assert "Hi #Python".split("#") == ["Hi ", "Python"]
assert "abc".upper() == "ABC" and "ABC".lower() == "abc"
assert ["gold", "iron", "silver"].index("silver") == 2
assert max([3, 1, 9]) == 9 and min([3, 1, 9]) == 1
assert len("hello") == 5 and len([1, 2]) == 2
assert round(11.36, 1) == 11.4 and round(11.36) == 11
assert sorted([3, 1, 2]) == [1, 2, 3]
assert sorted([3, 1, 2], reverse=True) == [3, 2, 1]

# --- 7) Strings: .format, f-string, indexing, slicing -----------------------
assert "Hello {}".format("Tom") == "Hello Tom"
assert "Hello {name}, you have {amount}".format(name="Tom", amount="$100") == \
    "Hello Tom, you have $100"
assert "{0} has {1}".format("Tom", "$100") == "Tom has $100"
word = "Tom"
assert word[1] == "o" and word[:2] == "To"   # strings are immutable sequences

# --- 8) Comparisons and Boolean logic ---------------------------------------
assert (5 > 3) is True and (5 <= 5) is True and (5 != 6) is True
assert ("China" < "Japan") is True           # strings compare alphabetically
assert (True and False) is False
assert (True or False) is True
assert (not True) is False
x = 4
assert (x > 3 and x < 5) is True

# --- 9) if / elif / else ------------------------------------------------------
def size_label(n):
    if n < 10:
        return "small"
    elif n < 100:
        return "medium"
    else:
        return "large"

assert size_label(5) == "small"
assert size_label(50) == "medium"
assert size_label(500) == "large"
assert ("even" if 6 % 2 == 0 else "odd") == "even"

# --- 10) Loops, range, enumerate, comprehensions ----------------------------
data = [1, 2, 3, 4]
squares = []
for num in data:
    squares.append(num ** 2)
assert squares == [1, 4, 9, 16]
assert [num ** 2 for num in data] == [1, 4, 9, 16]   # list comprehension
assert [(i, v) for i, v in enumerate(data)] == [(0, 1), (1, 2), (2, 3), (3, 4)]
assert list(range(0, 5)) == [0, 1, 2, 3, 4]          # range stops before the end
counted = 0
n = 1
while n < 4:                                          # while needs a way OUT
    counted += n
    n += 1                                            # forget this -> infinite loop
assert counted == 6

# --- 11) Own functions: def, return vs print, map/filter/lambda -------------
def greet(person):
    return "Hello " + person

assert greet("Oliver") == "Hello Oliver"

def sum_num(a, b):
    return a + b

assert sum_num(2, 3) == 5
assert sum_num("a", "b") == "ab"      # + concatenates strings, same function!

def double(var):
    return var * 2

assert list(map(double, [1, 2, 3])) == [2, 4, 6]
assert list(map(lambda v: v * 3, [1, 2, 3])) == [3, 6, 9]
assert list(filter(lambda v: v % 2 == 0, [1, 2, 3, 4])) == [2, 4]

# --- 12) Tiny OOP taste: class, __init__, self, inheritance, polymorphism ---
class Bike:
    def __init__(self, brand, price, year):
        self.brand = brand
        self.price = price
        self.year = year

    def describe(self):
        return f"{self.brand} ({self.year}) costs ${self.price}"

david_bike = Bike("Trek", 1000, 2010)
sally_bike = Bike("Giant", 800, 2015)
assert david_bike.describe() == "Trek (2010) costs $1000"
assert sally_bike.brand == "Giant"

class ElectricBike(Bike):              # child inherits everything from Bike
    def __init__(self, brand, price, year, battery_kwh):
        super().__init__(brand, price, year)
        self.battery_kwh = battery_kwh

    def describe(self):                # same method name, different behaviour
        return f"{self.brand} e-bike, {self.battery_kwh} kWh"

e = ElectricBike("Trek", 2500, 2021, 0.5)
assert e.describe() == "Trek e-bike, 0.5 kWh"   # polymorphism in one line
assert isinstance(e, Bike)

print("ALL WARM-UP ASSERTIONS PASSED")
