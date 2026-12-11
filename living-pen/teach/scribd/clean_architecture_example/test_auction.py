"""Tests for clean_architecture_auction.py — run: python3 -m unittest test_auction -v"""
import unittest
from decimal import Decimal

from clean_architecture_auction import (
    Auction, AuctionDetailsDto, AuctionEnded, BidderHasBeenOverbid, BidTooLow,
    CommandBus, Container, GetAuctionDetailsQuery, Money, Order, OrderConfirmed,
    OrderDrafted, PlaceBidCommand, PlacingBid, PlacingBidInputDto,
    PlacingBidOutputDto, RecordingPresenter, InMemoryAuctionsRepository,
    InMemoryEventBus, WinningBidPlaced,
)


def usd(amount: str) -> Money:
    return Money("USD", Decimal(amount))


class TestMoneyValueObject(unittest.TestCase):
    def test_immutable_and_validated(self):
        m = usd("10.00")
        with self.assertRaises(Exception):
            m.amount = Decimal("5")  # frozen dataclass
        with self.assertRaises(ValueError):
            Money("USD", Decimal("-1"))
        with self.assertRaises(ValueError):
            Money("US", Decimal("1"))

    def test_currency_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            usd("10") > Money("EUR", Decimal("9"))


class TestAuctionEntity(unittest.TestCase):
    def setUp(self):
        self.auction = Auction(1, "Camera", usd("10.00"))

    def test_untouched_price_is_starting_price(self):
        self.assertEqual(self.auction.current_price, usd("10.00"))
        self.assertEqual(self.auction.winners, [])

    def test_bid_must_beat_current_price(self):
        with self.assertRaises(BidTooLow):
            self.auction.place_bid(1, usd("10.00"))
        with self.assertRaises(BidTooLow):
            self.auction.place_bid(1, usd("9.99"))

    def test_winning_bid_updates_price_and_winner(self):
        events = self.auction.place_bid(7, usd("12.00"))
        self.assertEqual(self.auction.current_price, usd("12.00"))
        self.assertEqual(self.auction.winners, [7])
        self.assertEqual(events[0], WinningBidPlaced(1, 7, usd("12.00")))

    def test_overbid_emits_event_for_old_winner(self):
        self.auction.place_bid(7, usd("12.00"))
        events = self.auction.place_bid(9, usd("15.00"))
        self.assertIn(BidderHasBeenOverbid(1, 7, usd("15.00")), events)

    def test_no_bid_after_end(self):
        self.auction.end()
        with self.assertRaises(AuctionEnded):
            self.auction.place_bid(7, usd("99.00"))

    def test_withdraw_winning_bid_restores_previous_price(self):
        self.auction.place_bid(7, usd("12.00"))
        self.auction.place_bid(9, usd("15.00"))
        self.auction.withdraw_bid(9)
        self.assertEqual(self.auction.current_price, usd("12.00"))
        self.assertEqual(self.auction.winners, [7])


class TestPlacingBidUseCase(unittest.TestCase):
    def setUp(self):
        self.bus = InMemoryEventBus()
        self.repo = InMemoryAuctionsRepository(self.bus)
        self.repo.add(Auction(1, "Camera", usd("10.00")))
        self.presenter = RecordingPresenter()
        self.use_case = PlacingBid(self.repo, self.presenter)

    def test_happy_path_presents_winning_result(self):
        self.use_case.execute(PlacingBidInputDto(7, 1, usd("12.00")))
        self.assertEqual(self.presenter.presented,
                         [PlacingBidOutputDto(True, usd("12.00"))])

    def test_repository_emits_domain_events_on_save(self):
        seen = []
        self.bus.subscribe(BidderHasBeenOverbid, seen.append)
        self.use_case.execute(PlacingBidInputDto(7, 1, usd("12.00")))
        self.use_case.execute(PlacingBidInputDto(9, 1, usd("15.00")))
        self.assertEqual(seen, [BidderHasBeenOverbid(1, 7, usd("15.00"))])

    def test_use_case_works_with_a_fake_repo(self):
        """DI proof: the Use Case never touches a real database."""
        class FakeRepo:
            def __init__(self, auction):
                self.auction = auction
                self.saved = 0
            def get(self, _id):
                return self.auction
            def save(self, _auction):
                self.saved += 1
        fake = FakeRepo(Auction(2, "Lens", usd("5.00")))
        PlacingBid(fake, self.presenter).execute(PlacingBidInputDto(3, 2, usd("6.00")))
        self.assertEqual(fake.saved, 1)
        self.assertEqual(self.presenter.presented[0].current_price, usd("6.00"))


class TestCqrsBuses(unittest.TestCase):
    def test_command_then_query(self):
        c = Container()
        c.repo.add(Auction(1, "Camera", usd("10.00")))
        c.command_bus.dispatch(PlaceBidCommand(7, 1, usd("12.00")))
        details = c.query_bus.dispatch(GetAuctionDetailsQuery(1))
        self.assertEqual(details, AuctionDetailsDto(
            1, "Camera", usd("12.00"), [7], False))
        # commands return None by design
        self.assertIsNone(c.command_bus.dispatch(PlaceBidCommand(9, 1, usd("13.00"))))


class TestEventSourcing(unittest.TestCase):
    def test_replay_rebuilds_state(self):
        stream = [OrderDrafted(42), OrderConfirmed()]
        order = Order(stream)
        self.assertEqual((order.customer_id, order.status, order.version), (42, "CONFIRMED", 2))

    def test_double_confirm_rejected(self):
        order = Order.draft(1)
        order.confirm()
        with self.assertRaises(Exception):
            order.confirm()


if __name__ == "__main__":
    unittest.main()
