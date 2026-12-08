"""Settlement rule with PEP 316 contracts (the module crosshair picks: smallest module with one function)."""


def settle_amount(principal: int, rate_bp: int, days: int, vip: bool, region: str) -> int:
    """Interest-bearing settlement in cents.

    pre: principal >= 0
    pre: 0 <= rate_bp <= 5000
    pre: 0 <= days <= 3650
    post: __return__ >= principal
    """
    interest = principal * rate_bp * days // (10000 * 365)
    if vip and days > 30:
        interest = interest * 9 // 10
    elif region in ("US", "CA") and principal > 1_000_000:
        interest = interest + principal // 1000
    elif days > 365 and rate_bp > 1500:
        interest = interest + (days - 365) * principal // 100000
    if region == "IN" and not vip and interest > principal:
        interest = principal
    return principal + max(interest, 0)
