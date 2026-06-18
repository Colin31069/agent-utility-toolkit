from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Annotated, TypeVar

import typer

from autk import __version__
from autk.core.config import load_settings
from autk.core.errors import AutkError, ExitCode
from autk.core.jsonio import emit_error, emit_success
from autk.modules import convert as convert_module
from autk.modules import doctor as doctor_module
from autk.modules import encoding as encoding_module
from autk.modules import inspect as inspect_module
from autk.modules import ocr as ocr_module
from autk.modules import pack as pack_module
from autk.modules import read as read_module

T = TypeVar("T")

app = typer.Typer(no_args_is_help=True, help="Agent-first document and context utility toolkit.")
encoding_app = typer.Typer(no_args_is_help=True, help="Detect and repair text encodings.")
ocr_app = typer.Typer(no_args_is_help=True, help="OCR workflows.")
pack_app = typer.Typer(no_args_is_help=True, help="Build token-aware context packs.")


def _run(command: str, json_output: bool, func: Callable[[], T]) -> None:
    try:
        result = func()
    except AutkError as exc:
        emit_error(command, exc, json_output)
        raise typer.Exit(int(exc.exit_code)) from exc
    except PermissionError as exc:
        error = AutkError(str(exc))
        error.exit_code = ExitCode.PERMISSION
        error.code = "PERMISSION_DENIED"
        emit_error(command, error, json_output)
        raise typer.Exit(int(ExitCode.PERMISSION)) from exc
    except Exception as exc:
        error = AutkError(str(exc), hint="Run autk doctor --json and retry with a smaller input.")
        emit_error(command, error, json_output)
        raise typer.Exit(int(ExitCode.INTERNAL)) from exc
    emit_success(result, json_output)


@app.callback()
def callback(
    version: Annotated[bool, typer.Option("--version", help="Show version and exit.")] = False,
) -> None:
    if version:
        typer.echo(__version__)
        raise typer.Exit()


@app.command()
def doctor(
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON envelope.")] = False,
) -> None:
    """Check Python, optional external binaries, and agent-oriented helper tools."""
    _run("autk doctor", json_output, lambda: doctor_module.run())


@app.command(name="inspect")
def inspect_cmd(
    path: Annotated[Path, typer.Argument(exists=False, help="File to inspect.")],
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON envelope.")] = False,
) -> None:
    """Detect file type, size, encoding, PDF pages, and text layer information."""
    _run("autk inspect", json_output, lambda: inspect_module.run(path))


@app.command(name="read")
def read_cmd(
    path: Annotated[Path, typer.Argument(exists=False, help="File to read.")],
    pages: Annotated[
        str | None, typer.Option("--pages", help="PDF page range, for example 1-3,5.")
    ] = None,
    chunk: Annotated[
        int | None, typer.Option("--chunk", help="1-based chunk number to return.")
    ] = None,
    max_lines: Annotated[
        int | None, typer.Option("--max-lines", help="Maximum lines to return.")
    ] = None,
    fmt: Annotated[str, typer.Option("--format", help="Requested content format.")] = "text",
    token_budget: Annotated[
        int | None, typer.Option("--token-budget", help="Chunk token budget.")
    ] = None,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON envelope.")] = False,
) -> None:
    """Read text or PDF content without dumping huge files by default."""
    settings = load_settings()
    budget = token_budget or settings.token_budget
    _run(
        "autk read",
        json_output,
        lambda: read_module.run(path, pages, chunk, max_lines, budget, fmt),
    )


@app.command(name="convert")
def convert_cmd(
    path: Annotated[Path, typer.Argument(exists=False, help="Input file.")],
    to_format: Annotated[str, typer.Option("--to", help="Target format: pdf, md, txt, html.")],
    output: Annotated[Path, typer.Option("--output", "-o", help="Output artifact path.")],
    overwrite: Annotated[bool, typer.Option("--overwrite", help="Allow replacing output.")] = False,
    timeout: Annotated[
        int, typer.Option("--timeout", help="External command timeout in seconds.")
    ] = 120,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON envelope.")] = False,
) -> None:
    """Convert files using pure Python when possible, otherwise external tools."""
    _run(
        "autk convert",
        json_output,
        lambda: convert_module.run(path, output, to_format, overwrite, timeout),
    )


@ocr_app.command(name="pdf")
def ocr_pdf_cmd(
    path: Annotated[Path, typer.Argument(exists=False, help="Input PDF.")],
    output: Annotated[Path, typer.Option("--output", "-o", help="Searchable PDF output path.")],
    lang: Annotated[str, typer.Option("--lang", help="Tesseract language expression.")] = "eng",
    sidecar: Annotated[
        Path | None, typer.Option("--sidecar", help="Optional sidecar text path.")
    ] = None,
    force: Annotated[
        bool, typer.Option("--force", help="Force OCR even when text exists.")
    ] = False,
    overwrite: Annotated[
        bool, typer.Option("--overwrite", help="Allow replacing outputs.")
    ] = False,
    timeout: Annotated[
        int, typer.Option("--timeout", help="External command timeout in seconds.")
    ] = 120,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON envelope.")] = False,
) -> None:
    """Create a searchable PDF and optional sidecar text."""
    _run(
        "autk ocr pdf",
        json_output,
        lambda: ocr_module.pdf(path, output, lang, sidecar, force, overwrite, timeout),
    )


@encoding_app.command(name="detect")
def encoding_detect_cmd(
    path: Annotated[Path, typer.Argument(exists=False, help="Input text file.")],
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON envelope.")] = False,
) -> None:
    """Detect likely text encoding."""
    _run("autk encoding detect", json_output, lambda: encoding_module.detect(path))


@encoding_app.command(name="fix")
def encoding_fix_cmd(
    path: Annotated[Path, typer.Argument(exists=False, help="Input text file.")],
    output: Annotated[Path, typer.Option("--output", "-o", help="Output text path.")],
    to_encoding: Annotated[str, typer.Option("--to", help="Target encoding.")] = "utf-8",
    from_encoding: Annotated[
        str | None, typer.Option("--from", help="Override source encoding.")
    ] = None,
    overwrite: Annotated[bool, typer.Option("--overwrite", help="Allow replacing output.")] = False,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON envelope.")] = False,
) -> None:
    """Rewrite text into a target encoding, defaulting to UTF-8."""
    _run(
        "autk encoding fix",
        json_output,
        lambda: encoding_module.fix(path, output, to_encoding, from_encoding, overwrite),
    )


@pack_app.command(name="create")
def pack_create_cmd(
    path: Annotated[Path, typer.Argument(exists=False, help="File or directory to pack.")],
    output: Annotated[Path, typer.Option("--output", "-o", help="Context pack JSON path.")],
    token_budget: Annotated[
        int, typer.Option("--token-budget", help="Per-chunk token budget.")
    ] = 12_000,
    overwrite: Annotated[bool, typer.Option("--overwrite", help="Allow replacing output.")] = False,
    json_output: Annotated[bool, typer.Option("--json", help="Emit JSON envelope.")] = False,
) -> None:
    """Create a token-aware context pack manifest."""
    _run(
        "autk pack create",
        json_output,
        lambda: pack_module.create(path, output, token_budget, overwrite),
    )


app.add_typer(ocr_app, name="ocr")
app.add_typer(encoding_app, name="encoding")
app.add_typer(pack_app, name="pack")


def main() -> None:
    app()


if __name__ == "__main__":
    main()
