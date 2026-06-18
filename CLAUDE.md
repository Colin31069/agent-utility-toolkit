# Claude Code Instructions

- Start with `uv run autk doctor --json` during development, or `autk doctor --json` after install.
- Inspect before processing: `autk inspect PATH --json`.
- Avoid dumping large files. Use `autk read PATH --chunk N --json`.
- Use `--output` for all generated artifacts; use `--overwrite` only when intended.
- For Office/PDF/OCR failures, run `autk doctor --json` and check missing external binaries.
- Use `rtk` for compact terminal output when available; use `autk` for document processing.
