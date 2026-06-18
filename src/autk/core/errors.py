from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class ExitCode(IntEnum):
    SUCCESS = 0
    USAGE = 1
    INPUT = 2
    DEPENDENCY = 3
    PROCESSING = 4
    TIMEOUT = 5
    PARTIAL = 6
    PERMISSION = 7
    INTERNAL = 8


@dataclass(slots=True)
class ErrorInfo:
    code: str
    message: str
    hint: str | None = None


class AutkError(Exception):
    exit_code: ExitCode = ExitCode.INTERNAL
    code = "INTERNAL_ERROR"
    default_hint: str | None = None

    def __init__(self, message: str, hint: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint if hint is not None else self.default_hint

    def to_error_info(self) -> ErrorInfo:
        return ErrorInfo(code=self.code, message=self.message, hint=self.hint)


class UsageError(AutkError):
    exit_code = ExitCode.USAGE
    code = "USAGE_ERROR"


class InputError(AutkError):
    exit_code = ExitCode.INPUT
    code = "INPUT_ERROR"


class UnsupportedFormatError(InputError):
    code = "UNSUPPORTED_FORMAT"


class DependencyMissingError(AutkError):
    exit_code = ExitCode.DEPENDENCY
    code = "DEPENDENCY_MISSING"


class ProcessingError(AutkError):
    exit_code = ExitCode.PROCESSING
    code = "PROCESSING_FAILED"


class TimeoutError(AutkError):
    exit_code = ExitCode.TIMEOUT
    code = "TIMEOUT"


class PermissionDeniedError(AutkError):
    exit_code = ExitCode.PERMISSION
    code = "PERMISSION_DENIED"
