# Office Conversion

Convert Office files to PDF with LibreOffice:

```bash
autk convert report.docx --to pdf --output out/report.pdf --json
```

Convert supported documents or markup to Markdown with Pandoc:

```bash
autk convert report.docx --to md --output out/report.md --json
```

Run `autk doctor --json` if conversion fails due to missing binaries.
