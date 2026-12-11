"""Verified examples for the Ultimate Python Programming lesson.

Every example below was written for this lesson (in our own words,
inspired by Deepali Srivastava, *Ultimate Python Programming*, BPB 2024)
and actually executed. Run:  python3 ultimate_python_programming.py
"""

import time
from functools import wraps, reduce
from contextlib import contextmanager

print("== 1. def creates a function object; the call runs the body ==")


def greet(name):
    print("Hello", name)


print(type(greet))          # <class 'function'>
greet("Sam")
greet("Bob")


print("== 2. Mutable-default trap and the None idiom ==")


def buggy(a, L=[]):         # ONE list object, shared across calls
    L.append(a)
    return L


print(buggy(9))             # [9]
print(buggy("Hello"))       # [9, 'Hello']  -- surprise!
print(buggy(100))           # [9, 'Hello', 100]


def fixed(a, L=None):       # fresh list on every call
    if L is None:
        L = []
    L.append(a)
    return L


print(fixed(9))             # [9]
print(fixed("Hello"))       # ['Hello']
print(fixed(100))           # [100]

# Same trap with a changing default: evaluated ONCE, at def time.
d = 6


def show(p=d):
    print(p, end=" ")


show()                      # 6
d = 100
show()                      # still 6, not 100
print()


def show_fixed(p=None):
    if p is None:
        p = d
    print(p, end=" ")


show_fixed()                # 100 -- read at call time
print()


print("== 3. Positional / keyword / *args / **kwargs ==")


def func(name, title="developer", salary=3000):
    print(f"{name} is a {title} and gets {salary}")


func("Mark")
func("Mark", "programmer")
func(title="manager", salary=5000, name="Nick")   # order free with keywords


def add_all(*args, **kwargs):
    return sum(args) + sum(kwargs.values())


print(add_all(1, 2, 3, bonus=10))   # 16


def kwonly(a, b, *, scale):          # scale is keyword-only
    return (a + b) * scale


print(kwonly(2, 3, scale=10))       # 50


def posonly(a, b, /):                # a, b are positional-only
    return a - b


print(posonly(10, 4))               # 6


print("== 4. Closures remember their enclosing scope ==")


def make_counter():
    n = 0

    def count():
        nonlocal n
        n += 1
        return n

    return count


c = make_counter()
print(c(), c(), c())        # 1 2 3


def make_multipliers():
    return [lambda x, n=n: x * n for n in range(3)]  # n=n binds NOW


print([f(10) for f in make_multipliers()])  # [0, 10, 20], not [20, 20, 20]


print("== 5. Iterable vs iterator; the for loop desugared ==")

L = [10, 20, 30]
it = iter(L)
print(next(it), next(it), next(it))
try:
    next(it)
except StopIteration:
    print("StopIteration: iterator exhausted, cannot restart")

# What `for item in L: ...` does behind the scenes:
it = iter(L)
while True:
    try:
        item = next(it)
    except StopIteration:
        break
    print("for-item:", item)

print("iter(iterator) is the iterator itself:", iter(it) is it)
print("a list is NOT an iterator:", hasattr(L, "__next__"))


class Cubes:                # class-based iterator (book section 17.6)
    def __init__(self, start, stop):
        self.n = start
        self.stop = stop

    def __iter__(self):
        return self

    def __next__(self):
        if self.n > self.stop:
            raise StopIteration
        x = self.n
        self.n += 1
        return x * x * x


print(list(Cubes(2, 5)))    # [8, 27, 64, 125]


print("== 6. Generators: yield suspends, keeps state ==")


def cubes(start, stop):
    for n in range(start, stop + 1):
        yield n * n * n


y = cubes(2, 5)
print(type(y), next(y), next(y))      # generator object, 8, 27
print(list(y))                        # [64, 125] -- resumes where it left off
print("exhausted generator gives nothing:", list(y))


def fibonacci():
    a, b = 0, 1
    while True:                       # lazy infinite stream
        yield a
        a, b = b, a + b


fib = fibonacci()
print([next(fib) for _ in range(8)])  # [0, 1, 1, 2, 3, 5, 8, 13]

gen_expr = (n * n for n in range(5))
print(type(gen_expr), list(gen_expr))  # generator expression, lazy
print("squares via comprehension:", [n * n for n in range(5) if n % 2 == 0])


