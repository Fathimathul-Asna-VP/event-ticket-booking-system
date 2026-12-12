import unittest
from datetime import datetime, timedelta, timezone

from app.domain.refund import CancellationClosed, quote_refund

START = datetime(2027, 1, 10, 18, 0, tzinfo=timezone.utc)


def quote(hours_before, tickets=4, unit_price=50_000):
    return quote_refund(unit_price, tickets, START, START - timedelta(hours=hours_before))


class RefundPolicyTest(unittest.TestCase):
    def test_fee_grows_as_event_approaches(self):
        cases = [(48, 0), (24, 0), (23.9, 12_500), (12, 12_500),
                 (11.9, 25_000), (6, 25_000), (5.9, 50_000), (0.01, 50_000)]
        for hours, fee in cases:
            with self.subTest(hours=hours):
                result = quote(hours)
                self.assertEqual(result.fee, fee)
                self.assertEqual(result.refund, 200_000 - fee)

    def test_single_ticket_in_last_hours_gets_nothing_back(self):
        self.assertEqual(quote(1, tickets=1).refund, 0)

    def test_cannot_cancel_once_event_has_started(self):
        for hours in (0, -1):
            with self.subTest(hours=hours), self.assertRaises(CancellationClosed):
                quote(hours)
