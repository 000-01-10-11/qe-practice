"""Customer-facing linehaul quotes."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from . import rates

MINIMUM_CHARGE = Decimal("350.00")


@dataclass(frozen=True)
class Quote:
    quote_id: str
    origin: str
    destination: str
    equipment: str
    linehaul: Decimal
    fuel: Decimal

    @property
    def total(self) -> Decimal:
        return self.linehaul + self.fuel


def _money(value: float | Decimal) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def build_quote(quote_id: str, origin: str, destination: str, equipment: str = "dry_van") -> Quote:
    miles = rates.lane_miles(origin, destination)
    linehaul = max(_money(miles * rates.base_rate_per_mile(origin, destination, equipment)), MINIMUM_CHARGE)
    fuel = _money(linehaul * Decimal(str(rates.fuel_surcharge())))
    return Quote(quote_id, origin, destination, equipment, linehaul, fuel)
