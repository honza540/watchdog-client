# Changelog

## 0.1.1

Initial monorepo release for the shared watchdog clients.

- Added the current ESP32 Arduino client used by `AudioI2SMicWebserver` without changing `WatchdogJSaClient.h` or `WatchdogJSaClient.cpp`.
- Preserved the PlatformIO library name `Watchdog_JSaClient_ESP32` and version `0.1.1`.
- Added root `library.json` metadata so PlatformIO can consume the ESP32 library from this monorepo while source files live in `arduino/src`.
- Added the Python package `watchdog-client` with stdlib HTTP client support for heartbeat, event, global message, and generic request calls.
- Added shared watchdog API documentation and release/version consistency checks.