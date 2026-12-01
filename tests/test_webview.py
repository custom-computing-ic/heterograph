import threading
import time
from urllib.request import Request, urlopen

from heterograph.webview import WebView


def test_shutdown_stops_viewer_server():
    viewer = WebView()
    thread = threading.Thread(target=viewer.run, kwargs={"host": "127.0.0.1", "port": 0}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 5
        while viewer._server is None and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(0.01)
        assert viewer._server is not None
        port = viewer._server.server_port
        request = Request(f"http://127.0.0.1:{port}/shutdown", method="POST")
        with urlopen(request, timeout=5) as response:
            assert response.status == 200
            assert response.read() == b"Server shutting down..."
        thread.join(timeout=5)
        assert not thread.is_alive()
    finally:
        if viewer._server is not None:
            viewer._server.shutdown()
            thread.join(timeout=5)
