"""Cancellation refund policy. Money is held as integer paise to avoid float error."""
from dataclasses import dataclass
from datetime import datetime, timedelta

# (minimum notice, fee as a percentage of ONE ticket), most generous first.
FEE_TIERS = (
    (timedelta(hours=24), 0),
    (timedelta(hours=12), 25),
    (timedelta(hours=6), 50),
    (timedelta(0), 100),
)


class CancellationClosed(Exception):
    """Raised when the event has already started."""


@dataclass(frozen=True)
class RefundQuote:
    fee: int
    refund: int


def quote_refund(unit_price: int, tickets: int, starts_at: datetime, now: datetime) -> RefundQuote:
    """Return the fee and refund for cancelling a whole booking at `now`."""
    notice = starts_at - now
    if notice <= timedelta(0):
        raise CancellationClosed("The event has already started")
    percent = next(p for minimum, p in FEE_TIERS if notice >= minimum)
    fee = unit_price * percent // 100
    return RefundQuote(fee=fee, refund=unit_price * tickets - fee)
