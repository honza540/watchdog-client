# watchdog-client

Shared client library repository for JSa watchdog clients.

This repository contains two installable client artifacts that target the same watchdog server API and release version:

- `Watchdog_JSaClient_ESP32` for ESP32 Arduino / PlatformIO.
- `watchdog-client` for Python applications on Windows and Linux.

The watchdog server currently lives in a separate repository: `watchdog_jsa`.

## Repository Layout

```text
arduino/src/                         ESP32 Arduino implementation
examples/arduino/Basic/              Minimal PlatformIO/Arduino example
python/                              Python package root
protocol/                            Shared HTTP API documentation
docs/releases/                       Release notes
tools/check_versions.py              Release consistency check
VERSION                              Shared release version
library.json                         PlatformIO library manifest
```

## ESP32 / PlatformIO Usage

Pin the dependency to a release tag:

```ini
lib_deps =
  Watchdog_JSaClient_ESP32=https://github.com/honza540/watchdog-client.git#v0.1.1
```

Minimal setup:

```cpp
#include <WatchdogJSaClient.h>

WatchdogJSaClient client;

void sendHeartbeat() {
  WatchdogJSaClientSettings settings;
  settings.deviceId = "device-1";
  settings.deviceToken = "secret";
  settings.timeoutMs = 8000;
  client.configure(settings);

  String url = WatchdogJSaClient::endpointUrl("https://example.com", "/api/v1/heartbeat");
  WatchdogJSaClientResult result = client.heartbeat(url, 1, 3);
}
```

The ESP32 runtime source files in `arduino/src` are copied byte-for-byte from the currently used PlatformIO dependency version `0.1.1`.

## Python Usage

Install from the Python package subdirectory:

```text
watchdog-client @ git+https://github.com/honza540/watchdog-client.git@v0.1.1#subdirectory=python
```

Minimal usage:

```python
from watchdog_client import WatchdogClient, WatchdogClientSettings

client = WatchdogClient(
    WatchdogClientSettings(
        server_url="http://127.0.0.1:8787",
        device_id="device-1",
        device_token="secret",
    )
)

result = client.heartbeat(state="ok", status="alive")
print(result.ok, result.http_code, result.body)
```

## Versioning

This repository uses one shared semantic version for both artifacts:

- `VERSION`
- `library.json`
- `python/pyproject.toml`
- Git tag, for example `v0.1.1`

Run this before tagging:

```powershell
py -3.13 tools/check_versions.py
```

## Protocol

See `protocol/protocol.md` for the watchdog HTTP API contract used by both clients.

## Release Notes

See `docs/releases/0.1.1.md` for the initial monorepo release notes.