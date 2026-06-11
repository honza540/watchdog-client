# watchdog-client Python Package

Python HTTP client for JSa watchdog server endpoints.

## Install

```text
watchdog-client @ git+https://github.com/honza540/watchdog-client.git@v0.1.1#subdirectory=python
```

## CLI

```powershell
watchdog-client heartbeat --server-url http://127.0.0.1:8787 --device-id device-1 --device-token secret --state ok --status alive
watchdog-client event --server-url http://127.0.0.1:8787 --device-id device-1 --device-token secret --severity warning --title "Sensor" --text "Temperature high"
```