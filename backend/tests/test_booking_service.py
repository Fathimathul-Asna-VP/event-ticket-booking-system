import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from app.db import connect
from app.domain.booking_rules import BookingRejected
from app.services.booking import BookingService

NOW = datetime(2027, 1, 1, tzinfo=timezone.utc)


class BookingServiceTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "test.db")
        self.db = connect(self.path)
        self.addCleanup(self.db.close)
        with self.db:
            for i in (1, 2):
                self.db.execute("INSERT INTO users VALUES (?,?,x'00',x'00',0)", (i, f"{i}@x.com"))
            self.db.execute("INSERT INTO events VALUES (1,'E1','Show','Hall','concert',?,50000,3,0)",
                            ((NOW + timedelta(days=2)).isoformat(),))
        self.service = BookingService(self.db)

    def seats(self):
        return self.db.execute("SELECT seats FROM events").fetchone()[0]

    def test_booking_stores_total_and_reduces_seats(self):
        booking = self.service.book(1, 1, 2, NOW)
        row = self.db.execute("SELECT * FROM bookings WHERE id=?", (booking,)).fetchone()
        self.assertEqual((row["total"], row["status"], self.seats()), (100000, "confirmed", 1))

    def test_cancel_refunds_and_returns_seats_only_once(self):
        booking = self.service.book(1, 1, 2, NOW)
        self.assertEqual(self.service.cancel(1, booking, NOW).refund, 100000)
        with self.assertRaises(BookingRejected):
            self.service.cancel(1, booking, NOW)
        self.assertEqual(self.seats(), 3)

    def test_only_the_owner_can_cancel(self):
        booking = self.service.book(1, 1, 1, NOW)
        with self.assertRaises(BookingRejected):
            self.service.cancel(2, booking, NOW)
        self.assertEqual(self.seats(), 2)

    def test_concurrent_buyers_never_oversell(self):
        def buy(_):
            db = connect(self.path)
            try:
                BookingService(db).book(1, 1, 1, NOW)
                return 1
            except BookingRejected:
                return 0
            finally:
                db.close()

        with ThreadPoolExecutor(10) as pool:
            sold = sum(pool.map(buy, range(20)))
        self.assertEqual((sold, self.seats()), (3, 0))
