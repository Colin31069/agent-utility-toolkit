from __future__ import annotations

from pathlib import Path

from autk.core.subprocess import require_success, run_process
from autk.integrations.common import BinaryInfo, find_binary, first_version_line, require_binary

HINT = "Install Pandoc, or choose a pure-Python conversion path when available."


def detect() -> BinaryInfo:
    info = find_binary("pandoc", HINT)
    if not info.available or info.executable is None:
        return info
    version = first_version_line([info.executable, "--version"])
    return BinaryInfo("pandoc", info.executable, True, version, HINT)


def convert(input_path: Path, output_path: Path, to_format: str, timeout: int = 120) -> None:
    executable = require_binary("pandoc", HINT)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    args = [executable, str(input_path), "--to", to_format, "--output", str(output_path)]
    result = run_process(args, timeout=timeout)
    require_success(result, hint=HINT)
