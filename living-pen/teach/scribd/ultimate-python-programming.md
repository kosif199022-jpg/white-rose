# Lesson — Ultimate Python Programming (Deepali Srivastava, BPB, 2024)

**Source:** Deepali Srivastava, *Ultimate Python Programming: Learn Python
with 650+ programs, 900+ practice questions, and 5 projects*, BPB
Publications, First Edition 2024. ISBN 978-93-55516-558. Python 3.11.
Scribd document 777322462:
https://www.scribd.com/document/777322462/UltimatePythonProgramming-DeepaliSrivastava

**What this lesson is:** a teaching of the book's core spine — functions
and their argument machinery, the iterator protocol, generators,
decorators, inheritance/MRO, and context managers — rebuilt in our own
words from the parts actually read (see Honesty Notes). It is deliberately
a *code-heavy* lesson: every rule below has a short executable example in
the companion script, and every example was actually run.

**Code:** `ultimate_python_programming.py` (same directory) — all examples
verified; see the CODE section for the confirmed output.

---

## RULES

### A. How Python runs your code

1. **Python is not "interpreted" in the naive sense; CPython compiles
   then interprets.** Source (`.py`) is first compiled to platform-independent
   bytecode, and the Python Virtual Machine then interprets that bytecode
   into machine code, one instruction at a time. There is no separate
   compile step visible to you — only runtime — but the intermediate
   compilation is what makes bytecode faster to run than raw source.
2. **"Compiled vs interpreted" describes an implementation, not a
   language.** C and C++ implementations mostly compile; Java, Python and
   C# implementations mostly combine both. CPython is the standard
   implementation (written in C); Jython, IronPython and PyPy are others.
3. **Python manages memory for you.** Allocation and freeing are automatic;
   unlike C/C++ you never manage memory by hand. That is a feature, not a
   limitation — spend the saved effort on design.
4. **Python is multi-paradigm on purpose.** Procedural, functional and
   object-oriented styles all work, and the book uses all three. Choose the
   structure that fits the problem; do not force every program into classes.
5. **"Batteries included" is a design strategy, not a slogan.** Before
   writing a utility, check the standard library and the third-party
   ecosystem — most of the work has already been written, tested and
   maintained by someone else.

### B. Functions — definition is not execution

6. **`def` creates a function object; the call runs the body.** Writing
   four `def` statements and running the file prints nothing — it creates
   four objects of type `function` and binds them to names. `type(greet)`
   is `<class 'function'>`. Everything in Python is an object, functions
   included.
7. **A function definition has two parts: header and body.** The header
   starts with `def`, then the name, then parentheses (possibly holding
   parameter names), then a colon. The body is the indented block that
   follows; it ends at the first non-indented statement. Use 4 spaces.
8. **Parameters are names in the definition; arguments are values in the
   call.** When a call executes, arguments are first assigned to the
   corresponding parameters, and only then does the body run. `add(2, 3)`
   assigns `2` to `a` and `3` to `b` before any statement executes.
9. **A definition does not change the flow of control; a call does.**
   When a call is met, control jumps into the function; when the body
   finishes, control returns to just after the call. Python tracks nested
   calls so it always knows where to return.
10. **Arguments may be literals, variables or expressions.** `add(num1 * 2,
    num2 / 3)` evaluates the expressions first, then assigns the results.
    The wrong *number* of arguments is an error: `add()`, `add(1)` and
    `add(1, 2, 3)` all fail for a two-parameter function.
11. **A function that gets too long should be split, not stretched.**
    Put parts of the work in helper functions and call them from the main
    function. Reuse is the point of defining functions at all.

### C. The mutable-default trap — the book's most important gotcha

12. **A default argument is evaluated exactly once — when the `def`
    statement executes — never again.** The same object is bound to the
    parameter on every call that omits that argument. The default is not
    re-evaluated per call.
13. **A changing default therefore lies.** `def func(p=d)` with `d = 6`,
    then `d = 100`, then `func()` still prints `6`: `p` was bound to the
    integer object `6` at definition time, and reassigning `d` afterwards
    changes nothing about `p`. Verified in the companion script.
14. **A mutable default is shared and mutated across calls.** `def
    func(a, L=[])` appends into *one* list: `func(9)`, `func('Hello')`,
    `func(100)` print `[9]`, `[9, 'Hello']`, `[9, 'Hello', 100]` — not
    three fresh lists. This is the single most common Python bug in
    beginner code, and it is silent: no error, just wrong data.
