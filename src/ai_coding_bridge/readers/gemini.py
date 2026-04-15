"""Gemini CLI configuration reader.

Reads:
  - GEMINI.md                  -> IR.instructions
  - .gemini/agents/*.md        -> IR.agents (frontmatter + body)
  - .gemini/settings.json      -> IR.settings
"""

from __future__ import annotations

from pathlib import Path
from types import MappingProxyType
from typing import Any

from ai_coding_bridge.ir import AgentDef, ProjectConfig
from ai_coding_bridge.readers.base import BaseReader
from ai_coding_bridge.utils import parse_frontmatter, read_json, read_text


class GeminiReader(BaseReader):
    """Read Gemini CLI project configuration into IR."""

    @staticmethod
    def tool_name() -> str:
        return "gemini"

    def read(self) -> ProjectConfig:
        instructions = self._read_instructions()
        agents = self._read_agents()
        settings = self._read_settings()

        return ProjectConfig(
            instructions=instructions,
            agents=tuple(agents),
            settings=MappingProxyType(settings),
            metadata=MappingProxyType({"source_tool": "gemini"}),
        )

    def _read_instructions(self) -> str:
        return read_text(self.project_path / "GEMINI.md")

    def _read_agents(self) -> list[AgentDef]:
        agents_dir = self.project_path / ".gemini" / "agents"
        if not agents_dir.is_dir():
            return []

        result: list[AgentDef] = []
        for md_file in sorted(agents_dir.glob("*.md")):
            text = read_text(md_file)
            meta, body = parse_frontmatter(text)

            tools_raw = meta.get("tools", [])
            if isinstance(tools_raw, str):
                tools_raw = [t.strip() for t in tools_raw.split(",")]

            result.append(AgentDef(
                name=meta.get("name", md_file.stem),
                description=meta.get("description", ""),
                model=str(meta.get("model", "")),
                tools=tuple(tools_raw),
                instructions=body.strip(),
            ))
        return result

    def _read_settings(self) -> dict[str, Any]:
        return read_json(self.project_path / ".gemini" / "settings.json")
