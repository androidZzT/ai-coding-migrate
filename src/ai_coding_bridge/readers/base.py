"""Abstract base class for all configuration readers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from ai_coding_bridge.ir import ProjectConfig


class BaseReader(ABC):
    """Read a project directory and produce a ProjectConfig IR."""

    def __init__(self, project_path: Path) -> None:
        self.project_path = project_path

    @abstractmethod
    def read(self) -> ProjectConfig:
        """Parse the tool-specific config files and return a ProjectConfig."""

    @staticmethod
    @abstractmethod
    def tool_name() -> str:
        """Return the canonical name for this tool (e.g. 'claude')."""
