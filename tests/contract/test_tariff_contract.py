"""Reprices every published lane across the weight-band grid and checks it against
the carrier tariff tolerances. Slow by design: this is the gate before a tariff
file is promoted."""
from decimal import Decimal

import pytest

from quote_engine import rates
from quote_engine.quotes import MINIMUM_CHARGE, build_quote

pytestmark = pytest.mark.contract

LANES = [tuple(r) for r in rates.lanes()[["origin", "destination", "equipment"]].itertuples(index=False)]
WEIGHT_BANDS = range(1, 26)  # 1,000 lb bands up to a 25,000 lb load
REPRICE_PASSES = 1500


@pytest.mark.parametrize("origin,destination,equipment", LANES)
@pytest.mark.parametrize("scenario", ["spot", "contract"])
def test_lane_reprices_within_tariff_tolerance(origin, destination, equipment, scenario):
    expected = build_quote("ref", origin, destination, equipment)
    for _ in range(REPRICE_PASSES):
        for band in WEIGHT_BANDS:
            q = build_quote(f"{scenario}-{band}", origin, destination, equipment)
            assert q.linehaul >= MINIMUM_CHARGE
            assert abs(q.total - expected.total) <= Decimal("0.01")
