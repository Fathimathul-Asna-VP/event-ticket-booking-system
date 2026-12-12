"""Booking and cancellation, each applied as a single transaction."""
import sqlite3
from datetime import datetime

from app.domain.booking_rules import BookingRejected, NotFound, check_booking
from app.domain.refund import RefundQuote, quote_refund


class BookingService:
    def __init__(self, db: sqlite3.Connection):
        self.db = db

    def book(self, user_id: int, event_id: int, tickets: int, now: datetime) -> int:
        event = self.db.execute("SELECT * FROM events WHERE id=? AND deleted=0", (event_id,)).fetchone()
        if not event:
            raise NotFound("Event not found")
        check_booking(tickets, event["seats"], datetime.fromisoformat(event["starts_at"]), now)
        with self.db:
            # The WHERE clause re-checks seats atomically, so rival buyers cannot oversell.
            taken = self.db.execute("UPDATE events SET seats = seats - ? WHERE id=? AND seats >= ? AND deleted=0",
                                    (tickets, event_id, tickets)).rowcount
            if not taken:
                raise BookingRejected("Not enough seats are available")
            return self.db.execute(
                "INSERT INTO bookings (user_id, event_id, tickets, unit_price, total, booked_at)"
                " VALUES (?,?,?,?,?,?)",
                (user_id, event_id, tickets, event["price"], event["price"] * tickets,
                 now.isoformat())).lastrowid

    def list_for(self, user_id: int, now: datetime) -> list[dict]:
        rows = self.db.execute(
            "SELECT b.*, e.name, e.venue, e.starts_at FROM bookings b"
            " JOIN events e ON e.id = b.event_id WHERE b.user_id=? ORDER BY b.id DESC", (user_id,))
        return [{**dict(r), "can_cancel": r["status"] == "confirmed"
                 and datetime.fromisoformat(r["starts_at"]) > now} for r in rows]

    def preview(self, user_id: int, booking_id: int, now: datetime) -> RefundQuote:
        """What cancelling now would cost. Changes nothing."""
        row = self._find(user_id, booking_id)
        if row["status"] != "confirmed":
            raise BookingRejected("This booking is already cancelled")
        return quote_refund(row["unit_price"], row["tickets"],
                            datetime.fromisoformat(row["starts_at"]), now)

    def _find(self, user_id: int, booking_id: int) -> sqlite3.Row:
        row = self.db.execute(
            "SELECT b.*, e.starts_at FROM bookings b JOIN events e ON e.id = b.event_id"
            " WHERE b.id=? AND b.user_id=?", (booking_id, user_id)).fetchone()
        if not row:
            raise NotFound("Booking not found")
        return row

    def cancel(self, user_id: int, booking_id: int, now: datetime) -> RefundQuote:
        row = self._find(user_id, booking_id)
        quote = quote_refund(row["unit_price"], row["tickets"],
                             datetime.fromisoformat(row["starts_at"]), now)
        with self.db:
            changed = self.db.execute(
                "UPDATE bookings SET status='cancelled', refund=?"
                " WHERE id=? AND status='confirmed'", (quote.refund, booking_id)).rowcount
            if not changed:
                raise BookingRejected("This booking is already cancelled")
            self.db.execute("UPDATE events SET seats = seats + ? WHERE id=?",
                            (row["tickets"], row["event_id"]))
        return quote
