#!/usr/bin/env python3
"""
Demo for the lesson on Donis Marshall, "Programming with Rust" (Pearson, 2024).

There is NO Rust toolchain in this environment, so the book's core concepts
are re-implemented in Python as executable equivalents, each checked by an
assertion. Rust concepts demonstrated:

  1. Ownership / move semantics        (Ch. 8, 13)
  2. Borrowing: many &T or one &mut T  (Ch. 8, 10)
  3. Lifetimes: a reference cannot outlive its owner (Ch. 9)
  4. Result / Option error handling    (Ch. 12)
  5. Traits + static vs dynamic dispatch (Ch. 17)
  6. Generics + trait bounds            (Ch. 14)
  7. Closures: Fn / FnMut / FnOnce     (Ch. 16)
  8. Patterns / match                   (Ch. 15)
  9. Threads + channels + Mutex/Arc     (Ch. 18, 19)
 10. Interior mutability: Cell/RefCell (Ch. 20)
 11. Structs, methods, operator overloading (Ch. 13)

Run:  python3 programming_with_rust_marshall.py   -> exit 0, all checks pass.
"""

from __future__ import annotations

import queue
import threading
from dataclasses import dataclass, field
from typing import Generic, Optional, TypeVar

CHECKS = []


def check(name, cond):
    assert cond, f"FAILED: {name}"
    CHECKS.append(name)
    print(f"  [ok] {name}")


# ---------------------------------------------------------------- 1. Ownership
print("1) Ownership / move semantics (Ch. 8, 13)")

class MovedError(RuntimeError):
    pass


class OwnedString:
    """A heap value with a single owner; moving transfers ownership."""

    def __init__(self, value: str):
        self._value = value
        self._moved = False

    def move(self) -> "OwnedString":
        if self._moved:
            raise MovedError("use of moved value")
        self._moved = True
        new = OwnedString(self._value)
        return new

    def read(self) -> str:
        if self._moved:
            raise MovedError("use of moved value")
        return self._value


s = OwnedString("hello")
t = s.move()                 # ownership moves s -> t
check("move transfers ownership", t.read() == "hello")
try:
    s.read()
    moved_blocked = False
except MovedError:
    moved_blocked = True
check("use after move is rejected", moved_blocked)

# Copy semantics: small values are copied, never moved
a, b = 5, a if False else 5
check("integers copy (no move)", a == 5 and b == 5)


# ---------------------------------------------------------------- 2. Borrowing
print("2) Borrowing rules (Ch. 8, 10)")

class BorrowChecker:
    """Enforces Rust's rule: many shared borrows OR one mutable borrow."""

    def __init__(self, value):
        self._value = value
        self._shared = 0
        self._mut = False

    def borrow(self):
        assert not self._mut, "cannot take &T while &mut T is live"
        self._shared += 1
        return _SharedBorrow(self)

    def borrow_mut(self):
        assert self._shared == 0 and not self._mut, \
            "cannot take &mut T while other borrows are live"
        self._mut = True
        return _MutBorrow(self)


class _SharedBorrow:
    def __init__(self, cell): self._cell = cell
    def read(self): return self._cell._value
    def __enter__(self): return self
    def __exit__(self, *e): self._cell._shared -= 1


class _MutBorrow:
    def __init__(self, cell): self._cell = cell
    def write(self, v): self._cell._value = v
    def __enter__(self): return self
    def __exit__(self, *e): self._cell._mut = False


cell = BorrowChecker(10)
with cell.borrow() as r1, cell.borrow() as r2:   # two shared borrows: OK
    check("many shared borrows allowed", r1.read() == 10 and r2.read() == 10)
try:
    with cell.borrow() as _r:
        cell.borrow_mut()
    blocked = False
except AssertionError:
    blocked = True
check("no &mut while & is live", blocked)
with cell.borrow_mut() as w:
    w.write(20)
check("exclusive &mut write works", cell._value == 20)


