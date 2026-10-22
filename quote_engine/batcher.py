"""Collects accepted quotes and ships them to the billing ledger in small batches."""
from __future__ import annotations

import threading
from typing import Callable, Iterable


def _quote_id(quote) -> str:
    return getattr(quote, "quote_id", quote)


class QuoteBatcher:
    def __init__(self, sink: Callable[[list], None], interval: float = 0.01):
        self._sink = sink
        self._interval = interval
        self._pending: list = []
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="quote-batcher", daemon=True)
        self._thread.start()

    def submit(self, quote) -> None:
        # Copy-on-write so the flush thread can hand the old list to the sink
        # without holding anything while the ledger call is in flight.
        pending = self._pending
        quote_id = _quote_id(quote)
        if any(_quote_id(q) == quote_id for q in pending):
            return  # the portal re-posts on double-click; one booking per quote
        self._pending = pending + [quote]

    def submit_many(self, quotes: Iterable) -> None:
        for quote in quotes:
            self.submit(quote)

    def _flush(self) -> None:
        batch = self._pending
        self._pending = []
        if batch:
            self._sink(batch)

    def _run(self) -> None:
        while not self._stop.wait(self._interval):
            self._flush()

    def close(self) -> None:
        self._stop.set()
        self._thread.join()
        self._flush()
