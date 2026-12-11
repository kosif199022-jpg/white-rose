"""Clean Architecture in Python — auction example (lesson companion).

Implements, in miniature, the design taught by Sebastian Buczynski,
"Implementing the Clean Architecture in Python" (Scribd doc 697431419):
four layers (Domain / Application / Infrastructure / External world),
the Dependency Rule, rich Entities, Use Cases with Input/Output DTOs,
Ports & Adapters, a tiny DI container, CQRS (Command Bus + Query Bus),
Domain Events via an Event Bus, and a small Event-Sourcing aggregate.

Run:  python3 clean_architecture_auction.py        (demo)
       python3 -m unittest test_auction -v          (tests)
Only the standard library is used.
"""
from __future__ import annotations

import abc
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Callable, Dict, List, Optional, Type
from uuid import UUID, uuid4


# ---------------------------------------------------------------------------
# DOMAIN — pure Python, no imports from outer layers (Dependency Rule).
# ---------------------------------------------------------------------------

class AuctionError(Exception):
    """Base domain error."""


class BidTooLow(AuctionError):
    pass


class AuctionEnded(AuctionError):
    pass


class BidNotFound(AuctionError):
    pass


@dataclass(frozen=True)
class Money:
    """Value Object: immutable, validated at construction, compared by value."""
    currency: str
    amount: Decimal

    def __post_init__(self) -> None:
        if not self.currency or len(self.currency) != 3:
            raise ValueError("currency must be a 3-letter code")
        if self.amount < 0:
            raise ValueError("amount must not be negative")

    def __gt__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount > other.amount

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError("cannot compare Money in different currencies")


BidderId = int
AuctionId = int


@dataclass(frozen=True)
class Bid:
    bidder_id: BidderId
    amount: Money


# --- Domain Events: facts in the past tense, plain data (frozen dataclasses).
@dataclass(frozen=True)
class WinningBidPlaced:
    auction_id: AuctionId
    bidder_id: BidderId
    amount: Money


@dataclass(frozen=True)
class BidderHasBeenOverbid:
    auction_id: AuctionId
    bidder_id: BidderId
    new_price: Money


@dataclass(frozen=True)
class AuctionEndedEvent:
    auction_id: AuctionId
    winner_id: Optional[BidderId]


Event = object  # any frozen dataclass event


class Auction:
    """Rich Entity: guards the invariants, never anemic.

    Invariants: a bid must beat the current price; no bids after the end;
    the current price always equals the highest bid (or the starting price);
    withdrawing the winning bid restores the previous price.
    """

    def __init__(self, auction_id: AuctionId, title: str,
                 starting_price: Money, ends_at: Optional[object] = None) -> None:
        self.id = auction_id
        self.title = title
        self._starting_price = starting_price
        self._bids: List[Bid] = []
        self._ended = False
        self._pending_events: List[Event] = []

    # -- queries (no state change) -----------------------------------------
    @property
    def current_price(self) -> Money:
        return self._bids[-1].amount if self._bids else self._starting_price

    @property
    def winners(self) -> List[BidderId]:
        return [self._bids[-1].bidder_id] if self._bids else []

    @property
    def is_ended(self) -> bool:
        return self._ended

    # -- commands (change state, return the events they caused) ------------
    def place_bid(self, bidder_id: BidderId, amount: Money) -> List[Event]:
        if self._ended:
            raise AuctionEnded("auction has ended")
        if not amount > self.current_price:
            raise BidTooLow(f"bid {amount} must beat {self.current_price}")
        old_winner = self.winners[0] if self.winners else None
        self._bids.append(Bid(bidder_id, amount))
        events: List[Event] = [WinningBidPlaced(self.id, bidder_id, amount)]
        if old_winner is not None and old_winner != bidder_id:
            events.append(BidderHasBeenOverbid(self.id, old_winner, amount))
        self._pending_events.extend(events)
        return events

    def withdraw_bid(self, bidder_id: BidderId) -> List[Event]:
        for i, bid in enumerate(self._bids):
            if bid.bidder_id == bidder_id:
                del self._bids[i]
                return []
        raise BidNotFound(f"no bid by bidder {bidder_id}")

    def end(self) -> List[Event]:
        self._ended = True
        event = AuctionEndedEvent(self.id, self.winners[0] if self.winners else None)
        self._pending_events.append(event)
        return [event]

    @property
    def domain_events(self) -> List[Event]:
        """Copy of pending events, for the Repository to emit on save."""
        return list(self._pending_events)

    def clear_events(self) -> None:
        self._pending_events.clear()


