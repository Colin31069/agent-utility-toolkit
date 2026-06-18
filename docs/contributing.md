# Contributing

Development commands:

```bash
uv sync --extra dev
uv run ruff check
uv run ruff format --check
uv run pytest
```

Keep the core package permissive-license friendly. Add heavy or restrictive
libraries as optional extras, and prefer external CLI wrappers for system tools.
