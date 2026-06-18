from __future__ import annotations

import math


def estimate_tokens(text: str) -> int:
    """Cheap mixed-language token estimate that avoids model-specific dependencies."""
    if not text:
        return 0
    ascii_chars = sum(1 for char in text if ord(char) < 128)
    non_ascii_chars = len(text) - ascii_chars
    return max(1, math.ceil(ascii_chars / 4) + math.ceil(non_ascii_chars / 1.8))


def chunk_text(text: str, token_budget: int) -> list[str]:
    if token_budget <= 0:
        token_budget = 4000
    lines = text.splitlines(keepends=True)
    chunks: list[str] = []
    current: list[str] = []
    current_tokens = 0
    for line in lines:
        line_tokens = estimate_tokens(line)
        if current and current_tokens + line_tokens > token_budget:
            chunks.append("".join(current))
            current = []
            current_tokens = 0
        current.append(line)
        current_tokens += line_tokens
    if current:
        chunks.append("".join(current))
    return chunks or [""]