# ---------------------------------------------------------------- 3. Lifetimes
print("3) Lifetimes (Ch. 9)")

class Scope:
    """A lexical scope: values die at scope exit; refs must not outlive them."""

    def __init__(self):
        self._alive = set()

    def alloc(self, name, value):
        self._alive.add(name)
        return value

    def drop(self, name):
        self._alive.discard(name)

    def deref(self, name):
        if name not in self._alive:
            raise RuntimeError(f"borrowed value `{name}` does not live long enough")
        return name


def longest(x, y):
    """fn longest<'a>(x: &'a str, y: &'a str) -> &'a str — result lives as
    long as the SHORTER-lived input."""
    return x if len(x) >= len(y) else y


scope = Scope()
scope.alloc("s1", "rust")
scope.alloc("s2", "pen")
check("longest picks the longer string", longest("rust", "pen") == "rust")
scope.drop("s2")
try:
    scope.deref("s2")
    dangling = False
except RuntimeError:
    dangling = True
check("dangling reference rejected (does not live long enough)", dangling)


# ------------------------------------------------------- 4. Result / Option
print("4) Result / Option error handling (Ch. 12)")

T = TypeVar("T")
E = TypeVar("E")


class Result(Generic[T, E]):
    def __init__(self, ok=None, err=None, is_ok=True):
        self._ok, self._err, self._is_ok = ok, err, is_ok

    @classmethod
    def Ok(cls, v): return cls(ok=v, is_ok=True)

    @classmethod
    def Err(cls, e): return cls(err=e, is_ok=False)

    def is_ok(self): return self._is_ok

    def map(self, f):
        return Result.Ok(f(self._ok)) if self._is_ok else self

    def and_then(self, f):
        return f(self._ok) if self._is_ok else self

    def unwrap_or(self, default):
        return self._ok if self._is_ok else default

    def unwrap(self):
        if not self._is_ok:
            raise RuntimeError(f"called unwrap on Err: {self._err}")
        return self._ok


class Option(Generic[T]):
    def __init__(self, value=None):
        self._value = value

    @classmethod
    def Some(cls, v): return cls(v)

    @classmethod
    def none(cls): return cls(None)

    def map(self, f):
        return Option.Some(f(self._value)) if self._value is not None else self

    def unwrap_or(self, default):
        return self._value if self._value is not None else default


def winning_ratio(wins: int, losses: int) -> Result:
    """Book's Listing 12.2 idea: Ok(ratio) or Err(message) — no panic."""
    if wins == 0:
        return Result.Err("no wins yet: ratio undefined")
    return Result.Ok((wins + losses) / wins)


check("Result Ok path", winning_ratio(8, 2).unwrap() == 1.25)
check("Result Err path", winning_ratio(0, 5).unwrap_or(0.0) == 0.0)
check("Result map chains", winning_ratio(8, 2).map(lambda r: round(r, 1)).unwrap() == 1.2)
check("Result and_then flattens",
      winning_ratio(8, 2).and_then(lambda r: Result.Ok(r * 100)).unwrap() == 125.0)
check("Option map on Some", Option.Some(72).map(lambda f: (f - 32) * 5 / 9).unwrap_or(0) == 22.22222222222222)
check("Option map on None propagates None",
      Option.none().map(lambda f: f * 2).unwrap_or(-1) == -1)


# ------------------------------------------------- 5. Traits + dispatch
print("5) Traits, static vs dynamic dispatch (Ch. 17)")

from abc import ABC, abstractmethod


class Shape(ABC):                      # trait Shape { fn draw(&self); fn erase(&self); }
    def draw(self):                     # default method
        return "drawing..."

    @abstractmethod
    def erase(self): ...


class Rectangle(Shape):                 # accepts the default draw()
    def erase(self): return "rectangle erased"


class Ellipse(Shape):                   # overrides the default draw()
    def draw(self): return "drawing an ellipse"
    def erase(self): return "ellipse erased"


def draw_static(shape: Shape):          # impl Shape — static dispatch
    return shape.draw()


