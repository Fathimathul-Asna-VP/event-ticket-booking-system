import unittest
from datetime import timedelta

from app.domain.booking_rules import BookingRejected
from tests.test_booking_service import NOW, BookingServiceTest as Base


class MyBookingsTest(unittest.TestCase):
    setUp, seats = Base.setUp, Base.seats

    def test_lists_own_bookings_and_whether_they_can_be_cancelled(self):
        self.service.book(1, 1, 2, NOW)
        mine = self.service.list_for(1, NOW)
        self.assertEqual((mine[0]["name"], mine[0]["total"], mine[0]["can_cancel"]),
                         ("Show", 100000, True))
        self.assertEqual(self.service.list_for(2, NOW), [])
        self.assertFalse(self.service.list_for(1, NOW + timedelta(days=3))[0]["can_cancel"])

    def test_preview_shows_refund_without_cancelling(self):
        booking = self.service.book(1, 1, 2, NOW)
        self.assertEqual(self.service.preview(1, booking, NOW + timedelta(hours=47)).fee, 50000)
        self.assertEqual(self.seats(), 1)
        with self.assertRaises(BookingRejected):
            self.service.preview(2, booking, NOW)


del Base
