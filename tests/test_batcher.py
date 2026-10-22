import threading

import pytest

from quote_engine.batcher import QuoteBatcher


def test_single_submit_is_flushed_on_close():
    shipped = []
    b = QuoteBatcher(shipped.extend)
    b.submit("Q-6001")
    b.close()
    assert shipped == ["Q-6001"]


@pytest.mark.critical
def test_no_quotes_lost_under_concurrent_submit():
    shipped = []
    lock = threading.Lock()

    def sink(batch):
        with lock:
            shipped.extend(batch)

    b = QuoteBatcher(sink)
    workers = [
        threading.Thread(target=b.submit_many, args=([f"W{w}-{i}" for i in range(180)],)) for w in range(4)
    ]
    for t in workers:
        t.start()
    for t in workers:
        t.join()
    b.close()
    assert len(shipped) == 720
    assert len(set(shipped)) == 720