15. **The same trap freezes time.** `def log(info, time=datetime.now())`
    stamps every call with the moment the `def` ran, not the moment of
    the call. A "current time" default is never current.
16. **The fix is the `None` idiom: default to `None`, create the real
    default inside the body.** `def func(a, L=None): if L is None: L =
    []` gives every call a fresh list. `def log(info, time=None): if time
    is None: time = datetime.now()` gives every call a fresh timestamp.
    Use this whenever the default could change over time.
17. **Immutable literals are safe defaults; mutable literals and
    variables are not.** `23`, `'hello'`, `(2, 3, 4)` cannot change, so
    sharing them is harmless. `[1, 2]` and `{}` can be changed inside the
    function (or returned and changed outside it), so sharing them is
    dangerous. A variable default is unsafe for the same reason: the
    variable can be reassigned.

### D. Argument passing — positional, keyword, and the rest

18. **Positional arguments match by position, left to right; keyword
    arguments match by name, in any order.** `func('Nick', 'manager',
    5000)` and `func(title='manager', salary=5000, name='Nick')` are the
    same call. An unknown keyword name is an error.
19. **In a mixed call, all positional arguments come before all keyword
    arguments.** `func('Nick', salary=5000, title='manager')` works;
    `func(name='Nick', 'manager', 5000)` is a syntax error.
20. **Defaults make parameters optional, and keywords make overrides
    readable.** `def func(name, title='developer', salary=3000)` lets
    `func('Mark')` use both defaults and `func('Mark', 'programmer')`
    override one. Prefer keyword arguments at call sites where the meaning
    of a bare value would be unclear.
21. **`*args` collects extra positional arguments into a tuple;
    `**kwargs` collects extra keyword arguments into a dict.** A function
    written with them accepts any number of arguments, which is how
    wrappers and decorators stay generic (see section G).
22. **Keyword-only arguments (after a bare `*`) must be named at the
    call; positional-only arguments (before `/`) must not be named.**
    Use keyword-only for options whose meaning a bare value would hide,
    and positional-only for parameters whose names are an implementation
    detail. The companion script verifies both forms.
23. **Argument passing is "pass by assignment".** The parameter name is
    bound to the argument object. Rebinding the parameter inside the
    function never affects the caller; mutating a mutable argument object
    does. If you must protect a mutable argument, copy it first.

### E. Closures — functions that remember

24. **A nested function keeps the variables of its enclosing scope alive.**
    A counter built by `make_counter` remembers `n` between calls because
    the inner function closes over it; `nonlocal` lets the inner function
    rebind it. Each call to the factory gets an independent cell.
25. **Loop variables in lambdas bind late — capture them explicitly.**
    `[lambda x: x * n for n in range(3)]` gives three functions that all
    see `n = 2`; `[lambda x, n=n: x * n ...]` binds each value at creation
    time. This is the same "evaluated once, at the wrong time" family as
    the mutable-default trap (Rule 12).

### F. Iterables, iterators, and how `for` really works

26. **An iterable answers `iter()`; an iterator answers `next()`.**
    Lists, tuples, sets, dicts, strings and `range` objects are iterables:
    `iter(L)` returns an iterator. An `int` is not iterable —
    `iter(200)` raises `TypeError`.
27. **An iterator is a one-way stream.** Each `next()` returns the next
    item; when the stream ends it raises `StopIteration`. An exhausted
    iterator stays exhausted — there is no rewind. To iterate again, call
    `iter()` for a fresh iterator.
28. **One iterable can have many independent iterators at once.**
    Three `iter(L)` calls each track their own position. But an iterator
    is its own iterable: `iter(it) is it` is `True`.
29. **A list is an iterable, not an iterator.** `next(L)` raises
    `TypeError: 'list' object is not an iterator`, and so does `next(range(1, 5))`.
    If it has `__iter__` but no `__next__`, it is an iterable only.
30. **The iterator protocol is two methods plus a fallback.** An object
    is iterable if it defines `__iter__` returning an iterator; an
    iterator defines `__iter__` (returning itself) and `__next__`
    (returning the next item or raising `StopIteration`). If `__iter__`
    is missing, `iter()` falls back to `__getitem__`. `iter(x)` calls
    `x.__iter__()` and `next(x)` calls `x.__next__()`, exactly as `len(x)`
    calls `x.__len__()`.
