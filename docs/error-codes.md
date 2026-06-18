# Error Codes

| Exit | Code | Meaning |
| --- | --- | --- |
| 0 | success | Command completed. |
| 1 | `USAGE_ERROR` | Invalid flags, config, or overwrite policy. |
| 2 | `INPUT_ERROR`, `UNSUPPORTED_FORMAT` | Missing input or unsupported direct processing path. |
| 3 | `DEPENDENCY_MISSING` | Required external binary is missing. |
| 4 | `PROCESSING_FAILED` | Conversion, OCR, or extraction failed. |
| 5 | `TIMEOUT` | External process exceeded timeout. |
| 6 | partial only | Reserved for future partial-only results. |
| 7 | `PERMISSION_DENIED` | Filesystem permission failure. |
| 8 | `INTERNAL_ERROR` | Unexpected internal failure. |
