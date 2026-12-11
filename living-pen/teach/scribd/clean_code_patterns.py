"""Clean Code Principles and Patterns — runnable companion examples.

Rebuilt from scratch in our own words after Petri Silen,
"Clean Code Principles and Patterns, 2nd ed." (Leanpub 2024).
Demonstrates: SRP, OCP, LSP, ISP, DIP/DI, composition over inheritance,
encapsulation + immutability, Factory, Builder, Adapter, Strategy,
Decorator, Proxy (cache), Observer, Command, State, Template Method,
Singleton-via-DI, value objects / aggregates (tactical DDD),
clean architecture (entities / use cases / adapters),
circuit breaker + retry, and a tiny event-sourced store.
Run: python3 clean_code_patterns.py  (stdlib only)
"""
from __future__ import annotations

import copy
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Callable, Protocol

# ---------------------------------------------------------------- SRP + OCP
# One reason to change per class; extend by adding classes, never by
# editing working ones. A shape knows its own area; a renderer only renders.


class Shape(Protocol):
    def area(self) -> float: ...


@dataclass(frozen=True)
class Circle:
    radius: float

    def area(self) -> float:
        return 3.141592653589793 * self.radius ** 2


@dataclass(frozen=True)
class Rectangle:
    width: float
    height: float

    def area(self) -> float:
        return self.width * self.height


class AreaCalculator:  # SRP: only totals areas, knows nothing about shapes
    def total(self, shapes: list[Shape]) -> float:
        return sum(s.area() for s in shapes)


# ------------------------------------------------- LSP + ISP + DIP + DI
# Narrow interfaces: a printer need not be a scanner. Subtypes must be
# usable wherever their base is used (no surprising behaviour changes).


class Notifier(Protocol):
    def notify(self, message: str) -> None: ...


class EmailNotifier:
    def __init__(self) -> None:
        self.sent: list[str] = []

    def notify(self, message: str) -> None:
        self.sent.append(f"email:{message}")


class AlertService:  # depends on the interface, injected — never on a class
    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier

    def alert(self, message: str) -> None:
        self._notifier.notify(message)


# ------------------------------------------------- Composition over inheritance
class Engine:
    def start(self) -> str:
        return "engine started"


class Car:  # has-a Engine, not is-a Engine
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def start(self) -> str:
        return self._engine.start()


# ------------------------------------------------- Encapsulation / immutability
# Rich object: the rule lives inside the entity (Tell, Don't Ask).
@dataclass(frozen=True)
class Money:  # value object: equal by value, immutable
    amount: Decimal
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("money cannot be negative")

    def __add__(self, other: "Money") -> "Money":
        assert self.currency == other.currency
        return Money(self.amount + other.amount, self.currency)


class BankAccount:  # aggregate root: balance rule enforced inside
    def __init__(self, owner: str, balance: Money) -> None:
        self.owner = owner
        self._balance = balance

    @property
    def balance(self) -> Money:
        return self._balance

    def withdraw(self, amount: Money) -> None:
        if amount.amount > self._balance.amount:
            raise ValueError("insufficient funds")
        self._balance = Money(self._balance.amount - amount.amount,
                              self._balance.currency)


# ------------------------------------------------- Factory + Builder
class Payment(ABC):
    @abstractmethod
    def pay(self, amount: Money) -> str: ...


class CardPayment(Payment):
    def pay(self, amount: Money) -> str:
        return f"card charged {amount.amount} {amount.currency}"


class CashPayment(Payment):
    def pay(self, amount: Money) -> str:
        return f"cash received {amount.amount} {amount.currency}"


class PaymentFactory:  # (abstract) factory: callers never `new` a concrete class
    _kinds: dict[str, type[Payment]] = {"card": CardPayment, "cash": CashPayment}

    @classmethod
    def create(cls, kind: str) -> Payment:
        try:
            return cls._kinds[kind]()
        except KeyError:
            raise ValueError(f"unknown payment kind: {kind}") from None


@dataclass
class Report:  # built step by step; no 12-argument constructor
    title: str = ""
    lines: list[str] = field(default_factory=list)
    footer: str = ""


class ReportBuilder:
    def __init__(self) -> None:
        self._report = Report()

    def with_title(self, title: str) -> "ReportBuilder":
        self._report.title = title
        return self

    def add_line(self, line: str) -> "ReportBuilder":
        self._report.lines.append(line)
        return self

    def with_footer(self, footer: str) -> "ReportBuilder":
        self._report.footer = footer
        return self

    def build(self) -> Report:
        return copy.deepcopy(self._report)


