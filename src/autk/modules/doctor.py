from __future__ import annotations

from dataclasses import asdict, is_dataclass
from pathlib import Path
from platform import platform, python_version
from time import perf_counter

from autk.core.schemas import CommandResult, Metrics
from autk.integrations import libreoffice, ocrmypdf, pandoc, rtk, tesseract


def _serialize(value: object) -> object:
    if is_dataclass(value):
        return asdict(value)
    return value


def run(command: str = "autk doctor") -> CommandResult:
    start = perf_counter()
    checks = {
        "python": {"available": True, "version": python_version(), "platform": platform()},
        "libreoffice": _serialize(libreoffice.detect()),
        "ocrmypdf": _serialize(ocrmypdf.detect()),
        "tesseract": tesseract.detect(),
        "pandoc": _serialize(pandoc.detect()),
        "rtk": _serialize(rtk.detect()),
    }
    warnings = [
        f"{name} is not available."
        for name, value in checks.items()
        if isinstance(value, dict) and value.get("available") is False
    ]
    duration_ms = int((perf_counter() - start) * 1000)
    return CommandResult(
        command=command,
        input={},
        output={"format": "json"},
        warnings=warnings,
        metrics=Metrics(duration_ms=duration_ms),
        data={"checks": checks, "cwd": str(Path.cwd())},
    )
