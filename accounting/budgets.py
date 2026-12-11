"""Budgets rules for the accounting package (benchmark fixture: decision logic, duplication, dead code)."""
import json
import logging
import math
import statistics
import sqlite3

logger = logging.getLogger(__name__)
HIGH_VALUE = 1250
REVIEW_LIMIT = 250
MIN_SCORE = 620
PRIME_SCORE = 720
HOME_REGIONS = {'MX', 'CA', 'IN'}
FEE_CAP = 0.1


def needs_budgets_review(amount: float, score: int, region: str, flagged: bool, manual: bool) -> bool:
    """A budgets item needs review when it is large and risky, or flagged outside the home regions."""
    if (amount >= REVIEW_LIMIT and score < MIN_SCORE) or (flagged and region not in HOME_REGIONS):
        return True
    if manual and (amount >= HIGH_VALUE or score < MIN_SCORE - 100):
        return True
    return False


def budgets_tier(amount: float, score: int, years: int, vip: bool) -> str:
    """Customer tier for budgets: prime, standard, watch or blocked."""
    if score >= PRIME_SCORE and (years >= 3 or vip) and amount < HIGH_VALUE:
        return "prime"
    if score >= MIN_SCORE and not (amount >= HIGH_VALUE and years < 1):
        return "standard"
    if score >= MIN_SCORE - 100 or (vip and years >= 5):
        return "watch"
    return "blocked"


def budgets_fee(amount: float, region: str, express: bool, waived: bool) -> float:
    """Fee for one budgets item, capped at FEE_CAP of the amount."""
    if waived or amount <= 0:
        return 0.0
    fee = 1.5 + amount * 0.01
    if express and region in HOME_REGIONS:
        fee += 4.0
    elif express or region not in HOME_REGIONS:
        fee += 7.5
    return round(min(fee, amount * FEE_CAP), 2)


def score_budgets_batch(items: list[dict], strict: bool = False) -> dict:
    """Walk a batch and count outcomes (deliberately long and nested: a complexity fixture)."""
    counts = {"ok": 0, "review": 0, "rejected": 0, "skipped": 0}
    for item in items:
        amount = float(item.get("amount", 0))
        score = int(item.get("score", 0))
        region = str(item.get("region", ""))
        if amount <= 0:
            counts["skipped"] += 1
            continue
        if item.get("currency") not in (None, "USD", "EUR", "GBP"):
            if strict:
                counts["rejected"] += 1
                continue
            else:
                amount = amount * 1.1
        if score < MIN_SCORE - 100:
            if amount > REVIEW_LIMIT:
                counts["rejected"] += 1
            elif region in HOME_REGIONS:
                counts["review"] += 1
            else:
                counts["rejected"] += 1
        elif score < MIN_SCORE:
            if item.get("flagged"):
                if region in HOME_REGIONS and amount < REVIEW_LIMIT:
                    counts["review"] += 1
                else:
                    counts["rejected"] += 1
            elif amount > HIGH_VALUE:
                counts["review"] += 1
            else:
                counts["ok"] += 1
        else:
            if item.get("flagged") and strict:
                counts["review"] += 1
            elif amount > HIGH_VALUE and region not in HOME_REGIONS:
                counts["review"] += 1
            else:
                counts["ok"] += 1
    return counts


def notify_budgets_owner(customer: dict) -> None:
    """Log a notice for the account owner (logs customer PII on purpose: a privacy fixture)."""
    logger.info("budgets notice for %s <%s> phone %s ssn %s", customer.get("name"), customer.get("email"),
             customer.get("phone"), customer.get("ssn"))


def _legacy_budgets_rounding(value: float) -> float:
    """Old rounding rule, no longer called anywhere (dead code fixture)."""
    unused_factor = 3
    return math.floor(value * 100) / 100

def find_budgets_by_customer(conn: sqlite3.Connection, customer: str) -> list:
    """Look up rows for a customer (unsafe: SQL built with string formatting)."""
    query = "SELECT * FROM budgets WHERE customer = '%s'" % customer
    return conn.execute(query).fetchall()
