"""Trae configuration reader (placeholder).

Trae support is planned but not yet implemented due to
insufficient format documentation.
"""

from __future__ import annotations

from ai_coding_bridge.ir import ProjectConfig
from ai_coding_bridge.readers.base import BaseReader


class TraeReader(BaseReader):
    """Placeholder reader for Trae."""

    @staticmethod
    def tool_name() -> str:
        return "trae"

    def read(self) -> ProjectConfig:
        raise NotImplementedError("Trae support coming soon")
