# CLI Reference

Use `autk <command> --help` for exact options.

```bash
autk doctor --json
autk inspect PATH --json
autk read PATH --pages 1-3 --chunk 1 --json
autk convert PATH --to md --output out.md --json
autk ocr pdf scan.pdf --lang eng --output searchable.pdf --sidecar scan.txt --json
autk encoding detect suspect.txt --json
autk encoding fix suspect.txt --to utf-8 --output fixed.txt --json
autk pack create docs --token-budget 12000 --output context-pack.json --json
```
