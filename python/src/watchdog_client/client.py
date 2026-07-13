from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

VERSION = "0.2.2"
MIN_SERVER_VERSION = "1.0.0"
DEFAULT_DEVICE_ID_HEADER = "X-Watchdog-Device-Id"
DEFAULT_DEVICE_TOKEN_HEADER = "X-Watchdog-Device-Token"
DEFAULT_GLOBAL_TOKEN_HEADER = "X-Watchdog-Token"


@dataclass(frozen=True)
class WatchdogClientSettings:
    server_url: str
    base_path: str = ""
    device_id: str = ""
    device_token: str = ""
    global_token: str = ""
    timeout_seconds: float = 8.0
    secret_in_url: bool = False
    device_id_header: str = DEFAULT_DEVICE_ID_HEADER
    device_token_header: str = DEFAULT_DEVICE_TOKEN_HEADER
    global_token_header: str = DEFAULT_GLOBAL_TOKEN_HEADER
    user_agent: str = f"watchdog-client/{VERSION}"


@dataclass(frozen=True)
class WatchdogClientResult:
    ok: bool
    http_code: int
    body: str = ""
    payload: dict[str, Any] | None = None
    error: str = ""


class WatchdogClientError(RuntimeError):
    pass


class WatchdogClient:
    def __init__(self, settings: WatchdogClientSettings) -> None:
        self.settings = settings
        self._base_url = settings.server_url.rstrip("/")
        self._base_path = _normalize_base_path(settings.base_path)

    def heartbeat(self, *, state: str = "ok", status: str = "", data: dict[str, Any] | None = None) -> WatchdogClientResult:
        payload: dict[str, Any] = {"state": state}
        if status:
            payload["status"] = status
        if data:
            payload.update(data)
        path = self._device_path("heartbeat") if self.settings.secret_in_url else "/api/v1/heartbeat"
        return self.post_json(path, self._with_device_id(payload), device_auth=True)

    def heartbeat_get(self, *, state: str = "ok", status: str = "") -> WatchdogClientResult:
        query: dict[str, str] = {"id": self.settings.device_id, "state": state}
        if status:
            query["status"] = status
        path = "/api/v1/heartbeat?" + urllib.parse.urlencode(query)
        return self.request("GET", self._endpoint_url(path), device_auth=True)

    def event(
        self,
        *,
        severity: str = "warning",
        title: str = "",
        text: str = "",
        state: str = "",
        data: dict[str, Any] | None = None,
    ) -> WatchdogClientResult:
        payload: dict[str, Any] = {"severity": severity}
        if state:
            payload["state"] = state
        if title:
            payload["title"] = title
        if text:
            payload["text"] = text
        if data:
            payload["data"] = data
        path = self._device_path("events") if self.settings.secret_in_url else "/api/v1/events"
        return self.post_json(path, self._with_device_id(payload), device_auth=True)

    def message(
        self,
        *,
        message_type: str,
        source: str,
        title: str,
        text: str,
        severity: str = "info",
    ) -> WatchdogClientResult:
        payload = {
            "type": message_type,
            "source": source,
            "title": title,
            "text": text,
            "severity": severity,
        }
        return self.post_json("/api/v1/messages", payload, global_auth=True)

    def post_json(
        self,
        path: str,
        payload: dict[str, Any],
        *,
        device_auth: bool = False,
        global_auth: bool = False,
    ) -> WatchdogClientResult:
        data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        headers = {"Content-Type": "application/json; charset=utf-8"}
        return self.request(
            "POST",
            self._endpoint_url(path),
            data=data,
            headers=headers,
            device_auth=device_auth,
            global_auth=global_auth,
        )

    def request(
        self,
        method: str,
        url: str,
        *,
        data: bytes | None = None,
        headers: dict[str, str] | None = None,
        device_auth: bool = False,
        global_auth: bool = False,
    ) -> WatchdogClientResult:
        request_headers = self._headers(headers or {}, device_auth=device_auth, global_auth=global_auth)
        request = urllib.request.Request(url, data=data, headers=request_headers, method=method.upper())
        try:
            with urllib.request.urlopen(request, timeout=self.settings.timeout_seconds) as response:
                body = response.read().decode("utf-8", errors="replace")
                return WatchdogClientResult(
                    ok=200 <= response.status < 300,
                    http_code=response.status,
                    body=body,
                    payload=_decode_json_object(body),
                )
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            return WatchdogClientResult(
                ok=False,
                http_code=exc.code,
                body=body,
                payload=_decode_json_object(body),
                error=f"http_{exc.code}",
            )
        except urllib.error.URLError as exc:
            return WatchdogClientResult(ok=False, http_code=0, error=str(exc.reason))

    def _headers(self, headers: dict[str, str], *, device_auth: bool, global_auth: bool) -> dict[str, str]:
        result = dict(headers)
        result.setdefault("User-Agent", self.settings.user_agent)
        result.setdefault("X-Watchdog-Agent-Version", VERSION)
        result.setdefault("X-Watchdog-Min-Server-Version", MIN_SERVER_VERSION)
        if device_auth and not self.settings.secret_in_url:
            if self.settings.device_id:
                result[self.settings.device_id_header] = self.settings.device_id
            if self.settings.device_token:
                result[self.settings.device_token_header] = self.settings.device_token
        if global_auth and self.settings.global_token:
            result[self.settings.global_token_header] = self.settings.global_token
        return result

    def _with_device_id(self, payload: dict[str, Any]) -> dict[str, Any]:
        if self.settings.secret_in_url:
            return dict(payload)
        result = dict(payload)
        result.setdefault("id", self.settings.device_id)
        return result

    def _device_path(self, suffix: str) -> str:
        device_id = urllib.parse.quote(self.settings.device_id, safe="")
        token = urllib.parse.quote(self.settings.device_token, safe="")
        return f"/api/v1/devices/{device_id}/{token}/{suffix}"

    def _endpoint_url(self, api_path: str) -> str:
        return self.endpoint_url(self._base_url, self.api_path(self._base_path, api_path))

    @staticmethod
    def api_path(base_path: str, api_path: str) -> str:
        normalized_base = _normalize_base_path(base_path)
        if not normalized_base:
            return api_path
        if not api_path:
            return normalized_base
        return f"{normalized_base}/{api_path.lstrip('/')}"

    @staticmethod
    def endpoint_url(base_url: str, api_path: str) -> str:
        if not base_url:
            return ""
        if not api_path:
            return base_url
        url = base_url.rstrip("/")
        path = api_path.lstrip("/")
        return f"{url}/{path}"


def _decode_json_object(body: str) -> dict[str, Any] | None:
    if not body:
        return None
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return None
    return payload if isinstance(payload, dict) else None


def _normalize_base_path(value: str) -> str:
    path = str(value or "").strip()
    if not path or path == "/":
        return ""
    if not path.startswith("/"):
        path = "/" + path
    return path.rstrip("/")
