from __future__ import annotations

import tempfile
from pathlib import Path

from autk.core.subprocess import require_success, run_process
from autk.integrations.common import BinaryInfo, find_binary, first_version_line, require_binary

HINT = "Install LibreOffice, or use the Docker image for Office conversion."


def detect() -> BinaryInfo:
    info = find_binary("soffice", HINT)
    if not info.available or info.executable is None:
        return info
    version = first_version_line([info.executable, "--version"])
    return BinaryInfo("soffice", info.executable, True, version, HINT)


def convert(input_path: Path, output_dir: Path, target: str, timeout: int = 120) -> Path:
    executable = require_binary("soffice", HINT)
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="autk-lo-profile-") as profile_dir:
        profile_uri = Path(profile_dir).resolve().as_uri()
        args = [
            executable,
            "--headless",
            f"-env:UserInstallation={profile_uri}",
            "--convert-to",
            target,
            "--outdir",
            str(output_dir),
            str(input_path),
        ]
        result = run_process(args, timeout=timeout)
        require_success(result, hint=HINT)
    expected = output_dir / f"{input_path.stem}.{target.split(':', 1)[0]}"
    return expected
