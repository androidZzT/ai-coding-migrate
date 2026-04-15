"""Writer registry — maps tool names to writer classes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai_coding_bridge.writers.codex import CodexWriter
from ai_coding_bridge.writers.cursor import CursorWriter
from ai_coding_bridge.writers.gemini import GeminiWriter
from ai_coding_bridge.writers.qwen import QwenWriter
from ai_coding_bridge.writers.trae import TraeWriter

if TYPE_CHECKING:
    from ai_coding_bridge.writers.base import BaseWriter

WRITERS: dict[str, type[BaseWriter]] = {
    "codex": CodexWriter,
    "cursor": CursorWriter,
    "gemini": GeminiWriter,
    "qwen": QwenWriter,
    "trae": TraeWriter,
}


def get_writer(name: str) -> type[BaseWriter]:
    """Look up a writer by tool name. Raises KeyError if unknown."""
    try:
        return WRITERS[name]
    except KeyError:
        supported = ", ".join(sorted(WRITERS))
        raise KeyError(
            f"Unknown target tool '{name}'. Supported: {supported}"
        ) from None
