from __future__ import annotations

import shutil
from dataclasses import dataclass

from autk.core.errors import DependencyMissingError
from autk.core.subprocess import run_process


@dataclass(frozen=True, slots=True)
class BinaryInfo:
    name: str
    executable: str | None
    available: bool
    version: str | None = None
    hint: str | None = None


def find_binary(name: str, hint: str | None = None) -> BinaryInfo:
    executable = shutil.which(name)
    return BinaryInfo(name=name, executable=executable, available=executable is not None, hint=hint)


def require_binary(name: str, hint: str | None = None) -> str:
    executable = shutil.which(name)
    if executable is None:
        raise DependencyMissingError(f"{name} executable was not found.", hint=hint)
    return executable


def first_version_line(args: list[str], timeout: int = 20) -> str | None:
    result = run_process(args, timeout=timeout)
    text = (result.stdout or result.stderr).strip()
    return text.splitlines()[0] if text else None
