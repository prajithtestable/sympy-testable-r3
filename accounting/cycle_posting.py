"""Ledger posting that uses settlement totals (half of an import cycle with cycle_settlement)."""
from accounting import cycle_settlement


def post_entries(entries: list[float]) -> float:
    return round(sum(entries) - cycle_settlement.pending_total(entries), 2)


def opening_balance() -> float:
    return 0.0
