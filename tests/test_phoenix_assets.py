"""Protect the owner-authorized original bytes and actual local serving boundary."""

import hashlib
import http.client
import json
from pathlib import Path
import threading
import unittest

from shake_bake.gui import ASSETS, Controller, DEMO, WorkbenchServer

ORIGINAL_SHA256 = "2f87c4bc23b2a139a36e1dc0a524e49df386eb3e1dc5e8820d85a79bdc315e3f"


class PhoenixAssets(unittest.TestCase):
    def test_original_asset_is_byte_preserved(self):
        raw = (ASSETS / "phoenix.webp").read_bytes()
        self.assertEqual(len(raw), 236966)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), ORIGINAL_SHA256)
        self.assertEqual(raw[:4], b"RIFF")
        self.assertEqual(raw[8:12], b"WEBP")

    def test_actual_local_asset_serving_and_host_refusal(self):
        controller = Controller({"starter-demo": DEMO})
        server = WorkbenchServer(("127.0.0.1", 0), controller)
        thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=.01), daemon=True)
        thread.start()
        self.addCleanup(controller.close)
        self.addCleanup(thread.join, 2)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)
        self.addCleanup(connection.close)
        for path, mime in (("/phoenix.webp", "image/webp"), ("/phoenix.js", "text/javascript"), ("/phoenix.css", "text/css")):
            with self.subTest(path=path):
                connection.request("GET", path); response = connection.getresponse(); raw = response.read()
                self.assertEqual(response.status, 200)
                self.assertTrue(response.getheader("Content-Type").startswith(mime))
                self.assertEqual(response.getheader("Cache-Control"), "no-store")
                self.assertIn("script-src 'self'", response.getheader("Content-Security-Policy"))
                self.assertEqual(raw, (ASSETS / path[1:]).read_bytes())
        connection.request("GET", "/phoenix.webp", headers={"Host": "example.invalid"})
        response = connection.getresponse(); raw = response.read()
        self.assertEqual(response.status, 403)
        self.assertEqual(json.loads(raw)["error"], "host_not_allowed")


if __name__ == "__main__":
    unittest.main()
