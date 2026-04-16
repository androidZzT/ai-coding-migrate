"""Conversion orchestrator: Reader -> IR -> Writer."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from ai_coding_bridge.ir import ProjectConfig
from ai_coding_bridge.memory import build_claude_memory_appendix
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
        include_claude_memory: bool = False,
        claude_home: Path | None = None,
    ) -> None:
        self.source = source
        self.target = target
        self.project_path = project_path
        self.output_path = output_path or project_path
        self.include_claude_memory = include_claude_memory
        self.claude_home = claude_home

    def read(self) -> ProjectConfig:
        """Read the source configuration into IR."""
        reader_cls = get_reader(self.source)
        reader = reader_cls(self.project_path)
        config = reader.read()
        if self.include_claude_memory and self.source == "claude":
            config = _merge_claude_memory(
                config=config,
                project_path=self.project_path,
                claude_home=self.claude_home,
            )
        return config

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


def _merge_claude_memory(
    *,
    config: ProjectConfig,
    project_path: Path,
    claude_home: Path | None,
) -> ProjectConfig:
    appendix = build_claude_memory_appendix(
        project_path=project_path,
        claude_home=claude_home,
    )
    if not appendix:
        return config

    merged = config.instructions.strip()
    if merged:
        merged = f"{merged}\n\n{appendix}".rstrip() + "\n"
    else:
        merged = appendix

    return replace(config, instructions=merged)
