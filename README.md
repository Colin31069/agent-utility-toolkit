# Agent Utility Toolkit

Agent Utility Toolkit (`autk`) is an agent-first CLI for local document and
context handling. It helps coding agents inspect files, read large text or PDFs
in bounded chunks, repair text encodings, create context packs, and call external
document tools with predictable JSON output.

It is not an agent framework, RAG platform, or cloud API wrapper. The public
interface is a scriptable CLI; the Python package is the reusable internal layer.

## Quickstart

```bash
uv run autk --help
uv run autk doctor --json
uv run autk inspect report.pdf --json
uv run autk read notes.md --chunk 1 --json
```

Install as a tool:

```bash
uv tool install agent-utility-toolkit
autk doctor --json
```

## P0 Commands

| Command | Purpose |
| --- | --- |
| `autk doctor --json` | Check Python and optional external binaries. |
| `autk inspect PATH --json` | Detect type, size, PDF pages/text layer, or text encoding. |
| `autk read PATH --chunk N --json` | Read text/PDF content with token-aware chunking. |
| `autk convert PATH --to pdf\|md\|txt\|html --output OUT --json` | Convert using pure Python paths or external tools. |
| `autk ocr pdf PATH --lang eng --output OUT --sidecar OUT.txt --json` | Create searchable PDFs through OCRmyPDF/Tesseract. |
| `autk encoding detect PATH --json` | Detect likely text encoding. |
| `autk encoding fix PATH --to utf-8 --output OUT --json` | Rewrite text safely without overwriting by default. |
| `autk pack create PATH --token-budget 12000 --output pack.json --json` | Build a context-pack manifest for agents. |

## External Dependencies

Core features use permissive Python dependencies. Optional conversions and OCR
wrap external binaries rather than reimplementing them.

| Tool | Used for | Required for core install |
| --- | --- | --- |
| LibreOffice `soffice` | Office to PDF conversion | No |
| OCRmyPDF | PDF OCR pipeline | No |
| Tesseract | OCR engine and language packs | No |
| Pandoc | Broad markup/document conversion | No |
| rtk | Token-optimized terminal output | No |

Run `autk doctor --json` for platform-specific availability and hints.

## JSON Contract

Successful commands write a JSON envelope when `--json` is passed:

```json
{
  "ok": true,
  "command": "autk inspect",
  "version": "0.1.0",
  "input": {"path": "report.pdf"},
  "output": {"format": "json"},
  "artifacts": [],
  "warnings": [],
  "metrics": {"duration_ms": 12, "bytes_in": 1200},
  "data": {}
}
```

Errors use:

```json
{
  "ok": false,
  "command": "autk convert",
  "error": {
    "code": "DEPENDENCY_MISSING",
    "message": "soffice executable was not found.",
    "hint": "Install LibreOffice, or use the Docker image for Office conversion."
  },
  "warnings": [],
  "partial_artifacts": []
}
```

## Development

```bash
uv sync --extra dev
uv run ruff check
uv run ruff format --check
uv run pytest
```

The MVP is intentionally conservative: generated artifacts require `--output`,
existing files require `--overwrite`, and large reads return chunk manifests
instead of dumping full content.
