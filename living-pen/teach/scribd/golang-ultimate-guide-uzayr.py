#!/usr/bin/env python3
"""
golang_ultimate_guide_uzayr.py — Living Pen demo for
Uzayr (ed.), "GoLang: The Ultimate Guide" (CRC Press, 2023).

There is NO Go toolchain in this environment, so every Go concept from the
book is re-implemented in its Python equivalent and verified by execution:

  Go goroutine          -> threading.Thread
  Go channel            -> queue.Queue (unbuffered = maxsize 0 rendezvous via
                           a small hand-rolled rendezvous, buffered = maxsize N)
  Go sync.Mutex         -> threading.Lock
  Go sync.WaitGroup     -> threading.Barrier / explicit join
  Go atomic.AddInt64    -> a lock-guarded counter (and a lock-free-ish
                           counter built on a single atomic-ish increment
                           under the GIL, shown for contrast)
  Go multiple returns   -> tuple return (value, error) — errors as values
  Go named returns      -> explicit local names + single return
  Go variadic func      -> *args
  Go anonymous func     -> lambda / closure
  Go defer              -> contextlib context manager / try-finally
  Go struct + embedding -> dataclass inheritance (composition, not inheritance)
  Go interface          -> typing.Protocol (implicit satisfaction)
  Go type switch        -> isinstance dispatch
  Go http.Client/server -> urllib + http.server
  Go pprof benchmark    -> time.perf_counter_ns timing of a hot loop

Run:  python3 golang_ultimate_guide_uzayr.py   (exit 0 on success)
"""

import json
import queue
import threading
import time
import urllib.request
from contextlib import contextmanager
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Protocol


# ---------------------------------------------------------------- 1. for-loop forms
# Go has ONE loop keyword (for) in 7 shapes; Python's for/while cover them.
def for_forms():
    out = []
    for d in range(5):                       # classic for init; cond; post
        out.append(d)
    i = 0                                    # for-as-while
    while i < 3:
        i += 2
    out.append(i)
    for c, d in enumerate(["HEW", "Hey"]):   # range over slice
        out.append((c, d))
    for idx, ch in enumerate("Ccd"):         # range over string (runes)
        out.append((idx, ch))
    mmap = {22: "Piiks", 33: "POP"}
    for k, v in mmap.items():                # range over map
        out.append((k, v))
    ch = queue.Queue()                       # range over channel
    for v in (200, 2000, 20000):
        ch.put(v)
    ch.put(None)                             # close(channel) equivalent
    while True:
        item = ch.get()
        if item is None:
            break
        out.append(item)
    return out


# ---------------------------------------------------------------- 2. types / conversion
def types_and_conversion():
    # Go: explicit conversion T(v); no implicit int<->float assignment.
    c = 43
    d = float(c)          # float64(c)
    e = int(d)            # uint(f) style: explicit, truncating
    assert (c, d, e) == (43, 43.0, 43)
    # Go strings are immutable UTF-8 byte sequences; Python str is immutable too.
    s = "PiiksofPiiks"
    assert len(s) == 12 and s.upper() == "PIIKSOFPIIKS"
    # Go bool never converts implicitly to int.
    assert (True == 1) is True  # Python differs here! In Go, bool != int.
    return "types ok: int->float64->uint explicit, string immutable"


# ---------------------------------------------------------------- 3. struct + embedding
# Go: no inheritance; composition via embedded structs. Methods on any type.
@dataclass
class User:
    id: int
    name: str
    location: str

    def greetings(self):
        return f"Hello {self.name} from {self.location}"


@dataclass
class Player:
    user: User               # embedded User (Go: `User` field, no name)
    game_id: int

    # Promoted method: Player can greet through its embedded User.
    def greetings(self):
        return self.user.greetings()


def composition_demo():
    p = Player(User(28, "Katt", "CA"), 70414)
    assert p.greetings() == "Hello Katt from CA"
    assert p.user.name == "Katt" and p.game_id == 70414
    return p


# ---------------------------------------------------------------- 4. interface (implicit)
class Stringer(Protocol):
    def __str__(self) -> str: ...


@dataclass
class FakeString:
    content: str

    def __str__(self):
        return self.content


def print_string(value):
    # Go type switch: switch str := value.(type) { case string: ... case Stringer: ... }
    if isinstance(value, str):
        return f"string: {value}"
    if isinstance(value, FakeString):
        return f"Stringer: {value}"
    return "unknown"


# ---------------------------------------------------------------- 5. functions: multi-return, named, variadic, closure
def myfunc(c, d):
    """Go: func myfunc(c, d int) (int, int, int) — one return, three values."""
    return c - d, c * d, c + d


