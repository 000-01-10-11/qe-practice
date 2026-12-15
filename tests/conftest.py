import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from quote_engine import rates


class _CarrierHandler(BaseHTTPRequestHandler):
    calls: dict = {}

    def log_message(self, *args):
        pass

    def _send(self, code: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        parts = self.path.strip("/").split("/")
        self.calls[self.path] = self.calls.get(self.path, 0) + 1
        if parts[0] == "capacity":
            self._send(200, {"trucks": 7 if parts[1] != "DEN" else 0})
        elif parts[0] == "confirm":
            quote_id = parts[1]
            if quote_id.startswith("flaky-") and self.calls[self.path] < 3:
                self._send(503, {"error": "upstream busy"})
            elif quote_id.startswith("down-"):
                self._send(503, {"error": "upstream busy"})
            else:
                self._send(200, {"status": "confirmed"})
        else:
            self._send(404, {"error": "not found"})


@pytest.fixture
def carrier_stub():
    server = HTTPServer(("127.0.0.1", 0), _CarrierHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()

@pytest.fixture(autouse= True)
def _restore_fuel_surcharge():
    saved = dict(rates._state)
    yield
    rates._state.clear()
    rates._state.update(saved)
