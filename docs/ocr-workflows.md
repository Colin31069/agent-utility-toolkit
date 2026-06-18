# OCR Workflows

Inspect first:

```bash
autk inspect scan.pdf --json
```

If the PDF has no text layer:

```bash
autk ocr pdf scan.pdf --lang eng+chi_tra --output out/searchable.pdf --sidecar out/scan.txt --json
```

If the PDF already has text, `autk ocr pdf` copies the file and creates the
optional sidecar unless `--force` is passed.
