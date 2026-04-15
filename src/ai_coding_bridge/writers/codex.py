"""Codex CLI configuration writer.

Writes:
  - AGENTS.md                     <- IR.instructions
  - .codex/config.toml            <- IR.agents + IR.settings
  - .agents/skills/*/SKILL.md     <- IR.skills
  - .codex/hooks.json             <- IR.hooks
"""

from __future__ import annotations

import json
from pathlib import Path

from ai_coding_bridge.ir import AgentDef, HookDef, ProjectConfig, SkillDef
from ai_coding_bridge.utils import write_text
from ai_coding_bridge.writers.base import BaseWriter


class CodexWriter(BaseWriter):
    """Write IR config as Codex CLI format."""

    @staticmethod
    def tool_name() -> str:
        return "codex"

    def write(self, config: ProjectConfig) -> list[str]:
        created: list[str] = []

        if config.instructions:
            path = self._write_instructions(config.instructions)
            created.append(str(path))

        if config.agents or dict(config.settings):
            path = self._write_config_toml(config)
            created.append(str(path))

        for skill in config.skills:
            path = self._write_skill(skill)
            created.append(str(path))

        if config.hooks:
            path = self._write_hooks(config.hooks)
            created.append(str(path))

        return created

    def preview(self, config: ProjectConfig) -> list[str]:
        paths: list[str] = []

        if config.instructions:
            paths.append(str(self.output_path / "AGENTS.md"))

        if config.agents or dict(config.settings):
            paths.append(str(self.output_path / ".codex" / "config.toml"))

        for skill in config.skills:
            paths.append(
                str(self.output_path / ".agents" / "skills" / skill.name / "SKILL.md")
            )

        if config.hooks:
            paths.append(str(self.output_path / ".codex" / "hooks.json"))

        return paths

    def _write_instructions(self, instructions: str) -> Path:
        path = self.output_path / "AGENTS.md"
        write_text(path, instructions)
        return path

    def _write_config_toml(self, config: ProjectConfig) -> Path:
        path = self.output_path / ".codex" / "config.toml"
        lines: list[str] = []

        # Write top-level settings
        settings = dict(config.settings)
        if "model" in settings:
            lines.append(f'model = "{settings["model"]}"')
        if "permissions" in settings:
            perms = settings["permissions"]
            if isinstance(perms, dict) and "allow" in perms:
                lines.append("")
                lines.append("[permissions]")
                lines.append(
                    "allow = ["
                    + ", ".join(f'"{a}"' for a in perms["allow"])
                    + "]"
                )

        # Write agent sections
        for agent in config.agents:
            lines.append("")
            lines.append(f"[agents.{_toml_key(agent.name)}]")
            if agent.description:
                lines.append(f'description = "{_escape_toml(agent.description)}"')
            if agent.model:
                lines.append(f'model = "{agent.model}"')
            if agent.tools:
                lines.append(
                    "tools = ["
                    + ", ".join(f'"{t}"' for t in agent.tools)
                    + "]"
                )
            if agent.instructions:
                lines.append(
                    f'instructions = """\n{agent.instructions}\n"""'
                )

        lines.append("")
        write_text(path, "\n".join(lines))
        return path

    def _write_skill(self, skill: SkillDef) -> Path:
        path = self.output_path / ".agents" / "skills" / skill.name / "SKILL.md"
        content = _build_frontmatter(
            name=skill.name,
            description=skill.description,
        )
        content += skill.instructions
        write_text(path, content)
        return path

    def _write_hooks(self, hooks: tuple[HookDef, ...]) -> Path:
        path = self.output_path / ".codex" / "hooks.json"
        hooks_dict: dict[str, list[dict[str, str]]] = {}
        for hook in hooks:
            entry: dict[str, str] = {"command": hook.command}
            if hook.matcher:
                entry["matcher"] = hook.matcher
            hooks_dict.setdefault(hook.event, []).append(entry)

        write_text(
            path,
            json.dumps(hooks_dict, indent=2, ensure_ascii=False) + "\n",
        )
        return path


def _toml_key(name: str) -> str:
    """Convert a name to a valid TOML key (quote if needed)."""
    if all(c.isalnum() or c in "-_" for c in name):
        return name
    return f'"{name}"'


def _escape_toml(s: str) -> str:
    """Escape a string for use in a TOML double-quoted value."""
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _build_frontmatter(**fields: str) -> str:
    """Build a simple YAML frontmatter block."""
    lines = ["---"]
    for key, value in fields.items():
        if value:
            lines.append(f"{key}: {value}")
    lines.append("---\n\n")
    return "\n".join(lines)
