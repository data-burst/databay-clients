"""The client runs on Linux and macOS; anything else stops with ``unsupported_platform``."""

from __future__ import annotations

import sys

from databurst_cli.errors import DataburstUsageError
from databurst_cli.settings import CLI_COMMAND

SUPPORTED_PLATFORMS = ("linux", "darwin")


def ensure_supported(platform: str = sys.platform) -> None:
    if platform.startswith(SUPPORTED_PLATFORMS):
        return
    hint = "Use WSL on Windows." if platform in {"win32", "cygwin"} else "Use Linux or macOS."
    raise DataburstUsageError(
        f"{CLI_COMMAND} runs on Linux and macOS, not {platform}. {hint}",
        code="unsupported_platform",
        details={"platform": platform},
    )
