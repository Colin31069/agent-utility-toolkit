from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Settings:
    default_output: str = "text"
    token_budget: int = 6000
    max_bytes: int = 5_000_000
    max_pages: int = 25
    ocr_languages: str = "eng"
    allow_network: bool = False
    cache_dir: Path | None = None


def load_settings() -> Settings:
    cache_dir = os.environ.get("AUTK_CACHE_DIR")
    token_budget = int(os.environ.get("AUTK_TOKEN_BUDGET", "6000"))
    return Settings(
        default_output=os.environ.get("AUTK_OUTPUT", "text"),
        token_budget=token_budget,
        max_bytes=int(os.environ.get("AUTK_MAX_BYTES", "5000000")),
        max_pages=int(os.environ.get("AUTK_MAX_PAGES", "25")),
        ocr_languages=os.environ.get("AUTK_OCR_LANGUAGES", "eng"),
        allow_network=os.environ.get("AUTK_ALLOW_NETWORK", "false").lower() == "true",
        cache_dir=Path(cache_dir) if cache_dir else None,
    )