31. **`for` is syntactic sugar over `iter` + `next` + `StopIteration`.**
    `for item in L: ...` is `it = iter(L)`, then repeatedly `next(it)`
    until `StopIteration` is raised and caught by the loop. That is why
    `for` works uniformly over lists, dicts, sets, files, `enumerate`,
    `zip` and your own classes — anything iterable.

### G. Generators — iterators without the class

32. **Any function containing `yield` is a generator function.** Calling
    it executes *no* code — it returns a generator object, which is an
    iterator with `__iter__` and `__next__` supplied automatically.
    Verified: `cubes(2, 5)` returns `<generator object cubes ...>`.
33. **`yield` suspends; `return` destroys.** When a generator yields, its
    locals and its exact stopping point are preserved; the next `next()`
    resumes just after the `yield`. A normal function restarts from the
    top on every call and forgets everything when it returns.
34. **A generator is a factory for one-shot iterators.** `y = cubes(2, 5)`
    yields `8, 27, 64, 125` and then `StopIteration`; a `for` over the
    exhausted `y` prints nothing. Call the function again for a fresh
    generator — each has independent state.
35. **Prefer generators to hand-written iterator classes.** The book's
    `Cubes` class needs `__init__`, `__iter__` and `__next__` with an
    explicit `raise StopIteration`; the generator version is three lines.
    Write a class only when the iterator needs extra attributes or methods.
36. **Generators are lazy, so they stream.** A generator that yields
    Fibonacci numbers forever uses constant memory; a list of the same
    numbers would not exist. Generator expressions `(n*n for n in ...)`
    are the lazy twin of list comprehensions — use them for pipelines
    over large or infinite data.
37. **Comprehensions are the compact form of the same idea.** List, dict
    and set comprehensions build a whole collection in one expression;
    use them when you genuinely want the whole collection in memory, and
    a generator when you want to consume it item by item. Do not force a
    comprehension where a plain loop reads better.

### H. Decorators — wrap behaviour, don't rewrite it

38. **A decorator is a function that takes a function and returns a
    (usually new) function.** `func = decorator(func)` is exactly what
    `@decorator` above `def func` means. The wrapper runs extra code
    before and/or after calling the original.
39. **The universal wrapper signature is `(*args, **kwargs)`.** A
    decorator written this way fits any function, whatever its parameters.
    Inside, call the original, keep its return value, and return it —
    forgetting to return the result silently turns every decorated
    function into one that returns `None`.
40. **Always use `@functools.wraps(fn)` on the wrapper.** Without it the
    decorated function loses its name, docstring and other metadata —
    `__name__` becomes `'wrapper'`. With it, introspection, help and
    debugging keep working. Verified in the companion script.
41. **Decorators stack bottom-up.** In `@timer @trace def slow_add`,
    `trace` is applied first (closest to the `def`), then `timer` wraps
    the result — so the trace prints inside the timing. Read a stack from
    the bottom when predicting execution order.
42. **A decorator that needs settings is a factory: a function returning
    a decorator.** `@limit_return_value(0, 1000)` calls the factory,
    which returns the actual decorator, which is then applied to the
    function. That is three nested levels — factory → decorator →
    wrapper — and the factory's parameters are visible inside the wrapper
    through closure. Verified: `power(2, 4)` returns 16; `power(10, 4)`
    raises `ValueError`.
43. **The same tools decorate methods and classes.** A decorator on a
    method receives `self` as the first argument, so a decorator that
    rewrites "the first argument" will break on methods. A class
    decorator takes a class and returns a (usually modified) class.
    Imported functions can be decorated too, but only by reassignment —
    `factorial = trace(factorial)` — since you cannot put `@` on an
    import.
44. **Decorators are for cross-cutting behaviour: timing, logging,
    counting calls, validating arguments and return values.** If the
    extra behaviour belongs to one function only, put it in the function.
    If it belongs to many, write it once as a decorator.

### I. Inheritance, MRO, and polymorphism

45. **Attribute lookup follows the Method Resolution Order, a single
    linearised path computed by the C3 algorithm (depth-first,
    left-to-right, each class visited once).** For
    `TeachingAssistant(Student, Teacher)` the MRO is
    `TeachingAssistant → Student → Teacher → Person → object`. The
    search stops at the first class that has the attribute; if none has
    it, `AttributeError` is raised. MRO governs data attributes too, not
    only methods.