# ---------------------------------------------------------------------------
# APPLICATION — Use Cases, Ports (interfaces), DTOs, Commands & Queries.
# ---------------------------------------------------------------------------

class AuctionsRepository(abc.ABC):
    """Port: what the Application needs from persistence, nothing more."""

    @abc.abstractmethod
    def get(self, auction_id: AuctionId) -> Auction: ...

    @abc.abstractmethod
    def save(self, auction: Auction) -> None: ...


class EventBus(abc.ABC):
    @abc.abstractmethod
    def emit(self, event: Event) -> None: ...

    @abc.abstractmethod
    def subscribe(self, event_cls: Type, listener: Callable) -> None: ...


@dataclass(frozen=True)
class PlacingBidInputDto:
    bidder_id: BidderId
    auction_id: AuctionId
    amount: Money


@dataclass(frozen=True)
class PlacingBidOutputDto:
    is_winning: bool
    current_price: Money


class PlacingBidOutputBoundary(abc.ABC):
    @abc.abstractmethod
    def present(self, output: PlacingBidOutputDto) -> None: ...


class PlacingBid:
    """Use Case: one business scenario, one public method.

    Flow: load Entity via the Port -> tell the Entity what to do
    (Tell, Don't Ask) -> save via the Port -> present the result.
    """

    def __init__(self, repo: AuctionsRepository,
                 output_boundary: PlacingBidOutputBoundary) -> None:
        self._repo = repo
        self._output_boundary = output_boundary

    def execute(self, dto: PlacingBidInputDto) -> None:
        auction = self._repo.get(dto.auction_id)
        auction.place_bid(dto.bidder_id, dto.amount)
        self._repo.save(auction)
        self._output_boundary.present(PlacingBidOutputDto(
            is_winning=dto.bidder_id in auction.winners,
            current_price=auction.current_price,
        ))


# --- CQRS: Commands change state and return nothing; Queries only read. ---
@dataclass(frozen=True)
class PlaceBidCommand:
    bidder_id: BidderId
    auction_id: AuctionId
    amount: Money


@dataclass(frozen=True)
class GetAuctionDetailsQuery:
    auction_id: AuctionId


@dataclass(frozen=True)
class AuctionDetailsDto:
    auction_id: AuctionId
    title: str
    current_price: Money
    winners: List[BidderId]
    ended: bool


class CommandBus:
    def __init__(self) -> None:
        self._handlers: Dict[Type, Callable] = {}

    def register(self, cmd_cls: Type, handler: Callable) -> None:
        self._handlers[cmd_cls] = handler

    def dispatch(self, command) -> None:  # commands never return a result
        self._handlers[type(command)](command)


class QueryBus:
    def __init__(self) -> None:
        self._handlers: Dict[Type, Callable] = {}

    def register(self, query_cls: Type, handler: Callable) -> None:
        self._handlers[query_cls] = handler

    def dispatch(self, query):
        return self._handlers[type(query)](query)


# ---------------------------------------------------------------------------
# INFRASTRUCTURE — Adapters: concrete, swappable, depend on Application.
# ---------------------------------------------------------------------------

class InMemoryEventBus(EventBus):
    def __init__(self) -> None:
        self._listeners: Dict[Type, List[Callable]] = {}

    def subscribe(self, event_cls: Type, listener: Callable) -> None:
        self._listeners.setdefault(event_cls, []).append(listener)

    def emit(self, event: Event) -> None:
        for listener in self._listeners.get(type(event), []):
            listener(event)


class InMemoryAuctionsRepository(AuctionsRepository):
    """Adapter: also the place where pending Domain Events reach the bus."""

    def __init__(self, event_bus: EventBus) -> None:
        self._store: Dict[AuctionId, Auction] = {}
        self._event_bus = event_bus

    def add(self, auction: Auction) -> None:
        self._store[auction.id] = auction

    def get(self, auction_id: AuctionId) -> Auction:
        try:
            return self._store[auction_id]
        except KeyError:
            raise AuctionError(f"auction {auction_id} not found")

    def save(self, auction: Auction) -> None:
        self._store[auction.id] = auction
        for event in auction.domain_events:
            self._event_bus.emit(event)
        auction.clear_events()


