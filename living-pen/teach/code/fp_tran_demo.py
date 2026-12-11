"""fp_tran_demo.py — companion code for the Living Pen lesson
"The Art of Functional Programming" (Minh Quang Tran, 2022).

Own code, written for this lesson (not copied from the book).
Executable functional procedures in Python: pure-function pipelines,
currying, composition, Maybe/Either, lazy generators, recursion,
map/filter/fold/zip, streams, and a small JSON ADT.

Run:  python3 fp_tran_demo.py
"""

from functools import reduce
from itertools import islice
from typing import Callable, Iterable, Iterator, Optional, TypeVar

A = TypeVar("A")
B = TypeVar("B")
C = TypeVar("C")

# ----------------------------------------------------------------------
# 1. Pure functions and composition (Ch. 1-3 of the book)
# ----------------------------------------------------------------------

def compose(f: Callable[[B], C], g: Callable[[A], B]) -> Callable[[A], C]:
    """(f . g) x == f(g(x)) — composition, applied right to left."""
    return lambda x: f(g(x))


def pipe(value, *funcs):
    """Data flowing left to right: x |> f |> g."""
    result = value
    for f in funcs:
        result = f(result)
    return result


def inc(x: int) -> int:
    return x + 1


def double(x: int) -> int:
    return x * 2


def square(x: int) -> int:
    return x * x


# ----------------------------------------------------------------------
# 2. Currying and partial application (Ch. 3.3)
# ----------------------------------------------------------------------

def curry2(f: Callable[[A, B], C]) -> Callable[[A], Callable[[B], C]]:
    """Turn a two-argument function into a chain of one-argument functions."""
    return lambda a: lambda b: f(a, b)


def add(a: int, b: int) -> int:
    return a + b


curried_add = curry2(add)
add_one = curried_add(1)          # partial application: (+) 1 in OCaml
times_two = curry2(lambda a, b: a * b)(2)


# ----------------------------------------------------------------------
# 3. Recursion: naive vs tail-recursive (Ch. 3.4)
# ----------------------------------------------------------------------

def sum_naive(n: int) -> int:
    """n + sum(n-1); builds a chain of deferred additions."""
    if n <= 0:
        return 0
    return n + sum_naive(n - 1)


def sum_tail(n: int) -> int:
    """Tail-recursive in shape: the accumulator carries the running sum,
    and the recursive call is the last thing the function does.
    Python has NO tail-call optimization (the book §3.4.3 notes most
    non-functional languages do not), so the tail recursion is written
    here as the loop it compiles to in OCaml — same state transition,
    constant stack. A genuinely recursive version would hit Python's
    recursion limit at ~1000 calls."""
    s, c = 0, 1
    while c <= n:
        s, c = s + c, c + 1
    return s


def fib_fast(n: int) -> int:
    """Iterative (tail-recursive) Fibonacci — only the last two values
    are needed at any point, so fib 60 is instant."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# ----------------------------------------------------------------------
# 4. Higher-order functions: accumulate, map, filter, fold, zip (Ch. 3.5, 5)
# ----------------------------------------------------------------------

def accumulate(combiner, init, term, m: int, n: int):
    """The book's general accumulator: sum and product are special cases."""
    if m > n:
        return init
    return combiner(term(m), accumulate(combiner, init, term, m + 1, n))


def fold_right(f, init, xs):
    """fold_right replaces [] with init and :: with f."""
    if not xs:
        return init
    return f(xs[0], fold_right(f, init, xs[1:]))


def fold_left(f, acc, xs):
    """Tail-recursive fold, left to right."""
    if not xs:
        return acc
    return fold_left(f, f(acc, xs[0]), xs[1:])


def zip_with(f, xs, ys):
    if not xs or not ys:
        return []
    return [f(xs[0], ys[0])] + zip_with(f, xs[1:], ys[1:])


def diffs(xs):
    """Differences of adjacent elements: zip the tail with the list."""
    return zip_with(lambda a, b: a - b, xs[1:], xs)


def is_ascending(xs) -> bool:
    """True when every adjacent pair is non-decreasing."""
    if not xs:
        return True
    return all(a <= b for a, b in zip(xs, xs[1:]))


# ----------------------------------------------------------------------
# 5. Maybe and Either — the book's option / either types (Ch. 4.4)
# ----------------------------------------------------------------------

class Maybe:
    """option type: None | Some x. map lifts a function into the box."""

    def __init__(self, value=None, present: bool = False):
        self._value = value
        self._present = present

    @classmethod
    def some(cls, value):
        return cls(value, True)

    @classmethod
    def none(cls):
        return cls()

    def map(self, f):
        return Maybe.some(f(self._value)) if self._present else Maybe.none()

    def bind(self, f):
        """Monadic bind: f returns a Maybe; None short-circuits."""
        return f(self._value) if self._present else Maybe.none()

    def get_or(self, default):
        return self._value if self._present else default

    def __eq__(self, other):
        return (isinstance(other, Maybe)
                and self._present == other._present
                and self._value == other._value)

    def __repr__(self):
        return f"Some({self._value!r})" if self._present else "None"


