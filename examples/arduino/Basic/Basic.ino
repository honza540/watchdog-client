#include <Arduino.h>
#include <WiFi.h>
#include <WatchdogJSaClient.h>

const char *WIFI_SSID = "your-wifi";
const char *WIFI_PASSWORD = "your-password";

WatchdogJSaClient watchdog;

void setup() {
  Serial.begin(115200);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(250);
    Serial.print('.');
  }
  Serial.println();
  Serial.println(WiFi.localIP());

  WatchdogJSaClientSettings settings;
  settings.deviceId = "device-1";
  settings.deviceToken = "secret";
  settings.timeoutMs = 8000;
  watchdog.configure(settings);

  String url = WatchdogJSaClient::endpointUrl("http://127.0.0.1:8787", "/api/v1/heartbeat");
  watchdog.heartbeat(url, 1, 1);
}

void loop() {
}