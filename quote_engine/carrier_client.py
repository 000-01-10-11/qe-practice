"""Client for the carrier capacity API used to confirm a truck before a quote is booked."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request


class CarrierUnavailable(RuntimeError):
    pass


class CarrierClient:
    def __init__(self, base_url: str, retries: int = 3, backoff: float = 0.4, timeout: float = 2.0):
        self.base_url = base_url.rstrip("/")
        self.retries = retries
        self.backoff = backoff
        self.timeout = timeout

    def _get(self, path: str) -> dict:
        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                with urllib.request.urlopen(f"{self.base_url}{path}", timeout=self.timeout) as resp:
                    return json.loads(resp.read())
            except urllib.error.HTTPError as exc:
                if exc.code < 500:
                    raise
                last_error = exc
            except urllib.error.URLError as exc:
                last_error = exc
            if attempt < self.retries:
                time.sleep(self.backoff * (2**attempt))
        raise CarrierUnavailable(f"{path} failed after {self.retries + 1} attempts") from last_error

    def capacity(self, origin: str, destination: str) -> int:
        return int(self._get(f"/capacity/{origin}/{destination}")["trucks"])

    def confirm(self, quote_id: str) -> str:
        return self._get(f"/confirm/{quote_id}")["status"]
