# JSON Schema

`autk` emits an envelope for command automation when `--json` is passed.

## Success

Fields:

- `ok`: always `true`.
- `command`: command identity, for example `autk read`.
- `version`: package version.
- `input`: normalized input options.
- `output`: output format or artifact destination.
- `artifacts`: generated files with path, kind, and optional MIME type.
- `warnings`: partial success or skipped items.
- `metrics`: timing, input bytes, and estimated tokens when available.
- `data`: command-specific payload.

## Error

Fields:

- `ok`: always `false`.
- `command`: command identity.
- `error.code`: stable error code.
- `error.message`: human-readable cause.
- `error.hint`: retry or installation hint when available.
- `warnings`: contextual warnings.
- `partial_artifacts`: artifacts that may still be useful.
