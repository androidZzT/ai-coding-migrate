"""Qwen Code configuration reader.

Reads:
  - QWEN.md                    -> IR.instructions
  - .qwen/skills/*/SKILL.md    -> IR.skills
  - .qwen/settings.json        -> IR.settings
"""

from __future__ import annotations

from pathlib import Path
from types import MappingProxyType
from typing import Any

from ai_coding_bridge.ir import ProjectConfig, SkillDef
from ai_coding_bridge.readers.base import BaseReader
from ai_coding_bridge.utils import parse_frontmatter, read_json, read_text


class QwenReader(BaseReader):
    """Read Qwen Code project configuration into IR."""

    @staticmethod
    def tool_name() -> str:
        return "qwen"

    def read(self) -> ProjectConfig:
        instructions = self._read_instructions()
        skills = self._read_skills()
        settings = self._read_settings()

        return ProjectConfig(
            instructions=instructions,
            skills=tuple(skills),
            settings=MappingProxyType(settings),
            metadata=MappingProxyType({"source_tool": "qwen"}),
        )

    def _read_instructions(self) -> str:
        return read_text(self.project_path / "QWEN.md")

    def _read_skills(self) -> list[SkillDef]:
        skills_dir = self.project_path / ".qwen" / "skills"
        if not skills_dir.is_dir():
            return []

        result: list[SkillDef] = []
        for skill_dir in sorted(skills_dir.iterdir()):
            if not skill_dir.is_dir():
                continue
            skill_file = skill_dir / "SKILL.md"
            if not skill_file.exists():
                continue

            text = read_text(skill_file)
            meta, body = parse_frontmatter(text)
            result.append(SkillDef(
                name=meta.get("name", skill_dir.name),
                description=meta.get("description", ""),
                instructions=body.strip(),
            ))
        return result

    def _read_settings(self) -> dict[str, Any]:
        return read_json(self.project_path / ".qwen" / "settings.json")
