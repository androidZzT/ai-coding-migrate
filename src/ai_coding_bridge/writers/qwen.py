"""Qwen Code configuration writer.

Writes:
  - QWEN.md                       <- IR.instructions
  - .qwen/skills/*/SKILL.md       <- IR.skills
  - .qwen/settings.json           <- IR.settings
"""

from __future__ import annotations

import json
from pathlib import Path

from ai_coding_bridge.ir import ProjectConfig, SkillDef
from ai_coding_bridge.utils import write_text
from ai_coding_bridge.writers.base import BaseWriter


class QwenWriter(BaseWriter):
    """Write IR config as Qwen Code format."""

    @staticmethod
    def tool_name() -> str:
        return "qwen"

    def write(self, config: ProjectConfig) -> list[str]:
        created: list[str] = []

        if config.instructions:
            path = self._write_instructions(config.instructions)
            created.append(str(path))

        for skill in config.skills:
            path = self._write_skill(skill)
            created.append(str(path))

        if dict(config.settings):
            path = self._write_settings(config)
            created.append(str(path))

        return created

    def preview(self, config: ProjectConfig) -> list[str]:
        paths: list[str] = []

        if config.instructions:
            paths.append(str(self.output_path / "QWEN.md"))

        for skill in config.skills:
            paths.append(
                str(self.output_path / ".qwen" / "skills" / skill.name / "SKILL.md")
            )

        if dict(config.settings):
            paths.append(str(self.output_path / ".qwen" / "settings.json"))

        return paths

    def _write_instructions(self, instructions: str) -> Path:
        path = self.output_path / "QWEN.md"
        write_text(path, instructions)
        return path

    def _write_skill(self, skill: SkillDef) -> Path:
        path = self.output_path / ".qwen" / "skills" / skill.name / "SKILL.md"
        lines = ["---"]
        lines.append(f"name: {skill.name}")
        if skill.description:
            lines.append(f"description: {skill.description}")
        lines.append("---")
        lines.append("")
        if skill.instructions:
            lines.append(skill.instructions)
        lines.append("")
        write_text(path, "\n".join(lines))
        return path

    def _write_settings(self, config: ProjectConfig) -> Path:
        path = self.output_path / ".qwen" / "settings.json"
        settings = dict(config.settings)
        write_text(
            path,
            json.dumps(settings, indent=2, ensure_ascii=False) + "\n",
        )
        return path