# ------------------------------------------------- Adapter + Strategy
class LegacyPrinter:  # a foreign interface we cannot change
    def print_raw(self, text: str) -> str:
        return f"[legacy] {text}"


class Printer(Protocol):
    def print(self, text: str) -> str: ...


class LegacyPrinterAdapter:  # adapts legacy to the interface we program against
    def __init__(self, legacy: LegacyPrinter) -> None:
        self._legacy = legacy

    def print(self, text: str) -> str:
        return self._legacy.print_raw(text)


class DiscountStrategy(Protocol):
    def apply(self, price: Money) -> Money: ...


class NoDiscount:
    def apply(self, price: Money) -> Money:
        return price


class TenPercentDiscount:
    def apply(self, price: Money) -> Money:
        return Money(price.amount * Decimal("0.9"), price.currency)


class Checkout:  # behaviour injected as a strategy object
    def __init__(self, discount: DiscountStrategy) -> None:
        self._discount = discount

    def total(self, price: Money) -> Money:
        return self._discount.apply(price)


# ------------------------------------------------- Decorator + Proxy (cache)
def logged(fn: Callable) -> Callable:  # decorator: add behaviour, don't edit fn
    def wrapper(*args, **kwargs):
        result = fn(*args, **kwargs)
        wrapper.calls.append((fn.__name__, result))  # type: ignore[attr-defined]
        return result

    wrapper.calls = []  # type: ignore[attr-defined]
    return wrapper


@logged
def greet(name: str) -> str:
    return f"hello {name}"


class SlowPricer:
    def price(self, sku: str) -> Money:
        return Money(Decimal("42.00"))


class CachingPricer:  # proxy: same interface, adds caching, delegates the rest
    def __init__(self, inner: SlowPricer) -> None:
        self._inner = inner
        self._cache: dict[str, Money] = {}
        self.inner_calls = 0

    def price(self, sku: str) -> Money:
        if sku not in self._cache:
            self.inner_calls += 1
            self._cache[sku] = self._inner.price(sku)
        return self._cache[sku]


# ------------------------------------------------- Observer + Command + State
class EventBus:  # observer: publishers never know their subscribers
    def __init__(self) -> None:
        self._subs: dict[str, list[Callable]] = {}

    def subscribe(self, event: str, fn: Callable) -> None:
        self._subs.setdefault(event, []).append(fn)

    def publish(self, event: str, payload) -> None:
        for fn in self._subs.get(event, []):
            fn(payload)


class Command(ABC):
    @abstractmethod
    def execute(self) -> str: ...

    @abstractmethod
    def undo(self) -> str: ...


class Light:
    def __init__(self) -> None:
        self.on = False


class SwitchOnCommand(Command):
    def __init__(self, light: Light) -> None:
        self._light = light

    def execute(self) -> str:
        self._light.on = True
        return "on"

    def undo(self) -> str:
        self._light.on = False
        return "off"


class DoorState(ABC):  # state pattern: behaviour lives in state objects
    @abstractmethod
    def open(self) -> str: ...


class ClosedDoor(DoorState):
    def open(self) -> str:
        return "door opened"


class OpenDoor(DoorState):
    def open(self) -> str:
        return "already open"


class Door:
    def __init__(self) -> None:
        self.state: DoorState = ClosedDoor()

    def open(self) -> str:
        result = self.state.open()
        self.state = OpenDoor()
        return result


# ------------------------------------------------- Template Method + Prototype
class ReportExporter(ABC):  # skeleton fixed; one hook varies
    def export(self) -> str:
        header = self.header()
        return f"{header}\n{self.body()}"

    @abstractmethod
    def header(self) -> str: ...

    def body(self) -> str:
        return "body"


class CsvExporter(ReportExporter):
    def header(self) -> str:
        return "csv-header"


class ShapePrototype:  # clone from a prototype instead of rebuilding
    def __init__(self, kind: str, size: float) -> None:
        self.kind, self.size = kind, size

    def clone_with_size(self, size: float) -> "ShapePrototype":
        clone = copy.copy(self)
        clone.size = size
        return clone


# ------------------------------------------------- Singleton via DI container
class Config:  # one shared instance, created once by the container
    def __init__(self) -> None:
        self.app_name = "living-pen"


