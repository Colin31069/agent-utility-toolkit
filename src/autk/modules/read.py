from __future__ import annotations

from pathlib import Path
from time import perf_counter

import chardet
from pypdf import PdfReader

from autk.core.errors import InputError, UnsupportedFormatError
from autk.core.schemas import CommandResult, Metrics
from autk.core.tokens import chunk_text, estimate_tokens
from autk.modules.inspect import detect_kind


def _decode_text(path: Path) -> tuple[str, str | None]:
    raw = path.read_bytes()
    detection = chardet.detect(raw[:262_144])
    encoding = detection.get("encoding") or "utf-8"
    return raw.decode(encoding, errors="replace"), encoding


def _parse_pages(pages: str | None, total_pages: int) -> list[int]:
    if not pages:
        return list(range(total_pages))
    selected: set[int] = set()
    for part in pages.split(","):
        if "-" in part:
            start_text, end_text = part.split("-", 1)
            start = int(start_text)
            end = int(end_text)
            selected.update(range(start, end + 1))
        else:
            selected.add(int(part))
    indexes = sorted(page - 1 for page in selected if 1 <= page <= total_pages)
    if not indexes:
        raise InputError(
            "No valid PDF pages selected.", hint="Use 1-based pages, for example --pages 1-3."
        )
    return indexes


def _read_pdf(path: Path, pages: str | None) -> str:
    reader = PdfReader(str(path))
    parts: list[str] = []
    for index in _parse_pages(pages, len(reader.pages)):
        text = reader.pages[index].extract_text() or ""
        parts.append(f"\n\n<!-- page {index + 1} -->\n\n{text.strip()}")
    return "\n".join(parts).strip()


def run(
    path: Path,
    pages: str | None = None,
    chunk: int | None = None,
    max_lines: int | None = None,
    token_budget: int = 6000,
    fmt: str = "text",
    command: str = "autk read",
) -> CommandResult:
    start = perf_counter()
    if not path.exists():
        raise InputError(f"Input does not exist: {path}")
    kind = detect_kind(path)
    if kind == "pdf":
        content = _read_pdf(path, pages)
        encoding = None
    elif kind == "text":
        content, encoding = _decode_text(path)
    else:
        raise UnsupportedFormatError(
            f"Reading {kind} files is not supported directly.",
            hint="Use autk convert first, then autk read the converted text.",
        )

    if max_lines is not None:
        content = "\n".join(content.splitlines()[:max_lines])

    chunks = chunk_text(content, token_budget)
    warnings: list[str] = []
    data: dict[str, object] = {
        "kind": kind,
        "format": fmt,
        "encoding": encoding,
        "total_chunks": len(chunks),
        "tokens_estimated": estimate_tokens(content),
    }
    if chunk is not None:
        if chunk < 1 or chunk > len(chunks):
            raise InputError(f"Chunk {chunk} is out of range.", hint=f"Choose 1..{len(chunks)}.")
        selected = chunks[chunk - 1]
        data.update({"chunk": chunk, "content": selected, "tokens": estimate_tokens(selected)})
    elif len(chunks) > 1:
        warnings.append(
            "Content exceeded token budget; returning manifest instead of full content."
        )
        data["chunks"] = [
            {"chunk": index + 1, "tokens": estimate_tokens(chunk_text_value)}
            for index, chunk_text_value in enumerate(chunks)
        ]
    else:
        data["content"] = content

    duration_ms = int((perf_counter() - start) * 1000)
    return CommandResult(
        command=command,
        input={"path": str(path), "pages": pages, "chunk": chunk},
        output={"format": fmt},
        warnings=warnings,
        metrics=Metrics(
            duration_ms=duration_ms,
            bytes_in=path.stat().st_size,
            tokens_estimated=int(data["tokens_estimated"]),
        ),
        data=data,
    )