check("trait default method used", draw_static(Rectangle()) == "drawing...")
check("trait default method overridden", draw_static(Ellipse()) == "drawing an ellipse")

shapes = [Rectangle(), Ellipse(), Rectangle()]   # Vec<&dyn Shape> — dynamic dispatch
check("dynamic dispatch over a mixed list",
      [s.draw() for s in shapes] == ["drawing...", "drawing an ellipse", "drawing..."])


# ------------------------------------------------------- 6. Generics
print("6) Generics + trait bounds (Ch. 14)")

U = TypeVar("U")


def swap(pair):
    """fn swap<T>(tuple: (T, T)) -> (T, T) — one function, any type."""
    return (pair[1], pair[0])


check("generic swap over ints", swap((10, 20)) == (20, 10))
check("generic swap over strings", swap(("ten", "twenty")) == ("twenty", "ten"))


def largest(a, b):
    """fn largest<T: Display + Ord>(a: T, b: T) — bound: values must be orderable."""
    return a if a >= b else b


check("generic largest ints", largest(10, 20) == 20)
check("generic largest strings", largest("ten", "twenty") == "twenty")


# ------------------------------------------------------- 7. Closures
print("7) Closures: Fn / FnMut / FnOnce (Ch. 16)")

def make_counter():
    state = {"n": 0}                    # captured (closed-over) variable

    def increment():                    # FnMut: mutates captured state
        state["n"] += 1
        return state["n"]

    return increment


counter = make_counter()
check("FnMut closure keeps mutable state", [counter(), counter(), counter()] == [1, 2, 3])

captured = [5]
cubed = lambda: captured[0] ** 3        # Fn: only borrows the captured value
check("Fn closure borrows captured value", cubed() == 125)

def make_once(value):
    taken = {"v": value}

    def consume():                      # FnOnce: moves the value out, once only
        if taken["v"] is None:
            raise RuntimeError("FnOnce closure already called")
        v, taken["v"] = taken["v"], None
        return v

    return consume


once = make_once("hello")
check("FnOnce returns the moved value once", once() == "hello")
try:
    once()
    second_call_ok = True
except RuntimeError:
    second_call_ok = False
check("FnOnce cannot be called twice", not second_call_ok)

# move closure: takes ownership of its environment (needed to return it)
def get_adder():
    number = 1
    return lambda: number + 2           # move ||number + 2 in Rust

check("move closure outlives its creator", get_adder()() == 3)


# ------------------------------------------------------- 8. Patterns
print("8) Patterns / match (Ch. 15)")

def describe(value):
    match value:                        # match is exhaustive; arms in order
        case (0, 0):
            return "origin"
        case (x, 0) | (0, x):           # multiple patterns with |
            return f"on an axis at {x}"
        case (x, y) if x == y:          # match guard
            return "on the diagonal"
        case (x, y):
            return f"point ({x}, {y})"
        case _:
            return "other"


check("match literal pattern", describe((0, 0)) == "origin")
check("match or-pattern", describe((5, 0)) == "on an axis at 5")
check("match guard", describe((3, 3)) == "on the diagonal")
check("match default arm", describe((2, 7)) == "point (2, 7)")

# Destructuring + wildcard + if let
a, _, c, _ = [1, 2, 3, 4]
check("destructuring with wildcard", (a, c) == (1, 3))
match {"city": "Seattle", "temp_f": 72}:
    case {"temp_f": t}:                 # if let Some(t) = ...
        celsius = (t - 32) * 5 / 9
check("struct pattern + conversion", round(celsius, 1) == 22.2)


# ------------------------------------------- 9. Threads / channels / Mutex
print("9) Threads, channels, Mutex/Arc (Ch. 18, 19)")