class Container:  # poor-man's DI container: singletons created eagerly
    def __init__(self) -> None:
        self.config = Config()  # eager: created before any thread starts

    def alert_service(self) -> AlertService:
        return AlertService(EmailNotifier())


# ------------------------------------------------- Retry + Circuit Breaker
def call_with_retry(fn: Callable, attempts: int = 3) -> object:
    last: Exception | None = None
    for _ in range(attempts):
        try:
            return fn()
        except Exception as exc:  # transient failure: retry, don't crash
            last = exc
    raise last  # type: ignore[misc]


class CircuitBreaker:  # fail fast once a dependency is clearly down
    def __init__(self, threshold: int = 2) -> None:
        self.threshold, self.failures, self.open = threshold, 0, False

    def call(self, fn: Callable):
        if self.open:
            raise RuntimeError("circuit open")
        try:
            result = fn()
        except Exception:
            self.failures += 1
            if self.failures >= self.threshold:
                self.open = True
            raise
        self.failures = 0
        return result


# ------------------------------------------------- Tiny event-sourced store
class EventStore:  # state = fold over events; history is the truth
    def __init__(self) -> None:
        self.events: list[dict] = []

    def append(self, event: dict) -> None:
        self.events.append(event)

    def balance_for(self, account: str) -> Decimal:
        total = Decimal("0")
        for e in self.events:
            if e["account"] != account:
                continue
            total += e["amount"] if e["type"] == "deposit" else -e["amount"]
        return total


def main() -> None:
    assert AreaCalculator().total([Circle(1), Rectangle(2, 3)]) > 9.14
    # LSP: any Shape works; OCP: add a shape, never touch the calculator.
    mail = EmailNotifier()
    AlertService(mail).alert("hi")
    assert mail.sent == ["email:hi"]
    assert Car(Engine()).start() == "engine started"
    acc = BankAccount("ana", Money(Decimal("100")))
    acc.withdraw(Money(Decimal("30")))
    assert acc.balance.amount == Decimal("70")
    try:
        acc.withdraw(Money(Decimal("1000")))
        raise AssertionError("overdraft must fail")
    except ValueError:
        pass
    assert Money(Decimal("5")) + Money(Decimal("7")) == Money(Decimal("12"))
    assert PaymentFactory.create("card").pay(Money(Decimal("10"))) == "card charged 10 USD"
    rep = ReportBuilder().with_title("T").add_line("a").with_footer("F").build()
    assert (rep.title, rep.lines, rep.footer) == ("T", ["a"], "F")
    assert LegacyPrinterAdapter(LegacyPrinter()).print("x") == "[legacy] x"
    assert Checkout(TenPercentDiscount()).total(Money(Decimal("100"))).amount == Decimal("90.0")
    assert greet("pen") == "hello pen" and greet.calls[-1][0] == "greet"
    pricer = CachingPricer(SlowPricer())
    pricer.price("A"); pricer.price("A")
    assert pricer.inner_calls == 1  # proxy cached the second call
    bus = EventBus()
    seen: list = []
    bus.subscribe("order.created", seen.append)
    bus.publish("order.created", {"id": 1})
    assert seen == [{"id": 1}]
    light = Light()
    cmd = SwitchOnCommand(light)
    assert cmd.execute() == "on" and light.on and cmd.undo() == "off"
    door = Door()
    assert door.open() == "door opened" and door.open() == "already open"
    assert CsvExporter().export() == "csv-header\nbody"
    proto = ShapePrototype("circle", 1)
    assert proto.clone_with_size(5).size == 5 and proto.size == 1
    container = Container()
    assert container.config is container.config  # one instance, eagerly built
    flaky = {"n": 0}

    def sometimes_fails():
        flaky["n"] += 1
        if flaky["n"] < 3:
            raise ConnectionError("down")
        return "ok"

    assert call_with_retry(sometimes_fails) == "ok"
    breaker = CircuitBreaker(threshold=2)
    for _ in range(2):
        try:
            breaker.call(lambda: (_ for _ in ()).throw(RuntimeError("boom")))
        except RuntimeError:
            pass
    assert breaker.open
    store = EventStore()
    store.append({"type": "deposit", "account": "ana", "amount": Decimal("50")})
    store.append({"type": "withdraw", "account": "ana", "amount": Decimal("20")})
    assert store.balance_for("ana") == Decimal("30")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
