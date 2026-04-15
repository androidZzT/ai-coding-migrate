"""Gemini CLI configuration writer.

Writes:
  - GEMINI.md                  <- IR.instructions
  - .gemini/agents/*.md        <- IR.agents (frontmatter + body)
  - .gemini/settings.json      <- IR.settings
"""

from __future__ import annotations

import json
from pathlib import Path

from ai_coding_bridge.ir import AgentDef, ProjectConfig
from ai_coding_bridge.utils import write_text
from ai_coding_bridge.writers.base import BaseWriter


class GeminiWriter(BaseWriter):
    """Write IR config as Gemini CLI format."""

    @staticmethod
    def tool_name() -> str:
        return "gemini"

    def write(self, config: ProjectConfig) -> list[str]:
        created: list[str] = []

        if config.instructions:
            path = self._write_instructions(config.instructions)
            created.append(str(path))

        for agent in config.agents:
            path = self._write_agent(agent)
            created.append(str(path))

        if dict(config.settings):
            path = self._write_settings(config)
            created.append(str(path))

        return created

    def preview(self, config: ProjectConfig) -> list[str]:
        paths: list[str] = []

        if config.instructions:
            paths.append(str(self.output_path / "GEMINI.md"))

        for agent in config.agents:
            paths.append(
                str(self.output_path / ".gemini" / "agents" / f"{agent.name}.md")
            )

        if dict(config.settings):
            paths.append(
                str(self.output_path / ".gemini" / "settings.json")
            )

        return paths

    def _write_instructions(self, instructions: str) -> Path:
        path = self.output_path / "GEMINI.md"
        write_text(path, instructions)
        return path

    def _write_agent(self, agent: AgentDef) -> Path:
        path = self.output_path / ".gemini" / "agents" / f"{agent.name}.md"
        lines = ["---"]
        lines.append(f"name: {agent.name}")
        if agent.description:
            lines.append(f"description: {agent.description}")
        if agent.model:
            lines.append(f"model: {agent.model}")
        if agent.tools:
            tools_str = json.dumps(list(agent.tools))
            lines.append(f"tools: {tools_str}")
        lines.append("---")
        lines.append("")
        if agent.instructions:
            lines.append(agent.instructions)
        lines.append("")

        write_text(path, "\n".join(lines))
        return path

    def _write_settings(self, config: ProjectConfig) -> Path:
        path = self.output_path / ".gemini" / "settings.json"
        settings = dict(config.settings)
        write_text(
            path,
            json.dumps(settings, indent=2, ensure_ascii=False) + "\n",
        )
        return path
