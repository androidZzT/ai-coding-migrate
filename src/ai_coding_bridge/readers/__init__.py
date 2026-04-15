"""Reader registry — maps tool names to reader classes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai_coding_bridge.readers.claude import ClaudeReader
from ai_coding_bridge.readers.codex import CodexReader
from ai_coding_bridge.readers.cursor import CursorReader
from ai_coding_bridge.readers.gemini import GeminiReader
from ai_coding_bridge.readers.qwen import QwenReader
from ai_coding_bridge.readers.trae import TraeReader

if TYPE_CHECKING:
    from ai_coding_bridge.readers.base import BaseReader

READERS: dict[str, type[BaseReader]] = {
    "claude": ClaudeReader,
    "codex": CodexReader,
    "cursor": CursorReader,
    "gemini": GeminiReader,
    "qwen": QwenReader,
    "trae": TraeReader,
}


def get_reader(name: str) -> type[BaseReader]:
    """Look up a reader by tool name. Raises KeyError if unknown."""
    try:
        return READERS[name]
    except KeyError:
        supported = ", ".join(sorted(READERS))
        raise KeyError(
            f"Unknown source tool '{name}'. Supported: {supported}"
        ) from None
