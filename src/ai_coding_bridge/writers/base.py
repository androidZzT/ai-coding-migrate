"""Abstract base class for all configuration writers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from ai_coding_bridge.ir import ProjectConfig


class BaseWriter(ABC):
    """Write a ProjectConfig IR to a target project directory."""

    def __init__(self, output_path: Path) -> None:
        self.output_path = output_path

    @abstractmethod
    def write(self, config: ProjectConfig) -> list[str]:
        """Write the config to disk. Returns list of created file paths."""

    @abstractmethod
    def preview(self, config: ProjectConfig) -> list[str]:
        """Dry-run: return list of file paths that would be created."""

    @staticmethod
    @abstractmethod
    def tool_name() -> str:
        """Return the canonical name for this tool (e.g. 'codex')."""
