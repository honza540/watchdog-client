#ifndef WATCHDOG_JSA_CLIENT_H
#define WATCHDOG_JSA_CLIENT_H

#include <Arduino.h>

struct WatchdogJSaClientSettings {
  String deviceId;
  String deviceToken;
  uint32_t timeoutMs = 8000UL;
  const char *deviceIdHeader = "X-Watchdog-Device-Id";
  const char *deviceTokenHeader = "X-Watchdog-Device-Token";
};

struct WatchdogJSaClientResult {
  bool ok = false;
  int httpCode = 0;
  String error;
};

class WatchdogJSaClient {
 public:
  void configure(const WatchdogJSaClientSettings &settings);
  const WatchdogJSaClientSettings &settings() const { return settings_; }

  WatchdogJSaClientResult request(const char *label,
                                  const String &url,
                                  const String &method,
                                  const String &payload,
                                  uint8_t attempt = 0,
                                  uint8_t maxAttempts = 0);

  WatchdogJSaClientResult heartbeat(const String &url,
                                    uint8_t attempt = 0,
                                    uint8_t maxAttempts = 0);

  WatchdogJSaClientResult message(const char *label,
                                  const String &url,
                                  const String &method,
                                  const String &payload);

  static String endpointUrl(const String &baseUrl, const String &apiPath);
  static String urlEncode(const String &value);
  static String jsonEscape(const String &value);
  static const char *httpClientFailureHint(int httpCode);
  static const char *failureHint(int httpCode);

 private:
  String timeoutText() const;
  String httpTargetLogText(const String &url) const;

  WatchdogJSaClientSettings settings_;
};

#endif
