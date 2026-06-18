from __future__ import annotations

import json
import sys
from typing import Any

from autk.core.errors import AutkError
from autk.core.schemas import CommandResult, ErrorEnvelope, ErrorPayload, SuccessEnvelope


def dump_json(payload: Any) -> str:
    if hasattr(payload, "model_dump"):
        payload = payload.model_dump(exclude_none=True)
    return json.dumps(payload, ensure_ascii=False, indent=2)


def emit_success(result: CommandResult, as_json: bool) -> None:
    envelope = SuccessEnvelope(**result.model_dump())
    if as_json:
        print(dump_json(envelope))
    else:
        if result.data.get("content") is not None:
            print(result.data["content"])
        else:
            print(dump_json(envelope))


def emit_error(command: str, error: AutkError, as_json: bool) -> None:
    envelope = ErrorEnvelope(
        command=command,
        error=ErrorPayload(
            code=error.to_error_info().code,
            message=error.to_error_info().message,
            hint=error.to_error_info().hint,
        ),
    )
    if as_json:
        print(dump_json(envelope))
    else:
        print(f"{envelope.error.code}: {envelope.error.message}", file=sys.stderr)
        if envelope.error.hint:
            print(envelope.error.hint, file=sys.stderr)
