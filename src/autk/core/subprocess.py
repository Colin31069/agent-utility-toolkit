from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from autk.core.errors import ProcessingError, TimeoutError


@dataclass(frozen=True, slots=True)
class ProcessResult:
    args: list[str]
    returncode: int
    stdout: str
    stderr: str


def run_process(args: list[str], timeout: int = 120, cwd: Path | None = None) -> ProcessResult:
    try:
        completed = subprocess.run(
            args,
            cwd=cwd,
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise TimeoutError(
            f"Command timed out after {timeout}s: {args[0]}",
            hint="Increase --timeout or process a smaller input.",
        ) from exc
    except OSError as exc:
        raise ProcessingError(str(exc)) from exc

    return ProcessResult(
        args=args,
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )


def require_success(result: ProcessResult, hint: str | None = None) -> None:
    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or "External command failed."
        raise ProcessingError(message, hint=hint)
