"""Codex CLI configuration reader.

Reads:
  - AGENTS.md                  -> IR.instructions
  - .codex/config.toml         -> IR.agents + IR.settings
  - .agents/skills/*/SKILL.md  -> IR.skills
  - .codex/hooks.json          -> IR.hooks
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import MappingProxyType
from typing import Any

from ai_coding_bridge.ir import AgentDef, HookDef, ProjectConfig, SkillDef
from ai_coding_bridge.readers.base import BaseReader
from ai_coding_bridge.utils import parse_frontmatter, read_json, read_text

if sys.version_info >= (3, 11):
    import tomllib
else:
    try:
        import tomllib  # type: ignore[import-not-found]
    except ImportError:
        import tomli as tomllib  # type: ignore[no-redef,import-not-found]


class CodexReader(BaseReader):
    """Read Codex CLI project configuration into IR."""

    @staticmethod
    def tool_name() -> str:
        return "codex"

    def read(self) -> ProjectConfig:
        instructions = self._read_instructions()
        toml_data = self._read_config_toml()
        agents = self._extract_agents(toml_data)
        settings = self._extract_settings(toml_data)
        skills = self._read_skills()
        hooks = self._read_hooks()

        return ProjectConfig(
            instructions=instructions,
            agents=tuple(agents),
            skills=tuple(skills),
            settings=MappingProxyType(settings),
            hooks=tuple(hooks),
            metadata=MappingProxyType({"source_tool": "codex"}),
        )

    def _read_instructions(self) -> str:
        return read_text(self.project_path / "AGENTS.md")

    def _read_config_toml(self) -> dict[str, Any]:
        path = self.project_path / ".codex" / "config.toml"
        try:
            with open(path, "rb") as f:
                return tomllib.load(f)
        except FileNotFoundError:
            return {}

    def _extract_agents(self, toml_data: dict[str, Any]) -> list[AgentDef]:
        agents_section = toml_data.get("agents", {})
        result: list[AgentDef] = []
        for name, data in agents_section.items():
            if not isinstance(data, dict):
                continue
            tools_raw = data.get("tools", [])
            result.append(AgentDef(
                name=name,
                description=data.get("description", ""),
                model=str(data.get("model", "")),
                tools=tuple(tools_raw),
                instructions=data.get("instructions", "").strip(),
            ))
        return result

    def _extract_settings(self, toml_data: dict[str, Any]) -> dict[str, Any]:
        """Extract non-agent settings."""
        return {
            k: v for k, v in toml_data.items()
            if k != "agents"
        }

    def _read_skills(self) -> list[SkillDef]:
        skills_dir = self.project_path / ".agents" / "skills"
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

    def _read_hooks(self) -> list[HookDef]:
        hooks_data = read_json(self.project_path / ".codex" / "hooks.json")
        result: list[HookDef] = []
        for event, entries in hooks_data.items():
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if "command" in entry:
                    result.append(HookDef(
                        event=event,
                        command=entry["command"],
                        matcher=entry.get("matcher", ""),
                    ))
        return result
