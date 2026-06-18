from __future__ import annotations

import shutil
from pathlib import Path
from time import perf_counter

from autk.core.errors import InputError, UsageError
from autk.core.schemas import Artifact, CommandResult, Metrics
from autk.integrations import ocrmypdf
from autk.modules.inspect import inspect_pdf
from autk.modules.read import _read_pdf


def pdf(
    input_path: Path,
    output_path: Path,
    lang: str,
    sidecar: Path | None,
    force: bool = False,
    overwrite: bool = False,
    timeout: int = 120,
    command: str = "autk ocr pdf",
) -> CommandResult:
    start = perf_counter()
    if not input_path.exists():
        raise InputError(f"Input does not exist: {input_path}")
    if input_path.suffix.lower() != ".pdf":
        raise UsageError("ocr pdf only accepts PDF input.")
    if output_path.exists() and not overwrite:
        raise UsageError(
            f"Output already exists: {output_path}", hint="Pass --overwrite to replace it."
        )
    if sidecar is not None and sidecar.exists() and not overwrite:
        raise UsageError(
            f"Sidecar already exists: {sidecar}", hint="Pass --overwrite to replace it."
        )

    artifacts = [Artifact(path=str(output_path), kind="pdf", mime_type="application/pdf")]
    warnings: list[str] = []
    pdf_info = inspect_pdf(input_path)
    if pdf_info.get("text_layer") and not force:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(input_path, output_path)
        warnings.append("PDF already has a text layer; copied input to output without OCR.")
        if sidecar is not None:
            sidecar.parent.mkdir(parents=True, exist_ok=True)
            sidecar.write_text(_read_pdf(input_path, None), encoding="utf-8", newline="")
            artifacts.append(Artifact(path=str(sidecar), kind="text"))
    else:
        ocrmypdf.ocr_pdf(input_path, output_path, lang, sidecar, force, timeout)
        if sidecar is not None:
            artifacts.append(Artifact(path=str(sidecar), kind="text"))

    duration_ms = int((perf_counter() - start) * 1000)
    return CommandResult(
        command=command,
        input={"path": str(input_path), "lang": lang, "force": force},
        output={"path": str(output_path), "sidecar": str(sidecar) if sidecar else None},
        artifacts=artifacts,
        warnings=warnings,
        metrics=Metrics(duration_ms=duration_ms, bytes_in=input_path.stat().st_size),
        data={"ocr": not warnings},
    )
