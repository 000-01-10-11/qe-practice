# quote-engine

Linehaul rate quoting for the Kestrel Freight booking portal. Prices a lane from the
published tariff (`quote_engine/lanes.csv`), applies the weekly diesel fuel surcharge,
confirms truck capacity with the carrier API, and batches accepted quotes to the
billing ledger.

## Layout

| Path | What it is |
|---|---|
| `quote_engine/rates.py` | Lane rates and the weekly fuel surcharge |
| `quote_engine/quotes.py` | Quote calculation (linehaul, fuel, minimum charge) |
| `quote_engine/carrier_client.py` | Carrier capacity API client with retry and backoff |
| `quote_engine/batcher.py` | Ships accepted quotes to the billing ledger in batches |
| `tests/` | Unit and integration tests |
| `tests/contract/` | Tariff contract tests (slow, marked `contract`) |
| `.github/workflows/ci.yml` | Pull request and main-branch CI |
| `.github/workflows/flake-check.yml` | Repeats the unit suite to measure stability |
| `.github/workflows/ci-cost.yml` | Prices each finished CI run against the budget |

## Running tests

```
pip install -r requirements-dev.txt -e .
pytest -n auto
pytest -m "not contract"   # skip the slow tariff contract tests
```

## Runtime

Production runs Python 3.12 (see `Dockerfile`). The package supports 3.10 to 3.13
because the partner SDK build still consumes it on 3.10.
