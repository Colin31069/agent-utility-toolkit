from __future__ import annotations

from pathlib import Path
from time import perf_counter

import chardet

from autk.core.errors import InputError, UsageError
from autk.core.schemas import Artifact, CommandResult, Metrics


def detect(path: Path, command: str = "autk encoding detect") -> CommandResult:
    start = perf_counter()
    if not path.exists():
        raise InputError(f"Input does not exist: {path}")
    raw = path.read_bytes()
    result = chardet.detect(raw[:262_144])
    duration_ms = int((perf_counter() - start) * 1000)
    return CommandResult(
        command=command,
        input={"path": str(path)},
        output={"format": "json"},
        metrics=Metrics(duration_ms=duration_ms, bytes_in=len(raw)),
        data={
            "encoding": result.get("encoding"),
            "confidence": result.get("confidence"),
            "language": result.get("language"),
        },
    )


def fix(
    path: Path,
    output_path: Path,
    to_encoding: str = "utf-8",
    from_encoding: str | None = None,
    overwrite: bool = False,
    command: str = "autk encoding fix",
) -> CommandResult:
    start = perf_counter()
    if not path.exists():
        raise InputError(f"Input does not exist: {path}")
    if output_path.exists() and not overwrite:
        raise UsageError(
            f"Output already exists: {output_path}", hint="Pass --overwrite to replace it."
        )

    raw = path.read_bytes()
    detection = chardet.detect(raw[:262_144])
    source_encoding = from_encoding or detection.get("encoding")
    confidence = float(detection.get("confidence") or 0)
    if not source_encoding:
        raise InputError(
            "Could not detect input encoding.", hint="Pass --from with a known encoding."
        )
    if from_encoding is None and confidence < 0.5:
        raise InputError(
            f"Encoding confidence is low ({confidence:.2f}).",
            hint="Pass --from with a known encoding to proceed.",
        )

    text = raw.decode(source_encoding, errors="replace")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding=to_encoding, newline="")
    duration_ms = int((perf_counter() - start) * 1000)
    return CommandResult(
        command=command,
        input={"path": str(path), "encoding": source_encoding},
        output={"path": str(output_path), "encoding": to_encoding},
        artifacts=[Artifact(path=str(output_path), kind="text")],
        warnings=[] if "\ufffd" not in text else ["Replacement characters were inserted."],
        metrics=Metrics(duration_ms=duration_ms, bytes_in=len(raw)),
        data={
            "detected": detection,
            "source_encoding": source_encoding,
            "target_encoding": to_encoding,
        },
    )