46. **`super()` means "the next class in the MRO", not "my parent".**
    In the diamond, `super().greet()` in `TeachingAssistant` calls
    `Student`, whose `super()` calls `Teacher`, whose `super()` calls
    `Person` — so `Person.greet` runs exactly once. Calling base classes
    by name instead runs `Person` twice. Use `super()` in single
    inheritance too: it survives renames and later switches to multiple
    inheritance.
47. **Polymorphism in Python is duck typing.** The book's `do_something`
    calls `move()` and `stop()` on whatever it is given; a `Car`, a
    `Clock` and a `Person` all work because they all support those two
    methods, with different behaviour each. Python does not ask what an
    object *is* — only what it *does*. No shared base class is needed.
48. **Prefer composition and a small, honest hierarchy over deep
    inheritance.** Inheritance shares behaviour; composition shares
    capability. If a subclass mostly overrides or ignores its parent,
    the hierarchy is wrong.

### J. Exceptions — handle specifically, clean up always

49. **Catch the exception you mean, not every exception.** A bare
    `except:` hides bugs; `except ValueError:` says what you expect and
    lets everything else propagate. Subclass the builtin that fits —
    e.g. `class AgeError(ValueError)` — so callers can catch either the
    specific or the general error.
50. **The `else` block runs only when no exception occurred; `finally`
    runs no matter what.** Put the success path in `else` and the cleanup
    in `finally`. `raise` re-raises the current exception; raising a new
    one inside an `except` chains it to the original.
51. **Assertions are for programmer errors, not user errors.** `assert`
    states an invariant that must hold if the code is correct; it can be
    switched off, so never use it to validate input.

### K. Context managers — setup and teardown, guaranteed

52. **A context manager is any object with `__enter__` and `__exit__`.**
    `with CM(): ...` calls `__enter__`, runs the block, then calls
    `__exit__` — even if the block raises. Whatever `__enter__` returns
    is bound by the `as` clause; conventionally it returns `self`.
53. **`__exit__` receives the exception, if any, as three arguments —
    type, value, traceback (the same triple as `sys.exc_info()`).**
    With no exception all three are `None`. Its return value decides the
    exception's fate: falsy (including the default `None`) propagates it;
    `True` suppresses it. Verified in the companion script.
54. **Suppress exceptions rarely and selectively.** Returning `True`
    makes the exception vanish as if nothing happened, which makes code
    very hard to debug. If you suppress, suppress one named type and log
    it; never swallow everything.
55. **A context manager replaces repetitive try/finally setup-teardown.**
    Database connect/disconnect, file open/close, lock acquire/release,
    timer start/stop — the setup goes in `__enter__`, the teardown in
    `__exit__`, and every use site becomes one `with` line. That is the
    whole point of `with`: the cleanup cannot be forgotten.
56. **For a simple one-off manager, use `@contextmanager` on a generator.**
    Code before `yield` is the setup, code after (in `finally`) is the
    teardown. Use a class when the manager needs state, methods, or
    reuse; use the decorator when it is a small wrapper.
57. **The standard library is full of context managers — use them.**
    Files (`open`), locks, decimal contexts, `redirect_stdout`, temporary
    directories. Multiple managers can share one `with` line:
    `with open(a) as f, open(b) as g:`.

---

## KNOWLEDGE

**The book's arc (from the preface and table of contents, read in full).**
21 chapters, beginner → advanced. Chapters 1–2: Python itself, how it
runs, types, variables, operators, input/output, PEP 8. Chapter 3:
strings — indexing, slicing, immutability, methods, formatting, encodings.
Chapters 4–5: lists, tuples, dictionaries, sets — including shallow vs
deep copy and the nested-list repetition trap. Chapters 6–8: conditionals,
loops, and looping techniques (`enumerate`, `zip`, modifying a collection
while iterating). Chapter 9: comprehensions. Chapter 10: functions
(Rules B–D). Chapters 11–13: modules and packages, namespaces and scope
(`global`, `nonlocal`), files, `pickle`, command-line arguments, and a
Hangman project. Chapters 14–16: OOP — classes, properties, magic
methods, inheritance, MRO, polymorphism, abstract base classes,
composition — plus Quiz, Snakes and Ladders and login-system projects.
Chapters 17–18: iterators, generators, decorators (Rules F–H). Chapter
19: lambda expressions and functional programming (`map`, `filter`,
`reduce`, `operator`). Chapter 20: exception handling (Rules J).
Chapter 21: context managers (Rules K). Solutions to all exercises are
at the end of the book, followed by an index.

