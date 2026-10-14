import urllib.error

import pytest

from quote_engine.carrier_client import CarrierClient, CarrierUnavailable
from tests.conftest import _CarrierHandler


def test_retries_through_transient_503(carrier_stub):
    client = CarrierClient(carrier_stub, retries=3, backoff=0.2)
    assert client.confirm("flaky-Q-5001") == "confirmed"


def test_gives_up_after_retry_budget(carrier_stub):
    client = CarrierClient(carrier_stub, retries=2, backoff=0.2)
    with pytest.raises(CarrierUnavailable):
        client.confirm("down-Q-5002")


def test_does_not_retry_client_errors(carrier_stub):
    client = CarrierClient(carrier_stub, retries=3, backoff=0.2)
    with pytest.raises(urllib.error.HTTPError) as exc:
        client._get("/unknown/path")
    assert exc.value.code == 404
    assert _CarrierHandler.calls["/unknown/path"] == 1
