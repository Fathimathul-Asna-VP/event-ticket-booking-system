import unittest
from datetime import datetime, timedelta, timezone

from app.domain.booking_rules import BookingRejected, check_booking

NOW = datetime(2027, 1, 1, tzinfo=timezone.utc)
LATER = NOW + timedelta(days=1)


class BookingRulesTest(unittest.TestCase):
    def test_accepts_up_to_all_available_seats(self):
        for tickets in (1, 5):
            check_booking(tickets, 5, LATER, NOW)

    def test_rejects_invalid_ticket_counts(self):
        for tickets in (0, -1, 1.5, 2.0, "2", True, None, 6):
            with self.subTest(tickets=tickets), self.assertRaises(BookingRejected):
                check_booking(tickets, 5, LATER, NOW)

    def test_rejects_past_or_starting_events(self):
        for starts_at in (NOW, NOW - timedelta(minutes=1)):
            with self.subTest(starts_at=starts_at), self.assertRaises(BookingRejected):
                check_booking(1, 5, starts_at, NOW)
