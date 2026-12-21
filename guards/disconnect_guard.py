"""Fail-closed connection state guard for IBKR TWS / Gateway sessions."""

from dataclasses import dataclass
from time import monotonic


@dataclass
class SessionGuard:
    max_stale_seconds: float = 30.0
    reconciled_after_connect: bool = False
    last_heartbeat_ts: float = 0.0

    def mark_heartbeat(self, now: float | None = None) -> None:
        self.last_heartbeat_ts = monotonic() if now is None else now

    def mark_disconnected(self) -> None:
        """Immediately require full position/order reconciliation on reconnect."""
        self.reconciled_after_connect = False

    def mark_reconciled(self, now: float | None = None) -> None:
        self.reconciled_after_connect = True
        self.mark_heartbeat(now=now)

    def can_submit_orders(self, now: float | None = None) -> tuple[bool, str]:
        """Fail-closed gate: block order submission unless healthy and reconciled."""
        current = monotonic() if now is None else now
        if not self.reconciled_after_connect:
            return False, "Blocked: positions and open orders not reconciled since last connect."
        if self.last_heartbeat_ts <= 0:
            return False, "Blocked: no heartbeat recorded."
        age = current - self.last_heartbeat_ts
        if age > self.max_stale_seconds:
            return False, f"Blocked: heartbeat stale ({age:.1f}s > {self.max_stale_seconds:.1f}s)."
        return True, "OK"
