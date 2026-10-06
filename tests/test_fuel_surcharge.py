from decimal import Decimal

import pytest

from quote_engine import rates
from quote_engine.quotes import build_quote


def test_weekly_surcharge_update_reprices_quotes():
    rates.set_fuel_surcharge(0.185)
    q = build_quote("Q-3001", "DAL", "MEM")
    assert q.fuel == Decimal("201.52")


def test_surcharge_must_be_a_fraction():
    with pytest.raises(ValueError):
        rates.set_fuel_surcharge(18.5)


def test_zero_surcharge_week():
    rates.set_fuel_surcharge(0.0)
    assert build_quote("Q-3002", "CHI", "DET").fuel == Decimal("0.00")
    # put the default back for the tests that follow
    rates.set_fuel_surcharge(rates.DEFAULT_FUEL_SURCHARGE)
