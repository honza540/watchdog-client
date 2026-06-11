#include "WatchdogJSaClient.h"

#include <HTTPClient.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <stdarg.h>
#include <stdio.h>

namespace {

bool serialLogLineStart = true;

void serialLogPrefix() {
  char timestamp[20];
  const uint32_t nowMs = millis();
  snprintf(timestamp,
           sizeof(timestamp),
           "[%lu.%03lu] ",
           static_cast<unsigned long>(nowMs / 1000UL),
           static_cast<unsigned long>(nowMs % 1000UL));
  timestamp[sizeof(timestamp) - 1] = '\0';
  Serial.print(timestamp);
}

void serialLogWrite(char value) {
  if (serialLogLineStart && value != '\n' && value != '\r') {
    serialLogPrefix();
  }
  Serial.write(value);
  if (value == '\n') {
    serialLogLineStart = true;
  } else if (value != '\r') {
    serialLogLineStart = false;
  }
}

void serialLogPrint(const char *message) {
  if (message == nullptr) {
    return;
  }
  while (*message != '\0') {
    serialLogWrite(*message++);
  }
}

void serialLogPrintf(const char *format, ...) {
  char buffer[768];
  va_list args;
  va_start(args, format);
  vsnprintf(buffer, sizeof(buffer), format, args);
  va_end(args);
  buffer[sizeof(buffer) - 1] = '\0';
  serialLogPrint(buffer);
}

String truncateForLog(const String &value, uint16_t maxLength) {
  if (value.length() <= maxLength) {
    return value;
  }
  if (maxLength <= 3) {
    return value.substring(0, maxLength);
  }
  return value.substring(0, maxLength - 3) + "...";
}

int defaultHttpPort(const String &scheme) {
  if (scheme == "https") {
    return 443;
  }
  return 80;
}

struct HttpTargetInfo {
  String scheme;
  String host;
  String path;
  int port = 0;
  bool valid = false;
};

HttpTargetInfo parseHttpTarget(const String &url) {
  HttpTargetInfo target;
  int schemeEnd = url.indexOf("://");
  if (schemeEnd <= 0) {
    return target;
  }

  target.scheme = url.substring(0, schemeEnd);
  target.scheme.toLowerCase();
  target.port = defaultHttpPort(target.scheme);

  int authorityStart = schemeEnd + 3;
  if (authorityStart >= static_cast<int>(url.length())) {
    return target;
  }

  int authorityEnd = url.length();
  int slash = url.indexOf('/', authorityStart);
  int query = url.indexOf('?', authorityStart);
  int fragment = url.indexOf('#', authorityStart);
  if (slash >= 0 && slash < authorityEnd) authorityEnd = slash;
  if (query >= 0 && query < authorityEnd) authorityEnd = query;
  if (fragment >= 0 && fragment < authorityEnd) authorityEnd = fragment;

  String authority = url.substring(authorityStart, authorityEnd);
  int userInfoEnd = authority.lastIndexOf('@');
  if (userInfoEnd >= 0) {
    authority = authority.substring(userInfoEnd + 1);
  }

  if (authority.startsWith("[")) {
    int bracketEnd = authority.indexOf(']');
    if (bracketEnd <= 0) {
      return target;
    }
    target.host = authority.substring(0, bracketEnd + 1);
    if (bracketEnd + 1 < static_cast<int>(authority.length()) && authority[bracketEnd + 1] == ':') {
      int parsedPort = authority.substring(bracketEnd + 2).toInt();
      if (parsedPort > 0) {
        target.port = parsedPort;
      }
    }
  } else {
    int portSeparator = authority.lastIndexOf(':');
    if (portSeparator > 0) {
      int parsedPort = authority.substring(portSeparator + 1).toInt();
      if (parsedPort > 0) {
        target.port = parsedPort;
        target.host = authority.substring(0, portSeparator);
      } else {
        target.host = authority;
      }
    } else {
      target.host = authority;
    }
  }

  if (target.host.length() == 0) {
    return target;
  }

  target.path = authorityEnd < static_cast<int>(url.length()) ? url.substring(authorityEnd) : "/";
  if (target.path.length() == 0) {
    target.path = "/";
  }
  target.valid = true;
  return target;
}

}  // namespace

void WatchdogJSaClient::configure(const WatchdogJSaClientSettings &settings) {
  settings_ = settings;
  settings_.deviceId.trim();
  settings_.deviceToken.trim();
  if (settings_.timeoutMs == 0) {
    settings_.timeoutMs = 8000UL;
  }
  if (settings_.deviceIdHeader == nullptr) {
    settings_.deviceIdHeader = "X-Watchdog-Device-Id";
  }
  if (settings_.deviceTokenHeader == nullptr) {
    settings_.deviceTokenHeader = "X-Watchdog-Device-Token";
  }
}

