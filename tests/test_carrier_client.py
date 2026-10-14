import io
import json

import pytest

from quote_engine import carrier_client
from quote_engine.carrier_client import CarrierClient


class _FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@pytest.fixture
def client(monkeypatch):
    def fake_urlopen(url, timeout):
        parts = url.split("/")
        if "/capacity/" in url:
            body = {"trucks": 0 if parts[-2] == "DEN" else 7}
        else:
            body = {"status": "confirmed"}
        return _FakeResponse(json.dumps(body).encode())

    monkeypatch.setattr(carrier_client.urllib.request, "urlopen", fake_urlopen)
    return CarrierClient("http://carrier.test", retries=1, backoff=0.05)


def test_capacity_on_open_lane(client):
    assert client.capacity("DAL", "MEM") == 7


def test_no_capacity_out_of_denver(client):
    assert client.capacity("DEN", "SLC") == 0


def test_confirm_booked_quote(client):
    assert client.confirm("Q-4001") == "confirmed"


@pytest.mark.parametrize("lane", [("CHI", "DET"), ("PHX", "LAX"), ("MEM", "ATL"), ("HOU", "SAT")])
def test_capacity_on_core_lanes(client, lane):
    assert client.capacity(*lane) > 0
