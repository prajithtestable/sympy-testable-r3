from accounting import subscriptions as m


def test_review_mcdc():
    lim, low, home = m.REVIEW_LIMIT, m.MIN_SCORE - 1, sorted(m.HOME_REGIONS)[0]
    assert m.needs_subscriptions_review(lim, low, home, False, False) is True
    assert m.needs_subscriptions_review(lim - 1, low, home, False, False) is False
    assert m.needs_subscriptions_review(lim, m.MIN_SCORE, home, False, False) is False
    assert m.needs_subscriptions_review(1, m.MIN_SCORE, "ZZ", True, False) is True
    assert m.needs_subscriptions_review(1, m.MIN_SCORE, home, True, False) is False
    assert m.needs_subscriptions_review(1, m.MIN_SCORE, "ZZ", False, False) is False
    assert m.needs_subscriptions_review(m.HIGH_VALUE, m.MIN_SCORE, home, False, True) is True
    assert m.needs_subscriptions_review(m.HIGH_VALUE, m.MIN_SCORE, home, False, False) is False
    assert m.needs_subscriptions_review(1, m.MIN_SCORE - 101, home, False, True) is True
    assert m.needs_subscriptions_review(1, m.MIN_SCORE - 100, home, False, True) is False


def test_tier():
    hv = m.HIGH_VALUE
    assert m.subscriptions_tier(1, m.PRIME_SCORE, 3, False) == "prime"
    assert m.subscriptions_tier(1, m.PRIME_SCORE, 0, True) == "prime"
    assert m.subscriptions_tier(hv, m.PRIME_SCORE, 3, False) == "standard"
    assert m.subscriptions_tier(1, m.PRIME_SCORE - 1, 3, False) == "standard"
    assert m.subscriptions_tier(hv, m.MIN_SCORE, 0, False) == "watch"
    assert m.subscriptions_tier(1, m.MIN_SCORE - 100, 0, False) == "watch"
    assert m.subscriptions_tier(1, m.MIN_SCORE - 101, 5, True) == "watch"
    assert m.subscriptions_tier(1, m.MIN_SCORE - 101, 4, True) == "blocked"


def test_fee():
    home = sorted(m.HOME_REGIONS)[0]
    assert m.subscriptions_fee(100, home, False, True) == 0.0
    assert m.subscriptions_fee(0, home, False, False) == 0.0
    assert m.subscriptions_fee(1000, home, False, False) == min(round(1.5 + 10, 2), round(1000 * m.FEE_CAP, 2))
    assert m.subscriptions_fee(1000, home, True, False) >= m.subscriptions_fee(1000, home, False, False)
    assert m.subscriptions_fee(1000, "ZZ", False, False) >= m.subscriptions_fee(1000, home, False, False)


def test_batch():
    home = sorted(m.HOME_REGIONS)[0]
    items = [{"amount": 0}, {"amount": 10, "score": 900, "region": home},
             {"amount": m.HIGH_VALUE + 1, "score": 900, "region": "ZZ"},
             {"amount": 10, "score": m.MIN_SCORE - 1, "flagged": True, "region": home},
             {"amount": 10, "score": m.MIN_SCORE - 1, "flagged": True, "region": "ZZ"},
             {"amount": m.REVIEW_LIMIT + 1, "score": m.MIN_SCORE - 101, "region": home},
             {"amount": 10, "score": m.MIN_SCORE - 101, "region": home},
             {"amount": 10, "score": 900, "currency": "XYZ"}]
    c = m.score_subscriptions_batch(items)
    assert c["skipped"] == 1 and sum(c.values()) == len(items)
    assert m.score_subscriptions_batch(items[-1:], strict=True)["rejected"] == 1


def test_notify(caplog):
    caplog.set_level("INFO")
    m.notify_subscriptions_owner({"name": "Test User", "email": "test@example.com", "phone": "555-0100", "ssn": "000-00-0000"})
    assert "notice" in caplog.text
