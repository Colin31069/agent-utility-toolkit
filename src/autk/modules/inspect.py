from __future__ import annotations

import mimetypes
import zipfile
from pathlib import Path
from time import perf_counter
from typing import Any

import chardet
from pypdf import PdfReader

from autk.core.errors import InputError
from autk.core.schemas import CommandResult, Metrics

OFFICE_SUFFIXES = {".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp"}
TEXT_SUFFIXES = {
    ".txt",
    ".md",
    ".csv",
    ".tsv",
    ".json",
    ".jsonl",
    ".xml",
    ".html",
    ".htm",
    ".log",
    ".py",
}


def detect_kind(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return "pdf"
    if suffix in OFFICE_SUFFIXES:
        return suffix.removeprefix(".")
    if suffix in TEXT_SUFFIXES:
        return "text"
    mime_type, _ = mimetypes.guess_type(path.name)
    if mime_type and mime_type.startswith("text/"):
        return "text"
    return "binary"


def sample_bytes(path: Path, size: int = 131_072) -> bytes:
    with path.open("rb") as handle:
        return handle.read(size)


def detect_encoding(path: Path) -> dict[str, Any]:
    sample = sample_bytes(path)
    result = chardet.detect(sample)
    return {
        "encoding": result.get("encoding"),
        "confidence": result.get("confidence"),
        "language": result.get("language"),
    }


def inspect_pdf(path: Path) -> dict[str, Any]:
    reader = PdfReader(str(path))
    text_pages = 0
    checked_pages = min(len(reader.pages), 5)
    for page in reader.pages[:checked_pages]:
        text = page.extract_text() or ""
        if text.strip():
            text_pages += 1
    return {
        "pages": len(reader.pages),
        "text_layer": text_pages > 0,
        "checked_pages": checked_pages,
    }


def inspect_office(path: Path) -> dict[str, Any]:
    is_zip = zipfile.is_zipfile(path)
    return {"zip_container": is_zip}


def inspect_path(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise InputError(f"Input does not exist: {path}", hint="Check the path and try again.")
    if not path.is_file():
        raise InputError(f"Input is not a file: {path}")

    stat = path.stat()
    kind = detect_kind(path)
    mime_type, _ = mimetypes.guess_type(path.name)
    metadata: dict[str, Any] = {
        "path": str(path),
        "name": path.name,
        "suffix": path.suffix.lower(),
        "kind": kind,
        "mime_type": mime_type,
        "bytes": stat.st_size,
    }
    if kind == "pdf":
        metadata.update(inspect_pdf(path))
    elif kind == "text":
        metadata["encoding"] = detect_encoding(path)
    elif kind in {"docx", "xlsx", "pptx", "odt", "ods", "odp"}:
        metadata.update(inspect_office(path))
    return metadata


def run(path: Path, command: str = "autk inspect") -> CommandResult:
    start = perf_counter()
    metadata = inspect_path(path)
    duration_ms = int((perf_counter() - start) * 1000)
    return CommandResult(
        command=command,
        input={"path": str(path)},
        output={"format": "json"},
        metrics=Metrics(duration_ms=duration_ms, bytes_in=metadata["bytes"]),
        data=metadata,
    )
