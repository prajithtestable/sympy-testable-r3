"""Settlement totals that need the ledger's opening balance (other half of the import cycle)."""
from accounting import cycle_posting


def pending_total(entries: list[float]) -> float:
    return round(cycle_posting.opening_balance() + sum(e for e in entries if e < 0), 2)
