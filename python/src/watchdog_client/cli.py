from __future__ import annotations

import argparse
import json

from .client import WatchdogClient, WatchdogClientSettings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="JSa watchdog HTTP client")
    parser.add_argument("--server-url", required=True)
    parser.add_argument("--base-path", default="", help="Optional server path prefix, for example /watchdog")
    parser.add_argument("--device-id", default="")
    parser.add_argument("--device-token", default="")
    parser.add_argument("--global-token", default="")
    parser.add_argument("--secret-in-url", action="store_true")
    parser.add_argument("--timeout-seconds", type=float, default=8.0)

    subparsers = parser.add_subparsers(dest="command", required=True)

    heartbeat = subparsers.add_parser("heartbeat")
    heartbeat.add_argument("--state", default="ok")
    heartbeat.add_argument("--status", default="")
    heartbeat.add_argument("--get", action="store_true", help="Use GET /api/v1/heartbeat instead of POST")

    event = subparsers.add_parser("event")
    event.add_argument("--severity", default="warning")
    event.add_argument("--state", default="")
    event.add_argument("--title", default="")
    event.add_argument("--text", default="")

    message = subparsers.add_parser("message")
    message.add_argument("--type", dest="message_type", required=True)
    message.add_argument("--source", required=True)
    message.add_argument("--title", required=True)
    message.add_argument("--text", required=True)
    message.add_argument("--severity", default="info")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    client = WatchdogClient(
        WatchdogClientSettings(
            server_url=args.server_url,
            base_path=args.base_path,
            device_id=args.device_id,
            device_token=args.device_token,
            global_token=args.global_token,
            secret_in_url=args.secret_in_url,
            timeout_seconds=args.timeout_seconds,
        )
    )

    if args.command == "heartbeat":
        result = client.heartbeat_get(state=args.state, status=args.status) if args.get else client.heartbeat(state=args.state, status=args.status)
    elif args.command == "event":
        result = client.event(severity=args.severity, state=args.state, title=args.title, text=args.text)
    elif args.command == "message":
        result = client.message(message_type=args.message_type, source=args.source, title=args.title, text=args.text, severity=args.severity)
    else:
        raise AssertionError(args.command)

    print(json.dumps({"ok": result.ok, "http_code": result.http_code, "payload": result.payload, "error": result.error}, ensure_ascii=False))
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
