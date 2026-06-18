from __future__ import annotations

from autk.plugins.api import PluginSpec

BUILTIN_PLUGINS: tuple[PluginSpec, ...] = (
    PluginSpec(
        name="doctor",
        commands=("doctor",),
        dependencies=("python", "soffice", "ocrmypdf", "tesseract", "pandoc", "rtk"),
        output_types=("json",),
    ),
    PluginSpec(
        name="inspect", commands=("inspect",), input_types=("file",), output_types=("json",)
    ),
    PluginSpec(
        name="read", commands=("read",), input_types=("text", "pdf"), output_types=("text", "json")
    ),
    PluginSpec(
        name="convert", commands=("convert",), input_types=("document",), output_types=("artifact",)
    ),
    PluginSpec(
        name="ocr", commands=("ocr pdf",), input_types=("pdf",), output_types=("pdf", "text")
    ),
    PluginSpec(
        name="encoding", commands=("encoding detect", "encoding fix"), input_types=("text",)
    ),
    PluginSpec(
        name="pack",
        commands=("pack create",),
        input_types=("file", "directory"),
        output_types=("json",),
    ),
)


def list_plugins() -> tuple[PluginSpec, ...]:
    return BUILTIN_PLUGINS
