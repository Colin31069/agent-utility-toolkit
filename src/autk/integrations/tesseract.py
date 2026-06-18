from __future__ import annotations

from autk.core.subprocess import run_process
from autk.integrations.common import find_binary, first_version_line

HINT = "Install Tesseract OCR and the language data you need."


def detect() -> dict[str, object]:
    info = find_binary("tesseract", HINT)
    languages: list[str] = []
    version = None
    if info.available and info.executable is not None:
        version = first_version_line([info.executable, "--version"])
        langs = run_process([info.executable, "--list-langs"], timeout=20)
        if langs.returncode == 0:
            languages = [
                line.strip()
                for line in langs.stdout.splitlines()
                if line.strip() and not line.lower().startswith("list of available")
            ]
    return {
        "name": "tesseract",
        "executable": info.executable,
        "available": info.available,
        "version": version,
        "languages": languages,
        "hint": HINT,
    }