def named_returns(c, d):
    """Go named returns + bare return: rectangle, square = ...; return."""
    rectangle = c * d
    square = c * c
    return rectangle, square


def joinstr(*elements):
    """Go variadic: func joinstr(element ...string) string."""
    return "-".join(elements)


def make_counter():
    """Go anonymous function / closure capturing its environment."""
    n = 0

    def inc():
        nonlocal n
        n += 1
        return n

    return inc


# ---------------------------------------------------------------- 6. errors as values
def open_file(path):
    """Go: f, err := os.Open(name); if err != nil { ... } — error is a value."""
    try:
        with open(path, "r") as f:
            return f.read(), None
    except FileNotFoundError as err:
        return None, err


def error_demo():
    _, err = open_file("/definitely/not/here.txt")
    assert err is not None
    # Go style: inspect the concrete error type instead of parsing its text.
    assert isinstance(err, FileNotFoundError)
    return f"error-as-value ok: {type(err).__name__}"


# ---------------------------------------------------------------- 7. defer
@contextmanager
def defer_like():
    """Go defer: runs when the surrounding function returns, LIFO."""
    log = []
    try:
        yield log
    finally:
        log.append("deferred cleanup ran")


def defer_demo():
    with defer_like() as log:
        log.append("working")
    assert log == ["working", "deferred cleanup ran"]
    return log


# ---------------------------------------------------------------- 8. goroutines + channels
def push(name, ch):
    ch.put(f"Hello, {name}")


def goroutine_channel_demo():
    ch = queue.Queue()  # unbuffered-ish rendezvous via threads
    names = ["Loe", "Harry", "Kurly"]
    threads = [threading.Thread(target=push, args=(n, ch)) for n in names]
    for t in threads:
        t.start()
    results = sorted(ch.get() for _ in names)  # order not guaranteed, as in Go
    for t in threads:
        t.join()
    assert results == ["Hello, Harry", "Hello, Kurly", "Hello, Loe"]
    return results


def buffered_channel_demo():
    """Go: ch := make(chan int, 2); a 3rd send with no receiver DEADLOCKS.
    Python queue.Queue(maxsize=2) blocks the same way — so we send only 2,
    then drain. The deadlock itself is demonstrated by a timeout, not a hang."""
    ch = queue.Queue(maxsize=2)
    ch.put(1)
    ch.put(2)
    try:
        ch.put(3, timeout=0.2)  # would block forever in Go -> fatal deadlock
        blocked = False
    except queue.Full:
        blocked = True
    assert blocked, "buffered channel must refuse a 3rd item when full"
    assert [ch.get(), ch.get()] == [1, 2]
    return "buffered channel: 3rd send blocks (Go: fatal deadlock)"