class RecordingPresenter(PlacingBidOutputBoundary):
    def __init__(self) -> None:
        self.presented: List[PlacingBidOutputDto] = []

    def present(self, output: PlacingBidOutputDto) -> None:
        self.presented.append(output)


class OverbidNotifier:
    """Event listener: a side effect (e-mail) that does NOT belong in a Use Case."""

    def __init__(self) -> None:
        self.sent: List[BidderHasBeenOverbid] = []

    def __call__(self, event: BidderHasBeenOverbid) -> None:
        self.sent.append(event)  # in production: render template + send mail


def get_auction_details(repo: AuctionsRepository):
    """Query Handler: reads straight from the store, no Entity rules needed."""
    def handler(query: GetAuctionDetailsQuery) -> AuctionDetailsDto:
        a = repo.get(query.auction_id)
        return AuctionDetailsDto(a.id, a.title, a.current_price, a.winners, a.is_ended)
    return handler


# ---------------------------------------------------------------------------
# EVENT SOURCING (Appendix B) — state rebuilt by replaying an event stream.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class OrderDrafted:
    customer_id: int


@dataclass(frozen=True)
class OrderConfirmed:
    pass


class Order:
    """Aggregate: current state is a fold over its events; never overwritten."""

    def __init__(self, events: List[object]) -> None:
        self.customer_id: Optional[int] = None
        self.status = "DRAFT"
        self.version = 0
        for event in events:
            self._apply(event)
            self.version += 1

    def _apply(self, event: object) -> None:
        if isinstance(event, OrderDrafted):
            self.customer_id = event.customer_id
        elif isinstance(event, OrderConfirmed):
            if self.status != "DRAFT":
                raise AuctionError("only a draft order can be confirmed")
            self.status = "CONFIRMED"

    @classmethod
    def draft(cls, customer_id: int) -> "Order":
        return cls([OrderDrafted(customer_id)])

    def confirm(self) -> OrderConfirmed:
        event = OrderConfirmed()
        self._apply(event)
        self.version += 1
        return event


# ---------------------------------------------------------------------------
# COMPOSITION ROOT — the only place that knows concrete classes (DI by hand).
# ---------------------------------------------------------------------------

class Container:
    """Tiny IoC container: wiring lives here, never inside Domain/Application."""

    def __init__(self) -> None:
        self.event_bus: EventBus = InMemoryEventBus()
        self.repo = InMemoryAuctionsRepository(self.event_bus)
        self.presenter = RecordingPresenter()
        self.notifier = OverbidNotifier()
        self.event_bus.subscribe(BidderHasBeenOverbid, self.notifier)
        self.use_case = PlacingBid(self.repo, self.presenter)
        self.command_bus = CommandBus()
        self.command_bus.register(
            PlaceBidCommand,
            lambda cmd: self.use_case.execute(PlacingBidInputDto(
                cmd.bidder_id, cmd.auction_id, cmd.amount)),
        )
        self.query_bus = QueryBus()
        self.query_bus.register(GetAuctionDetailsQuery, get_auction_details(self.repo))


def demo() -> None:
    c = Container()
    usd = lambda cents: Money("USD", Decimal(cents) / 100)
    auction = Auction(1, "Vintage camera", usd("10000"))
    c.repo.add(auction)
    c.use_case.execute(PlacingBidInputDto(7, 1, usd("12000")))
    c.command_bus.dispatch(PlaceBidCommand(9, 1, usd("15000")))
    print("presented:", c.presenter.presented)
    print("overbid mails:", c.notifier.sent)
    print("details:", c.query_bus.dispatch(GetAuctionDetailsQuery(1)))
    order = Order.draft(customer_id=42)
    order.confirm()
    print("order:", order.status, "version:", order.version,
          "| replayed:", Order([OrderDrafted(42), OrderConfirmed()]).status)


if __name__ == "__main__":
    demo()