WatchdogJSaClientResult WatchdogJSaClient::request(const char *label,
                                                   const String &url,
                                                   const String &method,
                                                   const String &payload,
                                                   uint8_t attempt,
                                                   uint8_t maxAttempts) {
  WatchdogJSaClientResult result;
  const char *requestLabel = label != nullptr ? label : "Watchdog";

  if (WiFi.status() != WL_CONNECTED) {
    result.error = "wifi_disconnected";
    return result;
  }
  if (url.length() == 0) {
    result.error = "url_unset";
    return result;
  }

  String httpMethod = method;
  httpMethod.toUpperCase();
  if (httpMethod != "GET" && httpMethod != "POST") {
    result.error = "unsupported_method";
    return result;
  }

  String requestUrl = url;
  if (httpMethod == "GET" && payload.length() > 0) {
    requestUrl += requestUrl.indexOf('?') >= 0 ? "&" : "?";
    requestUrl += "payload=";
    requestUrl += urlEncode(payload);
  }

  String logUrl = truncateForLog(requestUrl, 220);
  String logTarget = httpTargetLogText(requestUrl);
  String deviceIdHeaderValue = jsonEscape(settings_.deviceId);
  const char *tokenState = settings_.deviceToken.length() ? "<set>" : "<unset>";
  if (maxAttempts > 0) {
    serialLogPrintf("%s %s call: url=%s target={%s} timeout=%s attempt=%u/%u headers={%s:\"%s\",%s:%s}\n",
                  requestLabel,
                  httpMethod.c_str(),
                  logUrl.c_str(),
                  logTarget.c_str(),
                  timeoutText().c_str(),
                  attempt,
                  maxAttempts,
                  settings_.deviceIdHeader,
                  deviceIdHeaderValue.c_str(),
                  settings_.deviceTokenHeader,
                  tokenState);
  } else {
    serialLogPrintf("%s %s call: url=%s target={%s} timeout=%s headers={%s:\"%s\",%s:%s}\n",
                  requestLabel,
                  httpMethod.c_str(),
                  logUrl.c_str(),
                  logTarget.c_str(),
                  timeoutText().c_str(),
                  settings_.deviceIdHeader,
                  deviceIdHeaderValue.c_str(),
                  settings_.deviceTokenHeader,
                  tokenState);
  }

  WiFiClient plainClient;
  WiFiClientSecure secureClient;
  WiFiClient *client = &plainClient;
  bool https = requestUrl.startsWith("https://");
  if (https) {
    secureClient.setInsecure();
    secureClient.setTimeout((settings_.timeoutMs + 999UL) / 1000UL);
    client = &secureClient;
  }

  HTTPClient http;
  http.setConnectTimeout(static_cast<int32_t>(settings_.timeoutMs));
  http.setTimeout(static_cast<uint16_t>(settings_.timeoutMs));
  http.setReuse(false);

  if (!http.begin(*client, requestUrl)) {
    result.error = "http_begin_failed";
    serialLogPrintf("%s %s setup failed: error=%s hint=%s\n",
                  requestLabel,
                  httpMethod.c_str(),
                  result.error.c_str(),
                  failureHint(result.httpCode));
    return result;
  }

  http.addHeader(settings_.deviceIdHeader, settings_.deviceId);
  http.addHeader(settings_.deviceTokenHeader, settings_.deviceToken);
  if (httpMethod == "POST") {
    http.addHeader("Content-Type", "application/json");
  }

  if (httpMethod == "POST") {
    result.httpCode = http.POST(payload);
  } else {
    result.httpCode = http.GET();
  }
  if (result.httpCode >= 200 && result.httpCode < 300) {
    result.ok = true;
  } else if (result.httpCode <= 0) {
    result.error = http.errorToString(result.httpCode);
  } else {
    result.error = "http_" + String(result.httpCode);
  }
  if (result.ok) {
    serialLogPrintf("%s %s result: ok http=%d\n",
                  requestLabel,
                  httpMethod.c_str(),
                  result.httpCode);
  } else {
    serialLogPrintf("%s %s result: failed http=%d error=%s hint=%s\n",
                  requestLabel,
                  httpMethod.c_str(),
                  result.httpCode,
                  result.error.c_str(),
                  failureHint(result.httpCode));
  }
  http.end();
  return result;
}

WatchdogJSaClientResult WatchdogJSaClient::heartbeat(const String &url,
                                                     uint8_t attempt,
                                                     uint8_t maxAttempts) {
  return request("Heartbeat", url, "GET", "", attempt, maxAttempts);
}

