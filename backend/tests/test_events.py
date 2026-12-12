import unittest
from datetime import datetime, timedelta, timezone

from app.db import connect
from app.domain.booking_rules import BookingRejected
from app.services.booking import BookingService
from app.services.events import EventError, EventService, Forbidden

NOW = datetime(2027, 1, 1, tzinfo=timezone.utc)
ADMIN, USER = {"admin": True}, {"admin": False}


def event(**changes):
    return {"code": "E1", "name": "Rock Night", "venue": "Town Hall", "category": "concert",
            "starts_at": NOW + timedelta(days=2), "price": 50000, "seats": 10, **changes}


class EventServiceTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        with self.db:
            self.db.execute("INSERT INTO users VALUES (1,'u@x.com',x'00',x'00',0)")
        self.events = EventService(self.db)
        self.id = self.events.add(ADMIN, event())

    def codes(self, **filters):
        return [e["code"] for e in self.events.search(NOW, **filters)]

    def test_only_admin_can_change_events(self):
        for call in (lambda: self.events.add(USER, event(code="E2")),
                     lambda: self.events.update(USER, self.id, {"name": "x"}),
                     lambda: self.events.add_seats(USER, self.id, 5),
                     lambda: self.events.delete(USER, self.id, NOW)):
            with self.assertRaises(Forbidden):
                call()

    def test_event_code_is_unique_on_add_and_update(self):
        other = self.events.add(ADMIN, event(code="E2"))
        for call in (lambda: self.events.add(ADMIN, event(code="e1")),
                     lambda: self.events.update(ADMIN, other, {"code": "E1"})):
            with self.assertRaisesRegex(EventError, "code"):
                call()

    def test_rejects_invalid_fields(self):
        for bad in ({"name": " "}, {"category": "rave"}, {"price": -1}, {"seats": 1.5},
                    {"starts_at": datetime(2027, 1, 5)}, {"id": 9}):
            with self.subTest(bad=bad), self.assertRaises(EventError):
                self.events.update(ADMIN, self.id, bad)

    def test_search_filters_upcoming_events(self):
        self.events.add(ADMIN, event(code="OLD", starts_at=NOW - timedelta(days=1)))
        self.events.add(ADMIN, event(code="E2", name="Cup Final", venue="Arena",
                                     category="sports", price=90000,
                                     starts_at=NOW + timedelta(days=9)))
        self.assertEqual(self.codes(), ["E1", "E2"])
        self.assertEqual(self.codes(name="cup"), ["E2"])
        self.assertEqual(self.codes(venue="town", category="concert"), ["E1"])
        self.assertEqual(self.codes(min_price=60000), ["E2"])
        self.assertEqual(self.codes(max_price=60000), ["E1"])
        self.assertEqual(self.codes(date_from=NOW + timedelta(days=5)), ["E2"])
        self.assertEqual(self.codes(date_to=NOW + timedelta(days=5)), ["E1"])
        self.assertEqual(self.codes(name="%"), [])

    def test_add_seats(self):
        self.events.add_seats(ADMIN, self.id, 5)
        self.assertEqual(self.events.search(NOW)[0]["seats"], 15)
        for seats in (0, -1, 2.5):
            with self.assertRaises(EventError):
                self.events.add_seats(ADMIN, self.id, seats)

    def test_delete_refunds_in_full_and_blocks_new_bookings(self):
        bookings = BookingService(self.db)
        booking = bookings.book(1, self.id, 2, NOW)
        self.events.delete(ADMIN, self.id, NOW)
        row = self.db.execute("SELECT * FROM bookings WHERE id=?", (booking,)).fetchone()
        self.assertEqual((row["status"], row["refund"]), ("cancelled", 100000))
        self.assertEqual(self.codes(), [])
        with self.assertRaises(BookingRejected):
            bookings.book(1, self.id, 1, NOW)
