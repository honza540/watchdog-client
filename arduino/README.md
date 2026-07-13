# WatchdogClient_ESP32

ESP32 Arduino HTTP client for watchdog endpoints.

The library owns the HTTP transport concerns: headers, GET/POST calls, HTTPS
client setup, timeout handling, result mapping, endpoint URL joining, and
diagnostic hints. Applications keep their own scheduling, storage, and UI.

## Minimal Usage

```cpp
#include <WatchdogClient.h>

WatchdogClient client;

void sendHeartbeat() {
  WatchdogClientSettings settings;
  settings.deviceId = "device-1";
  settings.deviceToken = "secret";
  settings.timeoutMs = 8000;
  client.configure(settings);

  String url = WatchdogClient::endpointUrl("https://example.com/watchdog", "/api/v1/heartbeat");
  WatchdogClientResult result = client.heartbeat(url, 1, 3);
}
```
