"""Deterministic 70% GTC take-profit calculation and orphan-order audit."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GtcTarget:
    opening_credit: float
    buyback_limit: float
    locked_profit: float
    target_profit_pct: float


def compute_gtc_buyback(
    opening_credit: float,
    target_profit_pct: float = 0.70,
    tick_size: float = 0.01,
) -> GtcTarget:
    """Compute the GTC Buy-To-Close limit price for a short option.

    Example:
        Sold @ $2.36 with 70% profit target -> buy back @ $0.71.
    """
    if opening_credit <= 0:
        raise ValueError("opening_credit must be positive")
    if not (0.10 <= target_profit_pct <= 0.95):
        raise ValueError("target_profit_pct must be between 0.10 and 0.95")
    if tick_size <= 0:
        raise ValueError("tick_size must be positive")

    raw_buyback = opening_credit * (1.0 - target_profit_pct)
    rounded_buyback = max(tick_size, round(raw_buyback / tick_size) * tick_size)
    rounded_buyback = round(rounded_buyback, 4)
    locked_profit = round(opening_credit - rounded_buyback, 4)

    return GtcTarget(
        opening_credit=opening_credit,
        buyback_limit=rounded_buyback,
        locked_profit=locked_profit,
        target_profit_pct=target_profit_pct,
    )


def find_unprotected_short_positions(
    short_option_conids: set[int],
    open_buy_gtc_conids: set[int],
) -> set[int]:
    """Return short option contract IDs missing a matching BUY GTC closing order."""
    return short_option_conids - open_buy_gtc_conids
