"""Trae configuration writer (placeholder).

Trae support is planned but not yet implemented due to
insufficient format documentation.
"""

from __future__ import annotations

from ai_coding_bridge.ir import ProjectConfig
from ai_coding_bridge.writers.base import BaseWriter


class TraeWriter(BaseWriter):
    """Placeholder writer for Trae."""

    @staticmethod
    def tool_name() -> str:
        return "trae"

    def write(self, config: ProjectConfig) -> list[str]:
        raise NotImplementedError("Trae support coming soon")

    def preview(self, config: ProjectConfig) -> list[str]:
        raise NotImplementedError("Trae support coming soon")
