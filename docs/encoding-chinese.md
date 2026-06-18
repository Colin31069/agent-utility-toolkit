# Chinese Encoding

Use `autk encoding detect` before rewriting legacy text:

```bash
autk encoding detect suspect.csv --json
autk encoding fix suspect.csv --from big5 --to utf-8 --output fixed.csv --json
```

When detection confidence is low, `autk encoding fix` requires `--from` so the
agent does not silently corrupt text.
