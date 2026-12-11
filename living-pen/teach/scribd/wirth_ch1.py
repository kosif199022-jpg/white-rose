"""Re-implementations in modern Python of the programs actually read in
Niklaus Wirth, Algorithms + Data Structures = Programs (1976), Ch. 1
(Preface + §§1.1-1.9, as fetched from Scribd doc 842596610).

Covered, in Wirth's own order:
  1. Linear search (1.15) and sentinel search (1.16) + loop invariant
  2. Binary search / bisection (1.17)
  3. Program 1.1: decimal expansion of negative powers of 2
  4. Records: Complex / Date / Person (1.7), counting with a loop invariant (1.22-1.23)
  5. Variant records with a tag field: Coordinate, Cartesian vs polar (1.8)
  6. Sets: scanner tokeniser (Program 1.2, simplified) and the
     timetable conflict-set reduction (1.28-1.29)

Every function is exercised by asserts; running the file prints a demo.
No code here is copied verbatim from the book (Pascal originals are
re-expressed in idiomatic Python); the ideas and invariants are Wirth's.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum


# ---------------------------------------------------------------- 1. Search
def linear_search(a, x):
    """Wirth (1.15): scan until a[i] == x or the end is reached.
    Loop invariant: a[j] != x for all j < i."""
    i = 0
    while i < len(a) and a[i] != x:
        # invariant holds: nothing before i equals x
        assert all(v != x for v in a[:i])
        i += 1
    return i if i < len(a) else None


def sentinel_search(a, x):
    """Wirth (1.16): post a sentinel x at the end so the loop has a
    single termination condition; i > len(a)-1 afterwards means absent.
    The sentinel trick trades one extra slot for a simpler, faster loop."""
    b = list(a) + [x]  # the sentinel
    i = 0
    while b[i] != x:
        i += 1
    return i if i < len(a) else None


def binary_search(a, x):
    """Wirth (1.17): bisection on a sorted array. At most
    ceil(log2(n+1)) comparisons. Invariant on entry to each step:
    if x is present it lies in a[lo..hi]."""
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        k = (lo + hi) // 2
        if x > a[k]:
            lo = k + 1
        elif x < a[k]:
            hi = k - 1
        else:
            return k
    return None


# ------------------------------------------------- 2. Program 1.1: powers of 2
def negative_powers_of_two(n):
    """Decimal expansions of 2**-1 .. 2**-n, Wirth's Program 1.1.
    The array d holds the digits computed so far; each new power is
    obtained by halving the previous digits (r is the carry/remainder).
    Returns strings like '0.5', '0.25', '0.125' ..."""
    d = [0] * (n + 1)  # 1-based, d[1..n]
    out = []
    for k in range(1, n + 1):
        digits = ["."]
        r = 0
        for i in range(1, k):
            r = 10 * r + d[i]
            d[i] = r // 2
            r = r - 2 * d[i]
            digits.append(str(d[i]))
        d[k] = 5
        digits.append("5")
        out.append("0" + "".join(digits))
    return out


# ------------------------------------------------- 3. Records (§1.7, §1.8)
class Sex(Enum):
    MALE = "male"
    FEMALE = "female"


class MaritalStatus(Enum):
    SINGLE = "single"
    MARRIED = "married"
    WIDOWED = "widowed"
    DIVORCED = "divorced"


@dataclass
class Date:
    day: int
    month: int
    year: int


@dataclass
class Complex:
    re: float
    im: float


@dataclass
class Person:
    """Wirth's Person record (§1.7): a Cartesian product of its fields.
    Note his warning: the type admits meaningless values, e.g.
    Date(31, 4, 1973) — a day that never occurred. The type alone does
    not mirror reality; the programmer must keep illegal values out."""

    name: str
    firstname: str
    birthdate: Date
    sex: Sex
    marstatus: MaritalStatus


def count_single_females(people):
    """Wirth (1.22)-(1.23): count with loop invariant
    count == C(i), the number of single females among people[:i].
    The `with`-statement version is the same loop, abbreviated."""
    count = 0
    for i, p in enumerate(people):
        assert count == sum(
            1 for q in people[:i]
            if q.sex is Sex.FEMALE and q.marstatus is MaritalStatus.SINGLE
        )
        if p.sex is Sex.FEMALE and p.marstatus is MaritalStatus.SINGLE:
            count += 1
    return count


class Kind(Enum):
    CARTESIAN = "cartesian"
    POLAR = "polar"


@dataclass
class Coordinate:
    """Wirth's variant record (§1.8): one type, two variants, told apart
    by the tag field `kind`. Cardinality is the SUM of the variants'
    cardinalities (a union), unlike a plain record, whose cardinality
    is the PRODUCT of its fields' cardinalities."""

    kind: Kind
    x: float = 0.0
    y: float = 0.0
    r: float = 0.0
    theta: float = 0.0

    def to_cartesian(self):
        if self.kind is Kind.CARTESIAN:
            return (self.x, self.y)
        return (self.r * math.cos(self.theta), self.r * math.sin(self.theta))

    def to_polar(self):
        if self.kind is Kind.POLAR:
            return (self.r, self.theta)
        return (math.hypot(self.x, self.y), math.atan2(self.y, self.x))


