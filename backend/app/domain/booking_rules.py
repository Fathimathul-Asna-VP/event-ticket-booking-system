"""Rules a booking request must satisfy before any seat is reserved."""
from datetime import datetime


class BookingRejected(Exception):
    """Raised with a user-facing reason when a booking is not allowed."""


class NotFound(BookingRejected):
    """The event or booking does not exist for this user."""


def check_booking(tickets: object, seats_available: int, starts_at: datetime, now: datetime) -> None:
    # `type` rather than `isinstance`, because bool is a subclass of int.
    if type(tickets) is not int or tickets < 1:
        raise BookingRejected("Tickets must be a whole number of at least 1")
    if starts_at <= now:
        raise BookingRejected("This event has already started")
    if tickets > seats_available:
        raise BookingRejected(f"Only {seats_available} seats are available")
