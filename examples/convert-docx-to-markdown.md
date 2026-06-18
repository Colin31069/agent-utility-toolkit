# Convert DOCX to Markdown

```bash
autk doctor --json
autk inspect input.docx --json
autk convert input.docx --to md --output out/input.md --json
autk read out/input.md --chunk 1 --json
```
