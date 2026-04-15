"""Conversion orchestrator: Reader -> IR -> Writer."""

from __future__ import annotations

from pathlib import Path

from ai_coding_bridge.ir import ProjectConfig
from ai_coding_bridge.readers import get_reader
from ai_coding_bridge.writers import get_writer


class Converter:
    """Coordinate reading from source tool and writing to target tool."""

    def __init__(
        self,
        source: str,
        target: str,
        project_path: Path,
        output_path: Path | None = None,
    ) -> None:
        self.source = source
        self.target = target
        self.project_path = project_path
        self.output_path = output_path or project_path

    def read(self) -> ProjectConfig:
        """Read the source configuration into IR."""
        reader_cls = get_reader(self.source)
        reader = reader_cls(self.project_path)
        return reader.read()

    def convert(self) -> list[str]:
        """Full conversion: read source, write target. Returns created files."""
        config = self.read()
        writer_cls = get_writer(self.target)
        writer = writer_cls(self.output_path)
        return writer.write(config)

    def dry_run(self) -> list[str]:
        """Preview: read source, return files that would be created."""
        config = self.read()
        writer_cls = get_writer(self.target)
        writer = writer_cls(self.output_path)
        return writer.preview(config)
