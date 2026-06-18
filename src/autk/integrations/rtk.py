from __future__ import annotations

from autk.integrations.common import BinaryInfo, find_binary, first_version_line

HINT = "Install rtk or add it to PATH. On Windows, check WSL/Git Bash if needed."


def detect() -> BinaryInfo:
    info = find_binary("rtk", HINT)
    if not info.available or info.executable is None:
        return info
    version = first_version_line([info.executable, "--version"])
    return BinaryInfo("rtk", info.executable, True, version, HINT)
