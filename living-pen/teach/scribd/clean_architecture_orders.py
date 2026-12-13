"""Clean architecture in miniature (order service), rebuilt from scratch.

Layers, inside out — dependencies point INWARD only:
  entities (Order, OrderItem)  <-  use cases (OrderService)
  <-  adapters (InMemoryOrderRepository, RestOrderController).

The core knows nothing about REST, SQL or any framework; swapping the
controller (REST -> CLI) or the repository (memory -> SQL) touches no
business logic. After Silen, "Clean Code Principles and Patterns" ch. 4.6.
Run: python3 clean_architecture_orders.py  (stdlib only)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Protocol


# ------------------------------------------------------------------ ENTITIES
@dataclass(frozen=True)
class OrderItem:  # value object: identity-free, equal by value
    sku: str
    unit_price: Decimal
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")
        if self.unit_price < 0:
            raise ValueError("price cannot be negative")

    def line_total(self) -> Decimal:
        return self.unit_price * self.quantity


class Order:  # aggregate root: only it may touch its items
    def __init__(self, order_id: str) -> None:
        self.id = order_id
        self._items: list[OrderItem] = []

    def add_item(self, item: OrderItem) -> None:
        self._items.append(item)  # rule: items only enter via the root

    @property
    def items(self) -> tuple[OrderItem, ...]:  # never leak the mutable list
        return tuple(self._items)

    def total(self) -> Decimal:
        return sum((i.line_total() for i in self._items), Decimal("0"))


# ------------------------------------------------------- USE CASES (core)
class OrderRepository(Protocol):  # port: the core defines what it needs
    def save(self, order: Order) -> None: ...
    def find(self, order_id: str) -> Order | None: ...


class OrderService:  # one use case per method; orchestrates, never stores
    def __init__(self, repo: OrderRepository) -> None:
        self._repo = repo

    def create_order(self, order_id: str, items: list[OrderItem]) -> Order:
        order = Order(order_id)
        for item in items:
            order.add_item(item)
        self._repo.save(order)
        return order

    def get_total(self, order_id: str) -> Decimal:
        order = self._repo.find(order_id)
        if order is None:
            raise KeyError(f"unknown order {order_id}")
        return order.total()


# ------------------------------------------------------- ADAPTERS (outside)
class InMemoryOrderRepository:  # output adapter: swappable for SQL later
    def __init__(self) -> None:
        self._store: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._store[order.id] = order

    def find(self, order_id: str) -> Order | None:
        return self._store.get(order_id)


class RestOrderController:  # input adapter: thin, delegates, no logic
    def __init__(self, service: OrderService) -> None:
        self._service = service

    def create_order(self, payload: dict) -> dict:
        items = [OrderItem(i["sku"], Decimal(str(i["price"])), int(i["qty"]))
                 for i in payload["items"]]
        order = self._service.create_order(payload["id"], items)
        return {"id": order.id, "total": str(order.total())}

    def get_total(self, order_id: str) -> dict:
        return {"id": order_id, "total": str(self._service.get_total(order_id))}


class CliOrderController:  # a second input adapter, same core, zero changes
    def __init__(self, service: OrderService) -> None:
        self._service = service

    def show_total(self, order_id: str) -> str:
        return f"order {order_id} total: {self._service.get_total(order_id)}"


def main() -> None:
    service = OrderService(InMemoryOrderRepository())
    rest = RestOrderController(service)
    created = rest.create_order({"id": "ord-1", "items": [
        {"sku": "pen", "price": "12.50", "qty": 2},
        {"sku": "ink", "price": "3.00", "qty": 1},
    ]})
    assert created == {"id": "ord-1", "total": "28.00"}, created
    assert rest.get_total("ord-1") == {"id": "ord-1", "total": "28.00"}
    # Same core through a CLI adapter — no business-logic change at all.
    assert CliOrderController(service).show_total("ord-1") == "order ord-1 total: 28.00"
    try:
        service.get_total("nope")
        raise AssertionError("unknown order must fail")
    except KeyError:
        pass
    # Aggregate root guards its items: no outside code can mutate the list.
    order = service._repo.find("ord-1")  # type: ignore[attr-defined]
    assert isinstance(order.items, tuple) and len(order.items) == 2
    print("CLEAN ARCHITECTURE CHECKS PASSED")


if __name__ == "__main__":
    main()