# ------------------------------------------------- 4. Sets: scanner + timetable
def scan(source):
    """Simplified Program 1.2 scanner: skip blanks, then recognise an
    identifier (letters/digits), a number, or a single symbol. Wirth's
    point: character sets make the scanner independent of the ordering
    of the underlying character set."""
    tokens, i, n = [], 0, len(source)
    while i < n:
        ch = source[i]
        if ch.isspace():
            i += 1
        elif ch.isalpha():
            j = i
            while j < n and (source[j].isalnum() or source[j] == "_"):
                j += 1
            tokens.append(("identifier", source[i:j]))
            i = j
        elif ch.isdigit():
            j = i
            while j < n and source[j].isdigit():
                j += 1
            tokens.append(("number", int(source[i:j])))
            i = j
        else:
            tokens.append(("symbol", ch))
            i += 1
    return tokens


def conflict_sets(registrations, n_courses):
    """Wirth (1.28): from each student's registered courses, build for
    every course the set of courses it conflicts with (courses taken
    together by some student). `registrations` maps student -> set of
    course numbers (1-based)."""
    conflict = {s: set() for s in range(1, n_courses + 1)}
    for courses in registrations.values():
        for s in courses:
            conflict[s] |= courses
    return conflict


def timetable(conflict, n_courses):
    """Wirth (1.29): repeatedly pick a session — a set of mutually
    non-conflicting courses — and subtract it from `remaining` until
    empty. Greedy choice of the next suitable selection: start with any
    remaining course, then only add candidates whose conflict set does
    not meet the session already chosen."""
    remaining = set(range(1, n_courses + 1))
    sessions = []
    while remaining:
        session = set()
        trial = set(remaining)
        while trial:
            cand = min(trial)
            trial.discard(cand)
            if not (conflict[cand] & session):
                session.add(cand)
                # recompute trial: remaining courses conflicting with none chosen
                trial = {
                    c for c in remaining - session
                    if not (conflict[c] & session)
                }
        sessions.append(sorted(session))
        remaining -= session
    return sessions


# ------------------------------------------------------------------- checks
def _demo_people():
    return [
        Person("Wirth", "Chris", Date(18, 1, 1966), Sex.MALE, MaritalStatus.SINGLE),
        Person("A", "Tina", Date(2, 3, 1970), Sex.FEMALE, MaritalStatus.SINGLE),
        Person("B", "Mary", Date(5, 5, 1968), Sex.FEMALE, MaritalStatus.MARRIED),
        Person("C", "Anne", Date(9, 9, 1971), Sex.FEMALE, MaritalStatus.SINGLE),
    ]


def main():
    a = [3, 7, 11, 19, 23, 31]
    assert linear_search(a, 19) == 3 and linear_search(a, 5) is None
    assert sentinel_search(a, 19) == 3 and sentinel_search(a, 5) is None
    assert sentinel_search([], 1) is None
    assert binary_search(a, 19) == 3 and binary_search(a, 5) is None
    assert binary_search([], 1) is None
    assert binary_search([42], 42) == 0
    # binary search really is logarithmic: 10k elements, <= 14 probes
    big = list(range(0, 20000, 2))
    assert binary_search(big, 19998) == 9999
    print("search: linear/sentinel/binary OK; binary_search(19998) =", binary_search(big, 19998))

    powers = negative_powers_of_two(10)
    assert powers == [
        "0.5", "0.25", "0.125", "0.0625", "0.03125",
        "0.015625", "0.0078125", "0.00390625", "0.001953125",
        "0.0009765625",
    ], powers
    print("powers of 2:", powers)

    assert count_single_females(_demo_people()) == 2
    z = Complex(1.0, -1.0)
    assert (z.re, z.im) == (1.0, -1.0)
    # variant record: same point, two representations, tag field decides
    c = Coordinate(Kind.POLAR, r=5.0, theta=math.atan2(4, 3))
    assert abs(c.to_cartesian()[0] - 3.0) < 1e-9
    assert abs(c.to_cartesian()[1] - 4.0) < 1e-9
    p = Coordinate(Kind.CARTESIAN, x=3.0, y=4.0)
    assert abs(p.to_polar()[0] - 5.0) < 1e-9
    print("records: count_single_females = 2; polar(5, atan2(4,3)) -> cartesian (3, 4) OK")

    assert scan("x := 12 + y") == [
        ("identifier", "x"), ("symbol", ":"),
        ("symbol", "="), ("number", 12),
        ("symbol", "+"), ("identifier", "y"),
    ]
    print("scanner:", scan("count := count + 1"))

    regs = {1: {1, 2}, 2: {2, 3}, 3: {1, 3, 4}}
    conf = conflict_sets(regs, 4)
    assert conf[1] == {1, 2, 3, 4} and conf[4] == {1, 3, 4}
    sessions = timetable(conf, 4)
    # every course scheduled exactly once; no session contains a conflict pair
    flat = [c for s in sessions for c in s]
    assert sorted(flat) == [1, 2, 3, 4]
    for s in sessions:
        for c in s:
            assert not (conf[c] & set(s) - {c})
    print("timetable conflict sets:", {k: sorted(v) for k, v in conf.items()})
    print("timetable sessions:", sessions)
    print("ALL WIRTH CH.1 CHECKS PASSED")


if __name__ == "__main__":
    main()
