from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from autk.cli import app
from autk.core.errors import DependencyMissingError

runner = CliRunner()


def parse_stdout(result) -> dict:
    return json.loads(result.stdout)


@pytest.mark.parametrize(
    "args",
    [
        ["--help"],
        ["doctor", "--help"],
        ["inspect", "--help"],
        ["read", "--help"],
        ["convert", "--help"],
        ["ocr", "pdf", "--help"],
        ["encoding", "detect", "--help"],
        ["encoding", "fix", "--help"],
        ["pack", "create", "--help"],
    ],
)
def test_help_commands(args: list[str]) -> None:
    result = runner.invoke(app, args)
    assert result.exit_code == 0
    assert "Usage" in result.stdout


def test_doctor_json_is_parseable() -> None:
    result = runner.invoke(app, ["doctor", "--json"])
    assert result.exit_code == 0
    payload = parse_stdout(result)
    assert payload["ok"] is True
    assert payload["command"] == "autk doctor"
    assert "python" in payload["data"]["checks"]


def test_inspect_text_json(tmp_path: Path) -> None:
    path = tmp_path / "notes.txt"
    path.write_text("hello\n", encoding="utf-8")

    result = runner.invoke(app, ["inspect", str(path), "--json"])

    assert result.exit_code == 0
    payload = parse_stdout(result)
    assert payload["ok"] is True
    assert payload["data"]["kind"] == "text"
    assert payload["data"]["bytes"] > 0


def test_read_large_file_returns_manifest_without_chunk(tmp_path: Path) -> None:
    path = tmp_path / "big.log"
    path.write_text(
        "\n".join(f"line {index} " + "x" * 80 for index in range(200)), encoding="utf-8"
    )

    result = runner.invoke(app, ["read", str(path), "--token-budget", "100", "--json"])

    assert result.exit_code == 0
    payload = parse_stdout(result)
    assert payload["ok"] is True
    assert "content" not in payload["data"]
    assert payload["data"]["total_chunks"] > 1
    assert payload["warnings"]


def test_read_specific_chunk(tmp_path: Path) -> None:
    path = tmp_path / "big.log"
    path.write_text("\n".join(f"line {index}" for index in range(50)), encoding="utf-8")

    result = runner.invoke(
        app,
        ["read", str(path), "--token-budget", "20", "--chunk", "1", "--json"],
    )

    assert result.exit_code == 0
    payload = parse_stdout(result)
    assert payload["data"]["chunk"] == 1
    assert "content" in payload["data"]


def test_encoding_detect_and_fix_big5(tmp_path: Path) -> None:
    source = tmp_path / "big5.txt"
    fixed = tmp_path / "fixed.txt"
    source.write_bytes("繁體中文測試".encode("big5"))

    detect_result = runner.invoke(app, ["encoding", "detect", str(source), "--json"])
    assert detect_result.exit_code == 0
    assert parse_stdout(detect_result)["ok"] is True

    fix_result = runner.invoke(
        app,
        [
            "encoding",
            "fix",
            str(source),
            "--from",
            "big5",
            "--output",
            str(fixed),
            "--json",
        ],
    )
    assert fix_result.exit_code == 0
    assert fixed.read_text(encoding="utf-8") == "繁體中文測試"


def test_convert_text_to_txt(tmp_path: Path) -> None:
    source = tmp_path / "source.md"
    output = tmp_path / "out.txt"
    source.write_text("# Title\n", encoding="utf-8")

    result = runner.invoke(
        app,
        ["convert", str(source), "--to", "txt", "--output", str(output), "--json"],
    )

    assert result.exit_code == 0
    assert output.read_text(encoding="utf-8") == "# Title\n"
    assert parse_stdout(result)["artifacts"][0]["path"] == str(output)


def test_missing_dependency_error_is_json(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    source = tmp_path / "source.docx"
    output = tmp_path / "out.pdf"
    source.write_bytes(b"placeholder")

    def missing(*_args, **_kwargs):
        raise DependencyMissingError(
            "soffice executable was not found.", hint="Install LibreOffice."
        )

    monkeypatch.setattr("autk.integrations.libreoffice.convert", missing)

    result = runner.invoke(
        app,
        ["convert", str(source), "--to", "pdf", "--output", str(output), "--json"],
    )

    assert result.exit_code == 3
    payload = parse_stdout(result)
    assert payload["ok"] is False
    assert payload["error"]["code"] == "DEPENDENCY_MISSING"


def test_pack_create(tmp_path: Path) -> None:
    root = tmp_path / "docs"
    root.mkdir()
    (root / "a.md").write_text("alpha\n", encoding="utf-8")
    (root / "b.bin").write_bytes(b"\x00\x01")
    output = tmp_path / "pack.json"

    result = runner.invoke(
        app,
        ["pack", "create", str(root), "--output", str(output), "--json"],
    )

    assert result.exit_code == 0
    payload = parse_stdout(result)
    assert payload["ok"] is True
    assert output.exists()
    pack = json.loads(output.read_text(encoding="utf-8"))
    assert len(pack["files"]) == 1
    assert payload["warnings"]
