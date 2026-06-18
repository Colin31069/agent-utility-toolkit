from __future__ import annotations

from pathlib import Path

from autk.core.subprocess import require_success, run_process
from autk.integrations.common import BinaryInfo, find_binary, first_version_line, require_binary

HINT = "Install OCRmyPDF and Tesseract, or use the Docker image."


def detect() -> BinaryInfo:
    info = find_binary("ocrmypdf", HINT)
    if not info.available or info.executable is None:
        return info
    version = first_version_line([info.executable, "--version"])
    return BinaryInfo("ocrmypdf", info.executable, True, version, HINT)


def ocr_pdf(
    input_path: Path,
    output_path: Path,
    lang: str,
    sidecar: Path | None,
    force: bool,
    timeout: int,
) -> None:
    executable = require_binary("ocrmypdf", HINT)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    args = [executable, "--language", lang]
    if sidecar is not None:
        sidecar.parent.mkdir(parents=True, exist_ok=True)
        args.extend(["--sidecar", str(sidecar)])
    if force:
        args.append("--force-ocr")
    else:
        args.append("--skip-text")
    args.extend([str(input_path), str(output_path)])
    result = run_process(args, timeout=timeout)
    require_success(result, hint=HINT)
