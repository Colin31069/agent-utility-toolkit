# Agent Instructions

Use this repo as a local document and output handling toolkit for coding agents.

## First Step

Run:

```bash
autk doctor --json
```

If `autk` is not installed yet during local development, use:

```bash
uv run autk doctor --json
```

## File Handling Decision Tree

1. Inspect first:

   ```bash
   autk inspect PATH --json
   ```

2. If the file is a scanned PDF, OCR it:

   ```bash
   autk ocr pdf scan.pdf --lang eng+chi_tra --output out/searchable.pdf --sidecar out/scan.txt --json
   ```

3. If the file is Office or markup, convert it:

   ```bash
   autk convert input.docx --to md --output out/input.md --json
   ```

4. Read bounded content:

   ```bash
   autk read out/input.md --chunk 1 --json
   ```

5. For large directories, create a context pack:

   ```bash
   autk pack create ./docs --token-budget 12000 --output context-pack.json --json
   ```

## Rules

- Do not `cat` large files. Use `autk read --chunk` or `autk pack create`.
- Do not overwrite original files. Always pass `--output`; add `--overwrite` only when intentional.
- Prefer `--json` for agent automation.
- Parse stdout as JSON. Treat stderr as human diagnostics.
- If OCR, LibreOffice, Pandoc, or Tesseract fails, rerun `autk doctor --json`.
- When `rtk` is available, prefer `rtk read`, `rtk pipe`, and `rtk git` for terminal-output compression. Use `autk` for document/file processing.
