# Token Budgeting

`autk` uses a cheap mixed-language estimate when a model-specific tokenizer is
not installed. ASCII text is estimated at roughly four characters per token;
non-ASCII text uses a more conservative estimate.

Large reads return a manifest of chunks unless a specific `--chunk` is requested.
This keeps stdout useful for agents and prevents accidental context flooding.
