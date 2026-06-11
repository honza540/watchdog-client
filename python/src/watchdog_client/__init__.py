from .client import (
    DEFAULT_DEVICE_ID_HEADER,
    DEFAULT_DEVICE_TOKEN_HEADER,
    DEFAULT_GLOBAL_TOKEN_HEADER,
    MIN_SERVER_VERSION,
    VERSION,
    WatchdogClient,
    WatchdogClientError,
    WatchdogClientResult,
    WatchdogClientSettings,
)

__version__ = VERSION

__all__ = [
    "DEFAULT_DEVICE_ID_HEADER",
    "DEFAULT_DEVICE_TOKEN_HEADER",
    "DEFAULT_GLOBAL_TOKEN_HEADER",
    "MIN_SERVER_VERSION",
    "VERSION",
    "WatchdogClient",
    "WatchdogClientError",
    "WatchdogClientResult",
    "WatchdogClientSettings",
]