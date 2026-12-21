# IBKR Options Wheel Risk-Guards (Reference Blueprint)

A minimal, fail-closed reference architecture for **7–14 DTE cash-secured Options Wheel** sellers running Python automation against Interactive Brokers (IBKR TWS / Gateway).

> Built from real-world lessons running cash-secured Covered Calls and Cash-Secured Puts with **0 leverage**.
> Real fills, return rates & engineering notes: [@RoyHodl on X](https://x.com/RoyHodl) · Free web calculator: [Options Wheel & 70% GTC Calculator](https://options-wheel.apps.grok.bot)

---

## Why This Exists

Most retail options scripts focus on entry signals and ignore the failure modes that actually hurt accounts:

1. **Chasing the last 30% of premium** — holding a short option through gamma risk after 70% of the profit is already captured.
2. **Orphaned or missing GTC take-profit orders** — TWS disconnects or restarts right after a fill, leaving a short option unmanaged.
3. **Binary event blindness** — accidentally selling a 7–14 DTE contract across earnings or a scheduled catalyst.
4. **Silent disconnect drift** — a script keeps running on stale quotes or places duplicate orders after an API reconnect.

This repo contains clean, standalone Python reference modules illustrating the four guardrails I enforce before and after every fill.

---

## Architecture Overview

| Guardrail | Module | Core Rule |
|---|---|---|
| **70% GTC Profit-Take** | `guards/gtc_rules.py` | Immediately compute and arm a Buy-To-Close GTC limit order at 30% of opening credit (70% profit captured). |
| **Event & Expiry Calendar Guard** | `guards/calendar_guard.py` | Block or warn before selling contracts whose DTE window overlaps earnings, FOMC, or custom blackout dates. |
| **TWS Disconnect Fail-Closed** | `guards/disconnect_guard.py` | Halt new order submission on heartbeat loss or unconfirmed reconnect; reconcile live positions & open orders before resuming. |
| **Cash-Secured & Cost-Basis Discipline** | Built into pre-trade checks | 0 leverage, strike respects cost-basis floor, alert-only escalation when spot approaches strike (`<= 3%` buffer or `Delta >= 0.40`). |

---

## Quick Usage Example

```python
from datetime import date
from guards.gtc_rules import compute_gtc_buyback
from guards.calendar_guard import check_event_window

# 1. Calculate 70% profit-take GTC limit price
gtc = compute_gtc_buyback(opening_credit=2.36, target_profit_pct=0.70)
print(gtc)
# GtcTarget(opening_credit=2.36, buyback_limit=0.71, locked_profit=1.65, target_profit_pct=0.7)

# 2. Check whether a 10-DTE contract crosses a blackout date
result = check_event_window(
    trade_date=date(2026, 12, 14),
    expiry_date=date(2026, 12, 23),
    blackout_dates=[date(2026, 12, 22)],
)
print(result)
```

---

## Design Principles

- **Fail-closed over clever**: If IBKR state is ambiguous after a disconnect, alert and pause rather than guessing.
- **No black-box AI execution**: Research and review can use AI; live order guardrails stay deterministic, auditable Python.
- **Alerts before auto-rolling**: Defensive adjustments (e.g., spot within 3% of strike) alert a human first instead of blindly chasing rolls.

---

## Disclaimer

This repository is strictly an **engineering and risk-management reference** for educational purposes. It is **not** financial advice, trade alerts, or an automated trading bot. No performance is guaranteed; options trading involves substantial risk of loss.
