"""Claude Code configuration reader.

Reads:
  - CLAUDE.md              -> IR.instructions
  - .claude/agents/*.md    -> IR.agents  (frontmatter: name, description, model, tools + body)
  - .claude/skills/*/SKILL.md -> IR.skills (frontmatter + body)
  - .claude/settings.json  -> IR.settings + IR.hooks
"""

from __future__ import annotations

import re
from pathlib import Path
from types import MappingProxyType
from typing import Any

from ai_coding_bridge.ir import AgentDef, HookDef, ProjectConfig, SkillDef
from ai_coding_bridge.readers.base import BaseReader
from ai_coding_bridge.utils import parse_frontmatter, read_json, read_text


_CLAUDE_TEMPLATE_HEADER_RE = re.compile(
    r"\A(?:\ufeff)?#\s*CLAUDE\.md\s*\n+"
    r"This file provides guidance to Claude Code "
    r"\(claude\.ai/code\) when working with code in this repository\.\s*\n*"
)


class ClaudeReader(BaseReader):
    """Read Claude Code project configuration into IR."""

    @staticmethod
    def tool_name() -> str:
        return "claude"

    def read(self) -> ProjectConfig:
        instructions = self._read_instructions()
        agents = self._read_agents()
        skills = self._read_skills()
        settings_raw = self._read_settings()
        hooks = self._extract_hooks(settings_raw)
        settings = self._extract_settings(settings_raw)

        return ProjectConfig(
            instructions=instructions,
            agents=tuple(agents),
            skills=tuple(skills),
            settings=MappingProxyType(settings),
            hooks=tuple(hooks),
            metadata=MappingProxyType({"source_tool": "claude"}),
        )

    def _read_instructions(self) -> str:
        content = read_text(self.project_path / "CLAUDE.md")
        return _strip_template_header(content)

    def _read_agents(self) -> list[AgentDef]:
        agents_dir = self.project_path / ".claude" / "agents"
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

    def _read_skills(self) -> list[SkillDef]:
        skills_dir = self.project_path / ".claude" / "skills"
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

            scripts: list[str] = []
            refs_dir = skill_dir / "references"
            if refs_dir.is_dir():
                scripts = [
                    str(f.relative_to(skill_dir))
                    for f in sorted(refs_dir.iterdir())
                    if f.is_file()
                ]

            result.append(SkillDef(
                name=meta.get("name", skill_dir.name),
                description=meta.get("description", ""),
                instructions=body.strip(),
                scripts=tuple(scripts),
            ))
        return result

    def _read_settings(self) -> dict[str, Any]:
        return read_json(self.project_path / ".claude" / "settings.json")

    def _extract_hooks(self, settings: dict[str, Any]) -> list[HookDef]:
        hooks_raw = settings.get("hooks", {})
        result: list[HookDef] = []

        for event, entries in hooks_raw.items():
            if not isinstance(entries, list):
                continue
            for entry in entries:
                hook_list = entry.get("hooks", [])
                matcher = entry.get("matcher", "")
                for hook in hook_list:
                    if hook.get("type") == "command":
                        result.append(HookDef(
                            event=event,
                            command=hook["command"],
                            matcher=matcher,
                        ))

        return result

    def _extract_settings(self, settings: dict[str, Any]) -> dict[str, Any]:
        """Extract non-hook settings into IR settings dict."""
        return {
            k: v for k, v in settings.items()
            if k != "hooks"
        }


def _strip_template_header(content: str) -> str:
    """Remove Claude's default boilerplate header from CLAUDE.md."""
    cleaned = _CLAUDE_TEMPLATE_HEADER_RE.sub("", content, count=1)
    return cleaned.lstrip("\n")
