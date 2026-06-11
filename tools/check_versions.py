from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_RE = re.compile(r'^version\s*=\s*"([^"]+)"', re.MULTILINE)
INIT_RE = re.compile(r'^__version__\s*=\s*VERSION', re.MULTILINE)
CLIENT_VERSION_RE = re.compile(r'^VERSION\s*=\s*"([^"]+)"', re.MULTILINE)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def read_root_version() -> str:
    return read_text(ROOT / "VERSION").strip()


def read_pyproject_version() -> str:
    text = read_text(ROOT / "python" / "pyproject.toml")
    match = VERSION_RE.search(text)
    if match is None:
        raise RuntimeError("Could not find version in python/pyproject.toml")
    return match.group(1)


def read_python_client_version() -> str:
    text = read_text(ROOT / "python" / "src" / "watchdog_client" / "client.py")
    match = CLIENT_VERSION_RE.search(text)
    if match is None:
        raise RuntimeError("Could not find VERSION in Python client")
    init_text = read_text(ROOT / "python" / "src" / "watchdog_client" / "__init__.py")
    if INIT_RE.search(init_text) is None:
        raise RuntimeError("Python package __version__ must alias VERSION")
    return match.group(1)


def read_platformio_version() -> str:
    payload = json.loads(read_text(ROOT / "library.json"))
    return str(payload["version"])


def main() -> int:
    versions = {
        "VERSION": read_root_version(),
        "library.json": read_platformio_version(),
        "python/pyproject.toml": read_pyproject_version(),
        "python client VERSION": read_python_client_version(),
    }
    expected = versions["VERSION"]
    mismatches = {name: version for name, version in versions.items() if version != expected}
    if mismatches:
        for name, version in versions.items():
            print(f"{name}: {version}")
        print(f"Version mismatch; expected all versions to be {expected}", file=sys.stderr)
        return 1
    print(f"All artifact versions match: {expected}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())