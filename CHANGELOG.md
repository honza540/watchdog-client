# Changelog

## 0.2.2

- Added Python `WatchdogClientSettings.base_path` for reverse-proxy deployments mounted below `/watchdog`.
- Added CLI `--base-path` support.
- Updated shared protocol docs, Python docs, and Arduino examples for `/watchdog` base-path deployments.
- Documented that the protocol is not versioned separately from client releases and server compatibility notes.

## 0.2.1

Documentation cleanup.

- Removed the remaining `JSa watchdog` wording from current README documentation.
- Updated current install examples and shared artifact versions to `0.2.1`.

## 0.2.0

Breaking Arduino API rename.

- Renamed the ESP32 Arduino public API from `WatchdogJSaClient*` to `WatchdogClient*`.
- Renamed the Arduino header/source files to `WatchdogClient.h` and `WatchdogClient.cpp`.
- Renamed the PlatformIO library artifact from `Watchdog_JSaClient_ESP32` to `WatchdogClient_ESP32`.
- Updated documentation, examples, and shared artifact versions to `0.2.0`.
- Removed the old Arduino API names instead of keeping compatibility aliases.

## 0.1.1

Initial monorepo release for the shared watchdog clients.

- Added the current ESP32 Arduino client used by `AudioI2SMicWebserver` without changing `WatchdogJSaClient.h` or `WatchdogJSaClient.cpp`.
- Preserved the PlatformIO library name `Watchdog_JSaClient_ESP32` and version `0.1.1`.
- Added root `library.json` metadata so PlatformIO can consume the ESP32 library from this monorepo while source files live in `arduino/src`.
- Added the Python package `watchdog-client` with stdlib HTTP client support for heartbeat, event, global message, and generic request calls.
- Added shared watchdog API documentation and release/version consistency checks.
