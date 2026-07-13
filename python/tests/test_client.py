import unittest
from unittest.mock import patch

from watchdog_client import MIN_SERVER_VERSION, VERSION, WatchdogClient, WatchdogClientSettings


class WatchdogClientTest(unittest.TestCase):
    def test_endpoint_url_joins_slashes(self) -> None:
        self.assertEqual(
            WatchdogClient.endpoint_url("http://host/", "/api/v1/heartbeat"),
            "http://host/api/v1/heartbeat",
        )

    def test_api_path_joins_base_path(self) -> None:
        self.assertEqual(WatchdogClient.api_path("/watchdog", "/api/v1/heartbeat"), "/watchdog/api/v1/heartbeat")
        self.assertEqual(WatchdogClient.api_path("watchdog/", "api/v1/heartbeat"), "/watchdog/api/v1/heartbeat")
        self.assertEqual(WatchdogClient.api_path("/", "/api/v1/heartbeat"), "/api/v1/heartbeat")

    def test_heartbeat_posts_device_auth_headers(self) -> None:
        captured = {}

        def fake_urlopen(request, timeout):
            captured["request"] = request
            captured["timeout"] = timeout
            return _AcceptedResponse(b'{"status":"accepted","device_id":"node-1","state":"ok"}')

        client = WatchdogClient(
            WatchdogClientSettings(
                server_url="http://127.0.0.1:8787",
                device_id="node-1",
                device_token="secret",
            )
        )
        with patch("watchdog_client.client.urllib.request.urlopen", fake_urlopen):
            result = client.heartbeat(state="ok", status="alive")

        request = captured["request"]
        self.assertTrue(result.ok)
        self.assertEqual(request.full_url, "http://127.0.0.1:8787/api/v1/heartbeat")
        self.assertEqual(request.get_header("X-watchdog-device-id"), "node-1")
        self.assertEqual(request.get_header("X-watchdog-device-token"), "secret")
        self.assertEqual(request.get_header("X-watchdog-agent-version"), VERSION)
        self.assertEqual(request.get_header("X-watchdog-min-server-version"), MIN_SERVER_VERSION)

    def test_heartbeat_uses_configured_base_path(self) -> None:
        captured = {}

        def fake_urlopen(request, timeout):
            captured["request"] = request
            return _AcceptedResponse(b'{"status":"accepted"}')

        client = WatchdogClient(
            WatchdogClientSettings(
                server_url="http://127.0.0.1:2201",
                base_path="/watchdog",
                device_id="node-1",
                device_token="secret",
            )
        )
        with patch("watchdog_client.client.urllib.request.urlopen", fake_urlopen):
            result = client.heartbeat()

        self.assertTrue(result.ok)
        self.assertEqual(captured["request"].full_url, "http://127.0.0.1:2201/watchdog/api/v1/heartbeat")

    def test_secret_url_heartbeat_does_not_add_device_headers(self) -> None:
        captured = {}

        def fake_urlopen(request, timeout):
            captured["request"] = request
            return _AcceptedResponse(b'{"status":"accepted"}')

        client = WatchdogClient(
            WatchdogClientSettings(
                server_url="http://127.0.0.1:8787",
                device_id="node 1",
                device_token="s/ecret",
                secret_in_url=True,
            )
        )
        with patch("watchdog_client.client.urllib.request.urlopen", fake_urlopen):
            result = client.heartbeat()

        request = captured["request"]
        self.assertTrue(result.ok)
        self.assertEqual(request.full_url, "http://127.0.0.1:8787/api/v1/devices/node%201/s%2Fecret/heartbeat")
        self.assertIsNone(request.get_header("X-watchdog-device-id"))
        self.assertIsNone(request.get_header("X-watchdog-device-token"))

    def test_secret_url_heartbeat_uses_configured_base_path(self) -> None:
        captured = {}

        def fake_urlopen(request, timeout):
            captured["request"] = request
            return _AcceptedResponse(b'{"status":"accepted"}')

        client = WatchdogClient(
            WatchdogClientSettings(
                server_url="http://127.0.0.1:2201",
                base_path="watchdog/",
                device_id="node 1",
                device_token="s/ecret",
                secret_in_url=True,
            )
        )
        with patch("watchdog_client.client.urllib.request.urlopen", fake_urlopen):
            result = client.heartbeat()

        self.assertTrue(result.ok)
        self.assertEqual(captured["request"].full_url, "http://127.0.0.1:2201/watchdog/api/v1/devices/node%201/s%2Fecret/heartbeat")

    def test_global_message_uses_global_token_header(self) -> None:
        captured = {}

        def fake_urlopen(request, timeout):
            captured["request"] = request
            return _AcceptedResponse(b'{"status":"accepted"}')

        client = WatchdogClient(
            WatchdogClientSettings(
                server_url="http://127.0.0.1:8787",
                global_token="global-secret",
            )
        )
        with patch("watchdog_client.client.urllib.request.urlopen", fake_urlopen):
            result = client.message(message_type="alert", source="test", title="Title", text="Body")

        self.assertTrue(result.ok)
        self.assertEqual(captured["request"].get_header("X-watchdog-token"), "global-secret")


class _AcceptedResponse:
    status = 202

    def __init__(self, body: bytes) -> None:
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def read(self) -> bytes:
        return self._body


if __name__ == "__main__":
    unittest.main()
