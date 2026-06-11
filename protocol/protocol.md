# Watchdog Client HTTP API

The watchdog client talks to the `watchdog_jsa` ingress API over HTTP or HTTPS.

Default server URL examples:

```text
http://127.0.0.1:8787
https://watchdog.example.com
```

## Device Authentication

Preferred device authentication uses request headers:

```text
X-Watchdog-Device-Id: <device-id>
X-Watchdog-Device-Token: <device-secret>
```

The server also supports secret-in-URL device paths:

```text
/api/v1/devices/<device-id>/<device-secret>/heartbeat
/api/v1/devices/<device-id>/<device-secret>/events
/api/v1/devices/<device-id>/<device-secret>/commands/poll?wait=30
/api/v1/devices/<device-id>/<device-secret>/commands/<command-id>/ack
```

Global message endpoints use the server token header:

```text
X-Watchdog-Token: <server-token>
```

## Device Heartbeat

Header-auth POST:

```text
POST /api/v1/heartbeat
```

Payload:

```json
{
  "id": "device-1",
  "state": "ok",
  "status": "alive"
}
```

Accepted response:

```json
{
  "status": "accepted",
  "device_id": "device-1",
  "state": "ok"
}
```

The server also accepts GET heartbeat calls:

```text
GET /api/v1/heartbeat?id=device-1&state=ok&status=alive
```

## Device Event

Header-auth POST:

```text
POST /api/v1/events
```

Payload:

```json
{
  "id": "device-1",
  "severity": "warning",
  "title": "Sensor warning",
  "text": "Temperature is above threshold",
  "data": {
    "temp_c": 31.2
  }
}
```

Accepted response:

```json
{
  "status": "accepted",
  "device_id": "device-1",
  "severity": "warning"
}
```

## Global Message

```text
POST /api/v1/messages
X-Watchdog-Token: <server-token>
```

Payload:

```json
{
  "type": "alert",
  "source": "timelapse",
  "title": "Downloader stalled",
  "text": "No new frames for 15 minutes",
  "severity": "warning"
}
```

## Compatibility

- Watchdog client release: `0.2.0`.
- Compatible server family: `watchdog_jsa` with server version `>=1.0.0`.
