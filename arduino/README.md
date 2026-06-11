# Watchdog_JSaClient_ESP32

ESP32 Arduino HTTP client for JSa watchdog endpoints.

The library owns the HTTP transport concerns: headers, GET/POST calls, HTTPS
client setup, timeout handling, result mapping, endpoint URL joining, and
diagnostic hints. Applications keep their own scheduling, storage, and UI.

## Minimal Usage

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
