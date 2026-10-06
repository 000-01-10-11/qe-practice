"""Lane base rates and the weekly diesel fuel surcharge."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DEFAULT_FUEL_SURCHARGE = 0.12
_LANES_CSV = Path(__file__).with_name("lanes.csv")

# Updated once a week by the tariff loader job from the published DOE diesel index.
_state = {"fuel_surcharge": DEFAULT_FUEL_SURCHARGE}
_lanes: pd.DataFrame | None = None


def set_fuel_surcharge(rate: float) -> None:
    if not 0 <= rate < 1:
        raise ValueError(f"fuel surcharge must be a fraction, got {rate!r}")
    _state["fuel_surcharge"] = rate


def fuel_surcharge() -> float:
    return _state["fuel_surcharge"]


def lanes() -> pd.DataFrame:
    global _lanes
    if _lanes is None:
        _lanes = pd.read_csv(_LANES_CSV, dtype={"origin": str, "destination": str})
    return _lanes


def base_rate_per_mile(origin: str, destination: str, equipment: str = "dry_van") -> float:
    df = lanes()
    row = df[(df.origin == origin) & (df.destination == destination) & (df.equipment == equipment)]
    if row.empty:
        raise KeyError(f"no published rate for {origin}->{destination} ({equipment})")
    return float(row.iloc[0].rate_per_mile)


def lane_miles(origin: str, destination: str) -> int:
    df = lanes()
    row = df[(df.origin == origin) & (df.destination == destination)]
    if row.empty:
        raise KeyError(f"unknown lane {origin}->{destination}")
    return int(row.iloc[0].miles)
