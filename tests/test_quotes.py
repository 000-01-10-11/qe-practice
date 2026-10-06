from decimal import Decimal

import pytest

from quote_engine.quotes import MINIMUM_CHARGE, build_quote


def test_quote_total_dallas_to_memphis():
    q = build_quote("Q-1001", "DAL", "MEM")
    assert q.linehaul == Decimal("1089.32")
    assert q.fuel == Decimal("130.72")
    assert q.total == Decimal("1220.04")


def test_reefer_costs_more_than_dry_van():
    assert build_quote("Q-1002", "PHX", "LAX", "reefer").total > build_quote("Q-1003", "PHX", "LAX").total


def test_minimum_charge_applies_on_short_lanes():
    q = build_quote("Q-1004", "HOU", "SAT")
    assert q.linehaul >= MINIMUM_CHARGE


@pytest.mark.parametrize(
    "origin,destination,expected_fuel",
    [("MEM", "ATL", Decimal("110.35")), ("ATL", "CLT", Decimal("76.71")), ("KCI", "STL", Decimal("73.21"))],
)
def test_fuel_line_matches_published_surcharge(origin, destination, expected_fuel):
    assert build_quote("Q-2000", origin, destination).fuel == expected_fuel


def test_unknown_lane_rejected():
    with pytest.raises(KeyError):
        build_quote("Q-1005", "DAL", "ANC")