class Either:
    """either type: Left error | Right value. map touches Right only."""

    def __init__(self, value, is_right: bool):
        self._value = value
        self._is_right = is_right

    @classmethod
    def right(cls, value):
        return cls(value, True)

    @classmethod
    def left(cls, error):
        return cls(error, False)

    def map(self, f):
        return Either.right(f(self._value)) if self._is_right else self

    def bind(self, f):
        """Monadic bind: Left short-circuits, carrying the error along."""
        return f(self._value) if self._is_right else self

    def __eq__(self, other):
        return (isinstance(other, Either)
                and self._is_right == other._is_right
                and self._value == other._value)

    def __repr__(self):
        side = "Right" if self._is_right else "Left"
        return f"{side}({self._value!r})"


def safe_div(a: int, b: int) -> Either:
    if b != 0:
        return Either.right(a // b)
    return Either.left("Division by zero")


def list_max(xs):
    """Maximum of a list, or None for the empty list (book §4.4.3)."""
    if not xs:
        return Maybe.none()
    return Maybe.some(reduce(max, xs))


# ----------------------------------------------------------------------
# 6. Lazy evaluation and streams (Ch. 6.2)
# ----------------------------------------------------------------------

class Lazy:
    """A thunk with memoization: forced once, cached afterwards."""

    def __init__(self, thunk: Callable[[], A]):
        self._thunk = thunk
        self._forced = False
        self._value = None
        self.forces = 0

    def force(self) -> A:
        if not self._forced:
            self.forces += 1
            self._value = self._thunk()
            self._forced = True
        return self._value


def naturals_from(n: int) -> Iterator[int]:
    """Infinite stream of naturals — a generator, evaluated on demand."""
    while True:
        yield n
        n += 1


def stream_map(f, stream: Iterable) -> Iterator:
    for x in stream:
        yield f(x)


def stream_filter(p, stream: Iterable) -> Iterator:
    for x in stream:
        if p(x):
            yield x


def stream_take(n: int, stream: Iterable):
    return list(islice(stream, n))


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def first_prime_greater_equal(n: int) -> int:
    """Incremental search: the stream stops producing once a prime is found."""
    return next(stream_filter(is_prime, naturals_from(n)))


def fibs() -> Iterator[int]:
    """Infinite Fibonacci stream: each new value is the sum of the
    previous two (self-referential, like the book's OCaml definition)."""
    a, b = 1, 1
    while True:
        yield a
        a, b = b, a + b


def merge(s1: Iterator, s2: Iterator) -> Iterator:
    """Alternate elements of two streams (book challenge 6.3.2)."""
    while True:
        yield next(s1)
        yield next(s2)


# ----------------------------------------------------------------------
# 7. Algebraic data types: shapes, trees, JSON (Ch. 4, 7.2)
# ----------------------------------------------------------------------

class Shape:
    """Base of the shape ADT: Circle | Rectangle | ComplexShape."""


class Circle(Shape):
    def __init__(self, r: float):
        self.r = r


class Rectangle(Shape):
    def __init__(self, w: float, h: float):
        self.w, self.h = w, h


class ComplexShape(Shape):
    def __init__(self, shapes):
        self.shapes = shapes


def area(s: Shape) -> float:
    """Pattern matching by constructor: one clause per shape kind."""
    if isinstance(s, Circle):
        return 3.14 * s.r * s.r
    if isinstance(s, Rectangle):
        return s.w * s.h
    if isinstance(s, ComplexShape):
        return sum(area(child) for child in s.shapes)
    raise TypeError("unknown shape")


class Tree:
    """'a bin_tree = Leaf | Node of tree * value * tree."""


class Leaf(Tree):
    pass


class Node(Tree):
    def __init__(self, left: Tree, value, right: Tree):
        self.left, self.value, self.right = left, value, right


def fold_tree(f, init, t: Tree):
    """Replace Leaf with init and Node with f."""
    if isinstance(t, Leaf):
        return init
    return f(fold_tree(f, init, t.left), t.value, fold_tree(f, init, t.right))


def tree_to_list(t: Tree):
    return fold_tree(lambda l, x, r: [x] + l + r, [], t)


# JSON as an algebraic data type (book §7.2.1)
class Json:
    pass


class JNull(Json):
    pass


class JString(Json):
    def __init__(self, s: str):
        self.s = s


class JInt(Json):
    def __init__(self, i: int):
        self.i = i


class JFloat(Json):
    def __init__(self, f: float):
        self.f = f


class JBool(Json):
    def __init__(self, b: bool):
        self.b = b


class JArray(Json):
    def __init__(self, items):
        self.items = items


class JObject(Json):
    def __init__(self, pairs):
        self.pairs = pairs  # list of (key, Json)


def json_to_string(js: Json) -> str:
    if isinstance(js, JNull):
        return ""
    if isinstance(js, JString):
        return f'"{js.s}"'
    if isinstance(js, JInt):
        return str(js.i)
    if isinstance(js, JFloat):
        return str(js.f)
    if isinstance(js, JBool):
        return "true" if js.b else "false"
    if isinstance(js, JArray):
        return "[" + ",".join(json_to_string(x) for x in js.items) + "]"
    if isinstance(js, JObject):
        return "{" + ",".join(
            f'"{k}":{json_to_string(v)}' for k, v in js.pairs) + "}"
    raise TypeError("unknown json")


def member(field: str, js: Json) -> Json:
    """Extract a field from a JSON object; Null for anything else."""
    if isinstance(js, JObject):
        for k, v in js.pairs:
            if k == field:
                return v
    return JNull()


def json_array_map(f, js: Json) -> Json:
    if isinstance(js, JArray):
        return JArray([f(x) for x in js.items])
    raise TypeError("Not a JSON array")


def json_array_filter(p, js: Json) -> Json:
    if isinstance(js, JArray):
        return JArray([x for x in js.items if p(x)])
    raise TypeError("Not a JSON array")


MOVIE = JObject([
    ("title", JString("Godfather")),
    ("genre", JArray([JString("crime"), JString("drama")])),
    ("year", JInt(1972)),
    ("actors", JArray([
        JObject([("actor", JString("Marlon Brando")),
                 ("character", JString("Vito Corleone")),
                 ("is_major_character", JBool(True))]),
        JObject([("actor", JString("Al Pacino")),
                 ("character", JString("Michael Corleone")),
                 ("is_major_character", JBool(True))]),
        JObject([("actor", JString("Lenny Montana")),
                 ("character", JString("Luca Brasi")),
                 ("is_major_character", JBool(False))]),
    ])),
    ("is_on_netflix", JBool(True)),
])


# ----------------------------------------------------------------------
# 8. Dataflow pipeline on a product collection (Ch. 7.1)
# ----------------------------------------------------------------------

PRODUCTS = [
    {"name": "iPad", "type": "ELECTRONIC", "price": 800.0},
    {"name": "Pride and Prejudice", "type": "BOOK", "price": 10.0},
    {"name": "Mac Pro", "type": "ELECTRONIC", "price": 2000.0},
    {"name": "Smart TV", "type": "ELECTRONIC", "price": 500.0},
]


def total_electronics(products):
    """filter -> map -> fold, exactly the book's dataflow diagram."""
    return pipe(
        products,
        lambda ps: [p for p in ps if p["type"] == "ELECTRONIC"],
        lambda ps: [p["price"] for p in ps],
        lambda prices: fold_left(lambda acc, x: acc + x, 0.0, prices),
    )


# ----------------------------------------------------------------------
# Self-checks
# ----------------------------------------------------------------------

def main():
    # 1. composition and pipe
    assert compose(double, inc)(3) == 8            # inc then double
    assert pipe(3, inc, double) == 8
    assert pipe([1, 2, 3, 4], lambda xs: [x for x in xs if x % 2 == 0],
                lambda xs: [square(x) for x in xs],
                lambda xs: sum(xs)) == 20          # sum of even squares
    print("composition/pipe:", compose(double, inc)(3),
          pipe([1, 2, 3, 4], lambda xs: [x for x in xs if x % 2 == 0],
               lambda xs: [square(x) for x in xs], sum))

    # 2. currying / partial application
    assert add_one(10) == 11
    assert times_two(10) == 20
    assert curried_add(2)(3) == 5
    print("currying:", add_one(10), times_two(10))

    # 3. recursion
    assert sum_naive(100) == 5050
    assert sum_tail(1_000_000) == 500000500000
    assert fib_fast(60) == 1548008755920
    print("recursion: sum_tail(1e6) =", sum_tail(1_000_000),
          "fib(60) =", fib_fast(60))

    # 4. accumulate / fold / zip
    assert accumulate(lambda a, b: a + b, 0, lambda x: x, 1, 4) == 10
    assert accumulate(lambda a, b: a * b, 1, lambda x: x, 1, 4) == 24
    assert accumulate(lambda a, b: a + b, 0, lambda x: x * x * x, 1, 3) == 36
    assert fold_right(lambda x, acc: x - acc, 0, [1, 2, 3]) == 2   # 1-(2-(3-0))
    assert fold_left(lambda acc, x: acc - x, 0, [1, 2, 3]) == -6
    assert fold_right(lambda x, acc: x + acc, 0, [1, 2, 3, 4]) == 10
    assert zip_with(lambda a, b: a + b, [1, 2, 3], [4, 5, 6]) == [5, 7, 9]
    assert diffs([1, 9, 100, 37]) == [8, 91, -63]
    assert is_ascending([1, 1, 2]) and not is_ascending([3, 1, 2])
    print("fold/zip: fold_right(-) =", fold_right(lambda x, a: x - a, 0, [1, 2, 3]),
          "fold_left(-) =", fold_left(lambda a, x: a - x, 0, [1, 2, 3]),
          "diffs =", diffs([1, 9, 100, 37]))

    # 5. Maybe / Either
    assert Maybe.some(3).map(square) == Maybe.some(9)
    assert Maybe.none().map(square) == Maybe.none()
    assert list_max([1, 2, 3]) == Maybe.some(3)
    assert list_max([]) == Maybe.none()
    assert safe_div(5, 2) == Either.right(2)
    assert safe_div(5, 0) == Either.left("Division by zero")
    # bind chains: divide twice, error short-circuits
    chain = safe_div(100, 5).bind(lambda q: safe_div(q, 4))
    assert chain == Either.right(5)
    chain_bad = safe_div(100, 5).bind(lambda q: safe_div(q, 0))
    assert chain_bad == Either.left("Division by zero")
    # Maybe bind: safe head then square
    assert Maybe.some([1, 2]).bind(
        lambda xs: Maybe.some(xs[0]) if xs else Maybe.none()
    ).map(square) == Maybe.some(1)
    print("Maybe/Either:", list_max([1, 2, 3]), safe_div(5, 0), chain)

    # 6. lazy evaluation and streams
    calls = {"n": 0}

    def expensive():
        calls["n"] += 1
        return 42

    lazy_val = Lazy(expensive)
    assert calls["n"] == 0                       # not evaluated yet
    assert lazy_val.force() == 42
    assert lazy_val.force() == 42                # memoized: still 1 call
    assert calls["n"] == 1 and lazy_val.forces == 1
    assert stream_take(10, naturals_from(0)) == list(range(10))
    assert stream_take(10, stream_map(square, naturals_from(0))) == \
        [0, 1, 4, 9, 16, 25, 36, 49, 64, 81]
    assert first_prime_greater_equal(100) == 101
    assert stream_take(8, fibs()) == [1, 1, 2, 3, 5, 8, 13, 21]
    evens = stream_filter(lambda x: x % 2 == 0, naturals_from(0))
    odds = stream_filter(lambda x: x % 2 != 0, naturals_from(0))
    assert stream_take(10, merge(evens, odds)) == list(range(10))
    print("lazy/streams: first prime >= 100 =", first_prime_greater_equal(100),
          "fibs =", stream_take(8, fibs()),
          "merged =", stream_take(10, merge(
              stream_filter(lambda x: x % 2 == 0, naturals_from(0)),
              stream_filter(lambda x: x % 2 != 0, naturals_from(0)))))

    # 7. ADTs: shapes, trees, JSON
    shapes = ComplexShape([Circle(1.0), Rectangle(2.0, 3.0),
                           ComplexShape([Circle(4.0)])])
    assert abs(area(shapes) - 59.38) < 0.01
    tree = Node(Node(Leaf(), 2, Leaf()), 1,
                Node(Node(Leaf(), 4, Leaf()), 3, Leaf()))
    assert fold_tree(lambda l, x, r: l + x + r, 0, tree) == 10
    assert fold_tree(lambda l, x, r: l + 1 + r, 0, tree) == 4
    assert tree_to_list(tree) == [1, 2, 3, 4]
    assert json_to_string(member("title", MOVIE)) == '"Godfather"'
    assert json_to_string(member("year", MOVIE)) == "1972"
    assert json_to_string(member("missing", MOVIE)) == ""
    majors = json_array_filter(
        lambda obj: member("is_major_character", obj).b
        if isinstance(member("is_major_character", obj), JBool) else False,
        member("actors", MOVIE))
    assert len(majors.items) == 2
    print("ADTs: area =", round(area(shapes), 2),
          "tree sum =", fold_tree(lambda l, x, r: l + x + r, 0, tree),
          "title =", json_to_string(member("title", MOVIE)),
          "major actors =", len(majors.items))

    # 8. dataflow pipeline on products
    assert total_electronics(PRODUCTS) == 3300.0
    cheapest_two = sorted(PRODUCTS, key=lambda p: p["price"])[:2]
    assert [p["name"] for p in cheapest_two] == \
        ["Pride and Prejudice", "Smart TV"]
    print("dataflow: total electronics =", total_electronics(PRODUCTS),
          "cheapest two =", [p["name"] for p in cheapest_two])

    print("checks passed")


if __name__ == "__main__":
    main()
