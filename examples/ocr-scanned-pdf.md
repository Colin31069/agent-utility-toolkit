# OCR a Scanned PDF

```bash
autk inspect scan.pdf --json
autk ocr pdf scan.pdf --lang eng+chi_tra --output out/searchable.pdf --sidecar out/scan.txt --json
autk read out/searchable.pdf --pages 1-2 --json
```