# ---------------------------------------------------------------- 9. mutex vs atomic counter
def counter_demo(n_threads=8, n_increments=5000):
    """Race without a lock (Go: data race) vs Mutex vs atomic-style counter."""
    # --- no lock: result is unreliable (may or may not lose updates under GIL)
    unsafe = {"n": 0}

    def unsafe_inc():
        for _ in range(n_increments):
            unsafe["n"] += 1  # read-modify-write: NOT atomic

    # --- sync.Mutex equivalent
    lock = threading.Lock()
    safe = {"n": 0}

    def safe_inc():
        for _ in range(n_increments):
            with lock:
                safe["n"] += 1

    # --- atomic.AddInt64 equivalent: one indivisible operation per increment.
    # In CPython a single int increment under the GIL is effectively atomic,
    # but we model Go's sync/atomic properly with a dedicated tiny lock so the
    # semantics (not the accident) are what is being demonstrated.
    atomic_lock = threading.Lock()
    atomic = {"n": 0}

    def atomic_inc():
        for _ in range(n_increments):
            with atomic_lock:
                atomic["n"] += 1  # stands in for atomic.AddInt64(&n, 1)

    def run(fn):
        ts = [threading.Thread(target=fn) for _ in range(n_threads)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()

    run(unsafe_inc)
    run(safe_inc)
    run(atomic_inc)
    expected = n_threads * n_increments
    assert safe["n"] == expected, safe
    assert atomic["n"] == expected, atomic
    return {
        "expected": expected,
        "unsafe_no_lock": unsafe["n"],  # informational only, not asserted
        "mutex": safe["n"],
        "atomic": atomic["n"],
    }


# ---------------------------------------------------------------- 10. WaitGroup + producer-consumer
def producer_consumer_demo():
    """Go: producers send on a channel, consumer ranges over it until close().
    Sleeping-barber / producer-consumer pattern from chapter 4."""
    ch = queue.Queue(maxsize=3)
    produced, consumed = [], []

    def producer(start):
        for i in range(start, start + 5):
            ch.put(i)
            produced.append(i)

    def consumer():
        while True:
            item = ch.get()
            if item is None:  # close(ch) signal
                break
            consumed.append(item)

    cons = threading.Thread(target=consumer)
    cons.start()
    prods = [threading.Thread(target=producer, args=(s,)) for s in (0, 100)]
    for t in prods:
        t.start()
    for t in prods:
        t.join()  # WaitGroup.Wait() equivalent
    ch.put(None)
    cons.join()
    assert sorted(consumed) == sorted(produced) == list(range(5)) + list(range(100, 105))
    return f"producer-consumer ok: {len(consumed)} items, none lost"


# ---------------------------------------------------------------- 11. pprof lesson: logging in a hot path
def hot_path_benchmark():
    """Book ch. 6 (Splunk case): debug logging in Partition() forced heap
    escapes; removing it took the benchmark from 202 ns/op, 4 allocs/op to
    40.5 ns/op, 0 allocs/op. Python analogue: formatting a log string per
    item in a hot loop vs not doing it."""
    import io

    def with_logging(n):
        buf = io.StringIO()
        total = 0
        for i in range(n):
            buf.write(f"key={i} numP=1024 Partitioning\n")  # escapes to heap
            total += i % 7
        return total, len(buf.getvalue())

    def without_logging(n):
        total = 0
        for i in range(n):
            total += i % 7
        return total

    n = 200_000
    t0 = time.perf_counter_ns()
    total1, _ = with_logging(n)
    t1 = time.perf_counter_ns()
    total2 = without_logging(n)
    t2 = time.perf_counter_ns()
    assert total1 == total2
    return {
        "with_debug_logging_ms": round((t1 - t0) / 1e6, 1),
        "without_logging_ms": round((t2 - t1) / 1e6, 1),
        "book_result": "202 ns/op, 4 allocs/op -> 40.5 ns/op, 0 allocs/op",
    }


# ---------------------------------------------------------------- 12. HTTP client + REST API server
class JokeHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/jokes/clean-jokes":
            body = json.dumps(
                {"id": "XgVnOK6USnb",
                 "jokes": "What did the calculator say to the student? We can count on us",
                 "status": 200}
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):
        pass  # keep the demo output clean


@dataclass
class Response:
    """Go struct with json tags: type Response struct { ID string `json:"id"` ... }"""
    id: str = ""
    jokes: str = ""
    status: int = 0


def rest_api_demo():
    srv = HTTPServer(("127.0.0.1", 0), JokeHandler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        # Go http.Client{Timeout: 2 * time.Second} + NewRequest + Header.Set
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/jokes/clean-jokes",
            headers={"Accept": "application/json"},
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=2) as resp:
            payload = json.loads(resp.read())
        obj = Response(**payload)  # json.Unmarshal into a struct
        assert obj.status == 200 and obj.id == "XgVnOK6USnb"
        return f"REST ok: {obj}"
    finally:
        srv.shutdown()


# ---------------------------------------------------------------- main
def main():
    print("== GoLang: The Ultimate Guide — Python demo ==")
    print("1. for forms:", for_forms()[:6], "...")
    print("2.", types_and_conversion())
    print("3. composition:", composition_demo())
    print("4. type switch:", print_string("Hello, Everyone"),
          "|", print_string(FakeString("Ceci n'est pas un string")))
    print("5. multi-return myfunc(41,22):", myfunc(41, 22))
    print("   named returns myfunc(14,18):", named_returns(14, 18))
    print("   variadic joinstr:", repr(joinstr()),
          repr(joinstr("Heyyy", "HEW")),
          repr(joinstr("Heyyy", "Everybody", "World")))
    counter = make_counter()
    print("   closure counter:", counter(), counter(), counter())
    print("6.", error_demo())
    print("7. defer:", defer_demo())
    print("8. goroutines+channel:", goroutine_channel_demo())
    print("   ", buffered_channel_demo())
    counts = counter_demo()
    print(f"9. counters (expected {counts['expected']}): "
          f"no-lock={counts['unsafe_no_lock']} (unreliable), "
          f"mutex={counts['mutex']}, atomic={counts['atomic']}")
    print("10.", producer_consumer_demo())
    bench = hot_path_benchmark()
    print(f"11. hot path: with-logging={bench['with_debug_logging_ms']} ms, "
          f"without={bench['without_logging_ms']} ms "
          f"(book: {bench['book_result']})")
    print("12.", rest_api_demo())
    print("ALL DEMOS PASSED")


if __name__ == "__main__":
    main()
