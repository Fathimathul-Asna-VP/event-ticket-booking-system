"""Event management (admin only) and search."""
import sqlite3
from datetime import datetime, timezone

CATEGORIES = {"concert", "conference", "sports", "theatre", "other"}
FIELDS = ("code", "name", "venue", "category", "starts_at", "price", "seats")


class EventError(Exception):
    """Raised with a user-facing reason."""


class Forbidden(EventError):
    """Raised when a non-admin attempts an admin action."""


class MissingEvent(EventError):
    """No live event has this id."""


def _require_admin(actor: dict) -> None:
    if not actor.get("admin"):
        raise Forbidden("Admin access is required")


def _utc(value: object) -> str:
    """Store every time in UTC so that text comparison matches time order."""
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise EventError("Date and time must include a time zone")
    return value.astimezone(timezone.utc).isoformat()


def _clean(data: dict) -> dict:
    clean = {}
    for field, value in data.items():
        if field not in FIELDS:
            raise EventError(f"Unknown field: {field}")
        if field == "starts_at":
            value = _utc(value)
        elif field in ("price", "seats"):
            if type(value) is not int or value < 0:
                raise EventError(f"{field} must be a whole number, 0 or more")
        elif not isinstance(value, str) or not value.strip():
            raise EventError(f"{field} is required")
        else:
            value = value.strip()
        if field == "category" and value not in CATEGORIES:
            raise EventError("Unknown category")
        clean[field] = value
    return clean


class EventService:
    def __init__(self, db: sqlite3.Connection):
        self.db = db

    def _write(self, sql: str, params: tuple) -> sqlite3.Cursor:
        try:
            with self.db:
                return self.db.execute(sql, params)
        except sqlite3.IntegrityError:
            raise EventError("An event with this code already exists") from None

    def add(self, actor: dict, data: dict) -> int:
        _require_admin(actor)
        clean = _clean(data)
        if set(clean) != set(FIELDS):
            raise EventError("All event fields are required")
        # Column names come from the FIELDS whitelist, never from raw input.
        return self._write(
            f"INSERT INTO events ({','.join(clean)}) VALUES ({','.join('?' * len(clean))})",
            tuple(clean.values())).lastrowid

    def update(self, actor: dict, event_id: int, changes: dict) -> None:
        _require_admin(actor)
        clean = _clean(changes)
        if not clean:
            raise EventError("Nothing to update")
        sets = ",".join(f"{field}=?" for field in clean)
        if not self._write(f"UPDATE events SET {sets} WHERE id=? AND deleted=0",
                           (*clean.values(), event_id)).rowcount:
            raise MissingEvent("Event not found")

    def add_seats(self, actor: dict, event_id: int, seats: int) -> None:
        _require_admin(actor)
        if type(seats) is not int or seats < 1:
            raise EventError("Seats must be a whole number of at least 1")
        if not self._write("UPDATE events SET seats = seats + ? WHERE id=? AND deleted=0",
                           (seats, event_id)).rowcount:
            raise MissingEvent("Event not found")

    def delete(self, actor: dict, event_id: int, now: datetime) -> None:
        """Soft delete, keeping history. Upcoming bookings are refunded in full."""
        _require_admin(actor)
        with self.db:
            if not self.db.execute("UPDATE events SET deleted=1 WHERE id=? AND deleted=0",
                                   (event_id,)).rowcount:
                raise MissingEvent("Event not found")
            self.db.execute(
                "UPDATE bookings SET status='cancelled', refund=total"
                " WHERE event_id=? AND status='confirmed'"
                " AND (SELECT starts_at FROM events WHERE id=?) > ?",
                (event_id, event_id, _utc(now)))

    def search(self, now: datetime, name=None, venue=None, category=None,
               date_from=None, date_to=None, min_price=None, max_price=None) -> list[dict]:
        """Upcoming events, soonest first. With no filters this is the event list."""
        where, params = ["deleted=0", "starts_at > ?"], [_utc(now)]
        filters = (
            ("instr(lower(name), lower(?))", name),
            ("instr(lower(venue), lower(?))", venue),
            ("category = ?", category),
            ("starts_at >= ?", date_from and _utc(date_from)),
            ("starts_at <= ?", date_to and _utc(date_to)),
            ("price >= ?", min_price),
            ("price <= ?", max_price),
        )
        for clause, value in filters:
            if value is not None:
                where.append(clause)
                params.append(value)
        rows = self.db.execute(
            f"SELECT * FROM events WHERE {' AND '.join(where)} ORDER BY starts_at", params)
        return [dict(row) for row in rows]
