# Watchdog Client HTTP API

The watchdog client talks to the `watchdog_jsa` ingress API over HTTP or HTTPS.

Default server URL examples:

```text
http://127.0.0.1:2201/watchdog
https://watchdog.example.com/watchdog
```

The default reverse-proxy deployment mounts the ingress API below `/watchdog`.
Python callers can either include that prefix in `server_url` or pass
`base_path="/watchdog"` separately. Arduino callers should include the prefix
in the base URL passed to `WatchdogClient::endpointUrl`.

## Protocol Versioning

There is no separate wire-protocol version field. Protocol documentation changes
are tied to the watchdog-client release version and server compatibility notes.
The `/watchdog` base path is a deployment URL prefix; request payloads, response
payloads, and authentication headers are unchanged.

## Device Authentication

Preferred device authentication uses request headers:

```text
X-Watchdog-Device-Id: <device-id>
X-Watchdog-Device-Token: <device-secret>
```

The server also supports secret-in-URL device paths:

```text
/watchdog/api/v1/devices/<device-id>/<device-secret>/heartbeat
/watchdog/api/v1/devices/<device-id>/<device-secret>/events
/watchdog/api/v1/devices/<device-id>/<device-secret>/commands/poll?wait=30
/watchdog/api/v1/devices/<device-id>/<device-secret>/commands/<command-id>/ack
```

Global message endpoints use the server token header:

```text
X-Watchdog-Token: <server-token>
```

## Device Heartbeat

Header-auth POST:

```text
POST /watchdog/api/v1/heartbeat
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
GET /watchdog/api/v1/heartbeat?id=device-1&state=ok&status=alive
```

## Device Event

Header-auth POST:

```text
POST /watchdog/api/v1/events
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
POST /watchdog/api/v1/messages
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

- Watchdog client release: `0.2.2`.
- Compatible server family: `watchdog_jsa` with server version `>=1.0.0`.
- Base-path deployments require `watchdog_jsa` server `>=1.0.4` configured with
  `ingress_api.base_path`.
