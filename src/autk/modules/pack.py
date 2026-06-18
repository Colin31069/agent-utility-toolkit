from __future__ import annotations

import json
from pathlib import Path
from time import perf_counter

from autk.core.errors import InputError, UsageError
from autk.core.schemas import Artifact, CommandResult, Metrics
from autk.core.tokens import chunk_text, estimate_tokens
from autk.modules.inspect import detect_kind
from autk.modules.read import _decode_text


def _iter_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(file for file in path.rglob("*") if file.is_file())


def create(
    input_path: Path,
    output_path: Path,
    token_budget: int,
    overwrite: bool = False,
    command: str = "autk pack create",
) -> CommandResult:
    start = perf_counter()
    if not input_path.exists():
        raise InputError(f"Input does not exist: {input_path}")
    if output_path.exists() and not overwrite:
        raise UsageError(
            f"Output already exists: {output_path}", hint="Pass --overwrite to replace it."
        )

    pack: dict[str, object] = {
        "version": 1,
        "root": str(input_path),
        "token_budget": token_budget,
        "files": [],
    }
    warnings: list[str] = []
    total_tokens = 0
    for file in _iter_files(input_path):
        kind = detect_kind(file)
        if kind != "text":
            warnings.append(f"Skipped non-text file: {file}")
            continue
        try:
            text, encoding = _decode_text(file)
        except OSError as exc:
            warnings.append(f"Skipped unreadable file {file}: {exc}")
            continue
        chunks = chunk_text(text, token_budget)
        token_count = estimate_tokens(text)
        total_tokens += token_count
        pack["files"].append(
            {
                "path": str(file),
                "encoding": encoding,
                "bytes": file.stat().st_size,
                "tokens_estimated": token_count,
                "chunks": [
                    {
                        "chunk": index + 1,
                        "tokens": estimate_tokens(chunk),
                        "preview": chunk[:500],
                    }
                    for index, chunk in enumerate(chunks)
                ],
            }
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(pack, ensure_ascii=False, indent=2), encoding="utf-8")
    duration_ms = int((perf_counter() - start) * 1000)
    return CommandResult(
        command=command,
        input={"path": str(input_path), "token_budget": token_budget},
        output={"path": str(output_path), "format": "json"},
        artifacts=[
            Artifact(path=str(output_path), kind="context-pack", mime_type="application/json")
        ],
        warnings=warnings,
        metrics=Metrics(duration_ms=duration_ms, tokens_estimated=total_tokens),
        data={"files": len(pack["files"]), "tokens_estimated": total_tokens},
    )
