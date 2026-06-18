# External Dependencies

`autk` keeps core dependencies small and permissive. Heavy document processing is
delegated to external tools.

## LibreOffice

Used for Office-to-PDF conversion through `soffice --headless`. Each conversion
uses a temporary user profile to reduce profile-lock failures.

## OCRmyPDF and Tesseract

Used for searchable PDF creation. OCRmyPDF orchestrates PDF repair, image
processing, and Tesseract OCR. Language availability is reported by
`autk doctor --json`.

## Pandoc

Used for broad document and markup conversion when pure Python paths are not
available.

## rtk

Detected but not vendored. Use rtk for terminal output compression; use autk for
document inspection, conversion, OCR, encoding repair, and context packs.
