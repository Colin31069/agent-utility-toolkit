# Architecture

`autk` has three layers:

1. CLI commands in `src/autk/cli.py`.
2. Built-in modules in `src/autk/modules`.
3. External binary wrappers in `src/autk/integrations`.

All external commands are invoked with argument lists, never shell-interpolated
strings. Command modules return `CommandResult`; the CLI wraps it in a JSON
success envelope or maps `AutkError` to an error envelope.

The MVP registry in `src/autk/plugins` describes built-in modules only. Python
entry point plugins are reserved for a later release.
