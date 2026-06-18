from __future__ import annotations

import shutil
from pathlib import Path
from time import perf_counter

from autk.core.errors import DependencyMissingError, InputError, UsageError
from autk.core.schemas import Artifact, CommandResult, Metrics
from autk.integrations import libreoffice, pandoc
from autk.modules.inspect import detect_kind
from autk.modules.read import _decode_text, _read_pdf

SUPPORTED_TARGETS = {"pdf", "md", "txt", "html"}


def _copy_or_write_text(input_path: Path, output_path: Path, to_format: str) -> bool:
    kind = detect_kind(input_path)
    if kind == "text" and to_format in {"txt", "md", "html"}:
        text, _ = _decode_text(input_path)
        output_path.write_text(text, encoding="utf-8", newline="")
        return True
    if kind == "pdf" and to_format in {"txt", "md"}:
        output_path.write_text(_read_pdf(input_path, None), encoding="utf-8", newline="")
        return True
    if kind == "pdf" and to_format == "pdf":
        shutil.copyfile(input_path, output_path)
        return True
    return False


def run(
    input_path: Path,
    output_path: Path,
    to_format: str,
    overwrite: bool = False,
    timeout: int = 120,
    command: str = "autk convert",
) -> CommandResult:
    start = perf_counter()
    if not input_path.exists():
        raise InputError(f"Input does not exist: {input_path}")
    if to_format not in SUPPORTED_TARGETS:
        raise UsageError(f"Unsupported target format: {to_format}")
    if output_path.exists() and not overwrite:
        raise UsageError(
            f"Output already exists: {output_path}", hint="Pass --overwrite to replace it."
        )
    output_path.parent.mkdir(parents=True, exist_ok=True)

    warnings: list[str] = []
    if not _copy_or_write_text(input_path, output_path, to_format):
        kind = detect_kind(input_path)
        if to_format == "pdf" and kind in {"docx", "xlsx", "pptx", "odt", "ods", "odp"}:
            generated = libreoffice.convert(input_path, output_path.parent, "pdf", timeout=timeout)
            if generated != output_path:
                if generated.exists():
                    generated.replace(output_path)
                else:
                    raise DependencyMissingError(
                        "LibreOffice conversion did not produce the expected artifact.",
                        hint=libreoffice.HINT,
                    )
        elif to_format in {"md", "txt", "html"}:
            pandoc_format = "markdown" if to_format == "md" else to_format
            pandoc.convert(input_path, output_path, pandoc_format, timeout=timeout)
        else:
            raise DependencyMissingError(
                f"No available converter for {kind} to {to_format}.",
                hint="Install LibreOffice or Pandoc, or use the Docker image.",
            )
    duration_ms = int((perf_counter() - start) * 1000)
    return CommandResult(
        command=command,
        input={"path": str(input_path), "to": to_format},
        output={"path": str(output_path), "format": to_format},
        artifacts=[Artifact(path=str(output_path), kind=to_format)],
        warnings=warnings,
        metrics=Metrics(duration_ms=duration_ms, bytes_in=input_path.stat().st_size),
        data={"converted": True},
    )