**The three ideas that carry the whole book.** First, *everything is an
object with a protocol*: functions are objects, iterators are objects
that answer `next`, context managers are objects that answer `__enter__`
and `__exit__` — learn the protocol and the syntax follows. Second,
*evaluation timing is where the bugs live*: defaults evaluated at `def`
time, closures binding loop variables late, generators suspending instead
of returning — in each case the fix is to make the timing explicit.
Third, *wrap, don't repeat*: decorators for cross-cutting behaviour,
context managers for setup/teardown, comprehensions and generators for
iteration — Python rewards factoring the pattern out once.

**What the book gets right for a learner.** It teaches by
expectation-vs-reality: it shows the output you would *expect* from the
mutable-default and frozen-time examples, then the output you actually
get, then the reason, then the idiom. That is the correct way to teach a
gotcha — the surprise is the lesson. It also insists, in the preface,
that reading is not enough: "Programming is fun only when you get your
hands dirty with code."

**Where to be careful.** The book's `log()` example uses
`datetime.now()` as a default to demonstrate the trap — never copy that
pattern into real code. Its diamond-inheritance example deliberately
calls base classes by name first to show the double `Person` call; in
real code use `super()` from the start. The `Cubes` class is a teaching
device; in real code write the generator.

---

## CODE

Companion script: `ultimate_python_programming.py` — 12 sections, all
executed with Python 3.12.3 (`python3 ultimate_python_programming.py`,
exit code 0). Verified output (abridged; full output is the script's own
stdout):

- **§1–2:** `type(greet)` is `<class 'function'>`; the mutable-default
  trap prints `[9]`, `[9, 'Hello']`, `[9, 'Hello', 100]` while the
  `None`-idiom version prints `[9]`, `['Hello']`, `[100]`; a variable
  default stays `6` after `d = 100`, while the fixed version reads `100`.
- **§3:** positional, keyword, `*args`/`**kwargs`, keyword-only and
  positional-only calls all behave as specified.
- **§4:** the counter prints `1 2 3`; the late-binding fix prints
  `[0, 10, 20]`.
- **§5–6:** `next()` walks `10, 20, 30` then `StopIteration`; the
  hand-written `Cubes` iterator and the `cubes` generator both give
  `[8, 27, 64, 125]`; the Fibonacci generator yields
  `[0, 1, 1, 2, 3, 5, 8, 13]`.
- **§7:** stacked `@timer @trace` prints the trace inside the timing and
  `@wraps` preserves `slow_add.__name__` and its docstring;
  `@limit_return_value(0, 1000)` allows `power(2, 4) = 16` and raises
  `ValueError` for `power(10, 4)`.
- **§8:** MRO is `[TeachingAssistant, Student, Teacher, Person, object]`
  and cooperative `super()` prints `Person` exactly once.
- **§9–10:** duck-typed `do_something` works for `Car` and `Clock`;
  `map`/`filter`/`reduce` give `[1, 4, 9, 16, 25]`, `[2, 4]`, `15`.
- **§11–12:** the custom `AgeError` is caught, `finally` runs, the
  class-based `Timer` context manager times a block, `@contextmanager`
  prints `<demo> … </demo>`, `ZeroDivisionError` is selectively
  suppressed, and the `with open(...)` file round-trip reads back
  `hello`.

---

## EXERCISES

1. **Trap-spotting.** Predict the output of `def f(a, L=[]): L.append(a);
   return L` called as `f(1)`, `f(2)`, `f(3)`. Run it, then rewrite it
   with the `None` idiom and confirm each call returns a one-element list.
2. **Frozen clock.** Write `def stamp(msg, when=datetime.now())` that
   logs a message with a timestamp. Call it three times with one-second
   sleeps and observe that all three stamps are identical. Fix it with
   `time=None` and show the stamps now differ.
3. **Manual `for`.** Without using `for`, iterate over `"abc"` using only
   `iter()`, `next()` and `try/except StopIteration`, printing each
   character. Then prove the iterator is exhausted and a fresh `iter()`
   is needed to go again.
4. **Your own iterator.** Write a class `Countdown(n)` implementing
   `__iter__`/`__next__` that yields `n, n-1, …, 1` and then raises
   `StopIteration`. Rewrite it as a 3-line generator function and check
   both give the same list.
