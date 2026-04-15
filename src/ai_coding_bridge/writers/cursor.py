"""Cursor configuration writer.

Writes:
  - .cursor/rules/project.mdc     <- IR.instructions (as project-level rule)
  - .cursor/rules/<name>.mdc      <- IR.agents (downgraded to rules)
  - .cursor/rules/<name>.mdc      <- IR.skills (downgraded to rules)
  - .cursor/rules/<name>.mdc      <- IR.rules (direct mapping)

Cursor has no agents/skills concept, so agents and skills are
converted to .mdc rule files with appropriate frontmatter.
"""

from __future__ import annotations

from pathlib import Path

from ai_coding_bridge.ir import AgentDef, ProjectConfig, RuleDef, SkillDef
from ai_coding_bridge.utils import write_text
from ai_coding_bridge.writers.base import BaseWriter


class CursorWriter(BaseWriter):
    """Write IR config as Cursor format (.cursor/rules/*.mdc)."""

    @staticmethod
    def tool_name() -> str:
        return "cursor"

    def write(self, config: ProjectConfig) -> list[str]:
        created: list[str] = []

        if config.instructions:
            path = self._write_project_rule(config.instructions)
            created.append(str(path))

        for agent in config.agents:
            path = self._write_agent_as_rule(agent)
            created.append(str(path))

        for skill in config.skills:
            path = self._write_skill_as_rule(skill)
            created.append(str(path))

        for rule in config.rules:
            path = self._write_rule(rule)
            created.append(str(path))

        return created

    def preview(self, config: ProjectConfig) -> list[str]:
        paths: list[str] = []
        rules_dir = self.output_path / ".cursor" / "rules"

        if config.instructions:
            paths.append(str(rules_dir / "project.mdc"))

        for agent in config.agents:
            paths.append(str(rules_dir / f"agent-{agent.name}.mdc"))

        for skill in config.skills:
            paths.append(str(rules_dir / f"skill-{skill.name}.mdc"))

        for rule in config.rules:
            paths.append(str(rules_dir / f"{rule.name}.mdc"))

        return paths

    def _write_project_rule(self, instructions: str) -> Path:
        path = self.output_path / ".cursor" / "rules" / "project.mdc"
        content = _build_mdc_frontmatter(
            description="Project-level instructions",
            globs="",
            alwaysApply=True,
        )
        content += instructions
        write_text(path, content)
        return path

    def _write_agent_as_rule(self, agent: AgentDef) -> Path:
        path = self.output_path / ".cursor" / "rules" / f"agent-{agent.name}.mdc"
        desc = agent.description or f"Agent: {agent.name}"
        content = _build_mdc_frontmatter(
            description=desc,
            globs="",
            alwaysApply=False,
        )
        if agent.instructions:
            content += agent.instructions
        write_text(path, content)
        return path

    def _write_skill_as_rule(self, skill: SkillDef) -> Path:
        path = self.output_path / ".cursor" / "rules" / f"skill-{skill.name}.mdc"
        desc = skill.description or f"Skill: {skill.name}"
        content = _build_mdc_frontmatter(
            description=desc,
            globs="",
            alwaysApply=False,
        )
        if skill.instructions:
            content += skill.instructions
        write_text(path, content)
        return path

    def _write_rule(self, rule: RuleDef) -> Path:
        path = self.output_path / ".cursor" / "rules" / f"{rule.name}.mdc"
        content = _build_mdc_frontmatter(
            description=rule.name,
            globs=rule.glob_pattern,
            alwaysApply=rule.auto_attach,
        )
        content += rule.content
        write_text(path, content)
        return path


def _build_mdc_frontmatter(
    description: str,
    globs: str,
    alwaysApply: bool,
) -> str:
    """Build Cursor .mdc frontmatter block."""
    lines = ["---"]
    lines.append(f"description: {description}")
    if globs:
        lines.append(f"globs: {globs}")
    lines.append(f"alwaysApply: {'true' if alwaysApply else 'false'}")
    lines.append("---\n\n")
    return "\n".join(lines)
