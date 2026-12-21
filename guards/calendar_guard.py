"""Event & blackout calendar guard for 7-14 DTE short options."""

from dataclasses import dataclass
from datetime import date
from typing import Iterable


@dataclass(frozen=True)
class CalendarCheckResult:
    blocked: bool
    overlapping_events: tuple[date, ...]
    reason: str


def check_event_window(
    trade_date: date,
    expiry_date: date,
    blackout_dates: Iterable[date],
) -> CalendarCheckResult:
    """Flag if any scheduled binary event falls inside [trade_date, expiry_date]."""
    if expiry_date < trade_date:
        raise ValueError("expiry_date cannot be earlier than trade_date")

    hits = tuple(
        sorted(d for d in blackout_dates if trade_date <= d <= expiry_date)
    )
    if hits:
        dates_str = ", ".join(d.isoformat() for d in hits)
        return CalendarCheckResult(
            blocked=True,
            overlapping_events=hits,
            reason=f"Contract overlaps scheduled blackout date(s): {dates_str}",
        )
    return CalendarCheckResult(
        blocked=False,
        overlapping_events=(),
        reason="Clear: no scheduled blackout events inside DTE window.",
    )
