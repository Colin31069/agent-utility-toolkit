from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from autk import __version__


class Artifact(BaseModel):
    path: str
    kind: str
    mime_type: str | None = None


class Metrics(BaseModel):
    duration_ms: int
    bytes_in: int | None = None
    tokens_estimated: int | None = None


class SuccessEnvelope(BaseModel):
    ok: bool = True
    command: str
    version: str = __version__
    input: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)
    artifacts: list[Artifact] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    metrics: Metrics
    data: dict[str, Any] = Field(default_factory=dict)


class ErrorPayload(BaseModel):
    code: str
    message: str
    hint: str | None = None


class ErrorEnvelope(BaseModel):
    ok: bool = False
    command: str
    error: ErrorPayload
    warnings: list[str] = Field(default_factory=list)
    partial_artifacts: list[Artifact] = Field(default_factory=list)


class CommandResult(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    command: str
    input: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)
    artifacts: list[Artifact] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    metrics: Metrics
    data: dict[str, Any] = Field(default_factory=dict)