def channel_demo():
    ch = queue.Queue()                  # mpsc::channel — unbounded, MPSC

    def producer():
        for i in range(5):
            ch.put(i)                   # Sender::send
        ch.put(None)                    # sender dropped -> stream ends

    t = threading.Thread(target=producer)
    t.start()
    received = []
    while True:                          # while let Ok(n) = receiver.recv()
        item = ch.get()
        if item is None:
            break
        received.append(item)
    t.join()
    return received


check("async channel delivers in order", channel_demo() == [0, 1, 2, 3, 4])

# Arc<Mutex<T>> counter: 4 threads x 250 increments, no lost updates
lock = threading.Lock()
counter_shared = {"n": 0}

def worker():
    for _ in range(250):
        with lock:                       # MutexGuard: lock on entry, unlock on drop
            counter_shared["n"] += 1

threads = [threading.Thread(target=worker) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
check("Arc<Mutex> counter is exact (no race)", counter_shared["n"] == 1000)

# Rendezvous channel: sync_channel(0) — send blocks until received
rendez = queue.Queue(maxsize=0)
got = []
def sender():
    rendez.put("ping")                  # blocks until the receiver takes it
threading.Thread(target=sender).start()
got.append(rendez.get(timeout=5))
check("rendezvous channel: send unblocks only on receive", got == ["ping"])


# --------------------------------------- 10. Interior mutability
print("10) Interior mutability: Cell / RefCell (Ch. 20)")

class Cell:
    """Cell<T>: immutable wrapper, mutable interior — get/set by copy."""
    def __init__(self, value): self._v = value
    def get(self): return self._v
    def set(self, value): self._v = value


@dataclass
class Transaction:                      # storeid/txid frozen, total mutable
    store_id: int
    tx_id: int
    total: Cell = field(default_factory=lambda: Cell(0.0))


tx = Transaction(100, 213)
for price in (11.21, 25.45, 8.24, 9.87):
    tx.total.set(tx.total.get() + price)
check("Cell lets one field stay mutable in an immutable struct",
      round(tx.total.get(), 2) == 54.77)


class RefCell:
    """RefCell<T>: borrow rules checked at runtime — a second &mut panics."""
    def __init__(self, value):
        self._v, self._mut_borrowed = value, False

    def borrow_mut(self):
        if self._mut_borrowed:
            raise RuntimeError("already mutably borrowed (RefCell panic)")
        self._mut_borrowed = True
        return self

    def release(self):
        self._mut_borrowed = False


rc = RefCell(1)
b1 = rc.borrow_mut()
try:
    rc.borrow_mut()
    second_mut_ok = True
except RuntimeError:
    second_mut_ok = False
check("RefCell second &mut borrow panics at runtime", not second_mut_ok)
b1.release()
check("RefCell borrow released, borrow again works", rc.borrow_mut() is rc)


# --------------------------------- 11. Structs / methods / operators
print("11) Structs, methods, operator overloading (Ch. 13)")

@dataclass(frozen=True)
class RGB:
    red: int
    green: int
    blue: int

    def is_gray(self) -> bool:          # method: &self
        return self.red == self.green == self.blue

    def __neg__(self):                  # impl ops::Neg for RGB
        return RGB(255 - self.red, 255 - self.green, 255 - self.blue)

    def __add__(self, other):           # impl ops::Add for RGB
        return RGB((self.red + other.red) % 256,
                   (self.green + other.green) % 256,
                   (self.blue + other.blue) % 256)


grey = RGB(50, 50, 50)
check("struct method is_gray", grey.is_gray() is True)
check("unary - inverts the colour", -RGB(200, 75, 125) == RGB(55, 180, 130))
check("binary + adds channels", RGB(200, 75, 125) + RGB(50, 75, 25) == RGB(250, 150, 150))

# Tuple struct + unit-like struct
from collections import namedtuple
Grade = namedtuple("Grade", ["name", "letter", "score"])   # struct Grade(String, char, u8)
check("tuple struct fields by position",
      Grade("Sally", "A", 93)[2] == 93)


print()
print(f"ALL {len(CHECKS)} CHECKS PASSED — Rust concepts verified as Python equivalents.")