print("== 7. Decorators: wrap, don't rewrite ==")


def timer(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        t0 = time.perf_counter()
        result = fn(*args, **kwargs)
        print(f"{fn.__name__} took {time.perf_counter() - t0:.6f}s")
        return result

    return wrapper


def trace(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        print(f"{fn.__name__} called, args={args} kwargs={kwargs}")
        result = fn(*args, **kwargs)
        print(f"Return value: {result}")
        return result

    return wrapper


@timer
@trace
def slow_add(a, b):
    """Add two numbers (slowly)."""
    time.sleep(0.01)
    return a + b


print(slow_add(2, 3))
print("metadata preserved by @wraps:", slow_add.__name__, "|", slow_add.__doc__)


def limit_return_value(lower, upper):   # decorator FACTORY
    def actual_decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            result = fn(*args, **kwargs)
            if not lower <= result <= upper:
                raise ValueError("Value returned is not within limits")
            return result

        return wrapper

    return actual_decorator


@limit_return_value(0, 1000)
def power(x, n):
    return x ** n


print(power(2, 4))              # 16
try:
    power(10, 4)                # 10000 -> ValueError
except ValueError as e:
    print("caught:", e)


def count_calls(fn):            # class decoration also works the same way
    @wraps(fn)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return fn(*args, **kwargs)

    wrapper.calls = 0
    return wrapper


@count_calls
def ping():
    return "pong"


ping()
ping()
print("ping called", ping.calls, "times")


print("== 8. MRO: super() follows the linearisation, not the parent ==")


class Person:
    def greet(self):
        print("I am a Person")


class Teacher(Person):
    def greet(self):
        super().greet()
        print("I am a Teacher")


class Student(Person):
    def greet(self):
        super().greet()
        print("I am a Student")


class TeachingAssistant(Student, Teacher):
    def greet(self):
        super().greet()
        print("I am a Teaching Assistant")


print([c.__name__ for c in TeachingAssistant.__mro__])
TeachingAssistant().greet()     # Person once only -- super() is cooperative


print("== 9. Polymorphism is duck typing ==")


class Car:
    def move(self):
        print("Car is running")

    def stop(self):
        print("Brakes applied")


class Clock:
    def move(self):
        print("Tick Tick Tick")

    def stop(self):
        print("Clock needles stopped")


def do_something(x):
    x.move()
    x.stop()


for thing in (Car(), Clock()):
    do_something(thing)


print("== 10. map / filter / reduce (functional tools) ==")

nums = [1, 2, 3, 4, 5]
print(list(map(lambda x: x * x, nums)))        # [1, 4, 9, 16, 25]
print(list(filter(lambda x: x % 2 == 0, nums)))  # [2, 4]
print(reduce(lambda a, b: a + b, nums))        # 15
print(sorted(["banana", "kiwi", "apple"], key=len))  # sort by length


print("== 11. Exceptions: specific, else, finally, custom ==")


class AgeError(ValueError):
    pass


def set_age(age):
    if age < 0:
        raise AgeError("age cannot be negative")
    return age


try:
    set_age(-3)
except AgeError as e:
    print("caught custom exception:", e)
else:
    print("no exception")
finally:
    print("finally always runs")

try:
    int("abc")
except ValueError:
    print("ValueError, not a bare except -- specific wins")


print("== 12. Context managers: __enter__/__exit__ and @contextmanager ==")


class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_value, tb):
        print(f"block took {time.perf_counter() - self.t0:.6f}s")
        return False            # do NOT suppress exceptions


with Timer():
    total = sum(range(100000))


@contextmanager
def tag(name):
    print(f"<{name}>")
    try:
        yield
    finally:
        print(f"</{name}>")


with tag("demo"):
    print("inside")


class SuppressZeroDivision:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, tb):
        if exc_type is ZeroDivisionError:
            print("suppressed ZeroDivisionError")
            return True         # suppress ONLY this one
        return False


with SuppressZeroDivision():
    print(15 / 0)
print("execution continued after suppressed exception")

# with guarantees the file is closed even on error:
with open("/tmp/upp_demo.txt", "w") as f:
    f.write("hello\n")
with open("/tmp/upp_demo.txt") as f:
    print("file says:", f.read().strip())

print("ALL EXAMPLES RAN OK")