WatchdogJSaClientResult WatchdogJSaClient::message(const char *label,
                                                   const String &url,
                                                   const String &method,
                                                   const String &payload) {
  return request(label, url, method, payload);
}

String WatchdogJSaClient::endpointUrl(const String &baseUrl, const String &apiPath) {
  if (baseUrl.length() == 0) {
    return "";
  }
  if (apiPath.length() == 0) {
    return baseUrl;
  }

  String url = baseUrl;
  String path = apiPath;
  while (url.endsWith("/") && path.startsWith("/")) {
    url.remove(url.length() - 1);
  }
  if (!url.endsWith("/") && !path.startsWith("/")) {
    url += "/";
  }
  url += path;
  return url;
}

String WatchdogJSaClient::urlEncode(const String &value) {
  String encoded;
  encoded.reserve(value.length() + 8);
  const char hex[] = "0123456789ABCDEF";
  for (uint16_t i = 0; i < value.length(); ++i) {
    uint8_t c = static_cast<uint8_t>(value[i]);
    if ((c >= 'A' && c <= 'Z') ||
        (c >= 'a' && c <= 'z') ||
        (c >= '0' && c <= '9') ||
        c == '-' || c == '_' || c == '.' || c == '~') {
      encoded += static_cast<char>(c);
    } else {
      encoded += '%';
      encoded += hex[(c >> 4) & 0x0F];
      encoded += hex[c & 0x0F];
    }
  }
  return encoded;
}

String WatchdogJSaClient::jsonEscape(const String &value) {
  String escaped;
  escaped.reserve(value.length() + 8);
  const char hex[] = "0123456789abcdef";
  for (uint16_t i = 0; i < value.length(); ++i) {
    char c = value[i];
    uint8_t uc = static_cast<uint8_t>(c);
    switch (c) {
      case '"':
        escaped += "\\\"";
        break;
      case '\\':
        escaped += "\\\\";
        break;
      case '\b':
        escaped += "\\b";
        break;
      case '\f':
        escaped += "\\f";
        break;
      case '\n':
        escaped += "\\n";
        break;
      case '\r':
        escaped += "\\r";
        break;
      case '\t':
        escaped += "\\t";
        break;
      default:
        if (uc < 32) {
          escaped += "\\u00";
          escaped += hex[(uc >> 4) & 0x0F];
          escaped += hex[uc & 0x0F];
        } else {
          escaped += c;
        }
        break;
    }
  }
  return escaped;
}

const char *WatchdogJSaClient::httpClientFailureHint(int httpCode) {
  switch (httpCode) {
    case 0:
      return "request was not sent; check earlier setup error";
    case -1:
      return "TCP connection refused: host is reachable, but the port has no listener or a firewall/server rejected it";
    case -2:
      return "failed to send HTTP headers";
    case -3:
      return "failed to send HTTP payload";
    case -4:
      return "not connected before the HTTP request could run";
    case -5:
      return "connection was lost during the HTTP request";
    case -6:
      return "no response stream was available";
    case -7:
      return "no HTTP server response was detected; check host, port and protocol";
    case -8:
      return "not enough RAM for the HTTP request";
    case -9:
      return "unsupported transfer encoding in the response";
    case -10:
      return "failed while writing response stream";
    case -11:
      return "read timeout: server accepted connection but did not answer in time";
    default:
      return "transport-level HTTPClient error before a usable HTTP status was received";
  }
}

const char *WatchdogJSaClient::failureHint(int httpCode) {
  if (httpCode <= 0) {
    return httpClientFailureHint(httpCode);
  }
  if (httpCode == 401 || httpCode == 403) {
    return "server rejected credentials; check watchdog device id/token";
  }
  if (httpCode == 404) {
    return "endpoint path was not found; check heartbeat API path";
  }
  if (httpCode == 405) {
    return "HTTP method is not allowed for this endpoint";
  }
  if (httpCode == 408 || httpCode == 504) {
    return "server-side timeout";
  }
  if (httpCode >= 500) {
    return "watchdog server returned an internal/server error";
  }
  if (httpCode >= 300 && httpCode < 400) {
    return "redirect response; firmware does not treat redirects as success";
  }
  return "server returned a non-2xx HTTP status";
}

String WatchdogJSaClient::timeoutText() const {
  if (settings_.timeoutMs % 1000UL == 0) {
    return String(settings_.timeoutMs / 1000UL) + "s";
  }
  return String(settings_.timeoutMs) + "ms";
}

String WatchdogJSaClient::httpTargetLogText(const String &url) const {
  HttpTargetInfo target = parseHttpTarget(url);
  if (!target.valid) {
    return "invalid_url";
  }
  return "scheme=" + target.scheme +
         " host=" + target.host +
         " port=" + String(target.port) +
         " path=" + truncateForLog(target.path, 140);
}