5. **Lazy primes.** Write a generator `primes()` that yields prime
   numbers forever. Take the first 10 with `itertools.islice` and print
   them. Explain in one sentence why a list version of this function
   could never work.
6. **A timing decorator with memory.** Write `@timed` using
   `@functools.wraps` that prints the elapsed time *and* records the
   slowest call so far as an attribute on the wrapper. Apply it to a
   function, call it three times, and show `__name__` is preserved.
7. **Decorator factory.** Write `@retry(times)` — a decorator factory
   that re-runs the decorated function up to `times` times if it raises
   `ValueError`, then lets the exception propagate. Test it with a
   function that fails twice and succeeds on the third call.
8. **Diamond, both ways.** Build the book's `Person`/`Student`/
   `Teacher`/`TeachingAssistant` diamond. First call the base `greet`
   methods by class name and count how many times `Person` speaks; then
   rewrite with `super()` and show it speaks exactly once. Print
   `TeachingAssistant.__mro__` in both versions.
9. **Suppressor with a log.** Write a context manager class that
   suppresses only `KeyError`, logs the missing key to a list attribute,
   and propagates every other exception. Test it with a dict lookup that
   misses, one that hits, and a block that raises `TypeError`.
10. **Pipeline project (mini).** Combine the chapter: read a text file
    with `with open(...)`, stream its words through a generator that
    yields `(word, len(word))`, filter to words longer than 5 letters with
    a generator expression, decorate the processing function with `@timed`,
    and wrap the whole run in a `@contextmanager` that prints a start/end
    banner. Run it on a real file and report the word count and time.

---

## HONESTY NOTES

- **Source and access.** Scribd document 777322462,
  *Ultimate Python Programming* (Deepali Srivastava, BPB, 2024). The
  document exposes a full selectable text layer (~72,044 lines as
  fetched). All fetches were sequential with ~10 s pauses; no HTTP 429
  or metadata-only response was encountered at any point.
- **What was actually read (body text, line ranges as fetched).**
  Front matter and preface, lines 0–417; Table of Contents, lines
  417–1210 (all 21 chapters, in full). Chapter 1, lines 1211–1532
  (introduction, popularity, CPython implementation, bytecode/PVM).
  Chapter 10, lines 25829–26272 (function definition, call, flow of
  control, parameters) and 28040–28491 (mutable/changeable defaults in
  depth, positional/keyword arguments). Chapter 16, lines
  49780–50313 (MRO, `super()` and MRO, polymorphism). Chapter 17,
  lines 51168–51699 (iterables, iterators, iterator protocol, how `for`
  works) and 53373–53864 (generators, generator vs normal function).
  Chapter 18, lines 56163–56679 (decorator template, decorator
  factories, trace factory, imported functions, decorating classes).
  Chapter 21, lines 67023–67455 (writing a context manager, exceptions
  inside `with`, why `with` exists). Total read in body: roughly
  4,500 of 72,044 lines.
- **What was NOT read in body (TOC/index only).** Chapters 2–9 (types,
  strings, lists/tuples, dicts/sets, conditionals, loops, looping
  techniques, comprehensions), 11–13 (modules, namespaces/scope, files),
  14–15 (OOP basics, magic methods), 19 (lambda/functional programming)
  and 20 (exception handling) were covered from the Table of Contents
  and the preface summary only. Rules 49–51 (exceptions) and the
  `map`/`filter`/`reduce` examples in §10 of the script are therefore
  standard-Python restatements of the book's stated topics, not
  quotations of its body text; they are flagged here rather than
  presented as read.
- **What was not verified.** The book's claims of "650+ programs, 900+
  questions, 5 projects" and the exact page count (~700 pp) were not
  independently counted; they are the publisher's/author's figures from
  the title page and preface. The end-of-book exercise solutions and the
  index were not read. No scanned-page fallback was needed: the text
  layer was complete for every section fetched.
- **Attribution and copying.** All rules and code are paraphrases and
  original re-implementations in our own words, written for this lesson;
  no passage of the book is reproduced verbatim beyond short identifiers
  (function/method names) and the book's own example names (`Cubes`,
  `TeachingAssistant`, `limit_return_value`, `log`) where the lesson
  discusses them. The companion script was written fresh and executed
  locally; its outputs above are the actual run results.
