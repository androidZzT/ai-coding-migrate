"""Intermediate Representation (IR) for AI coding tool configurations.

All tool configs are normalized into these frozen dataclasses,
then written out to the target format.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any


def _empty_mapping() -> MappingProxyType[str, Any]:
    return MappingProxyType({})


@dataclass(frozen=True)
class AgentDef:
    """An agent definition (e.g. Claude .claude/agents/*.md)."""

    name: str
    description: str = ""
    model: str = ""
    tools: tuple[str, ...] = ()
    instructions: str = ""


@dataclass(frozen=True)
class SkillDef:
    """A skill definition (e.g. Claude .claude/skills/*/SKILL.md)."""

    name: str
    description: str = ""
    instructions: str = ""
    scripts: tuple[str, ...] = ()


@dataclass(frozen=True)
class HookDef:
    """A hook definition (e.g. Claude settings.json hooks)."""

    event: str
    command: str
    matcher: str = ""


@dataclass(frozen=True)
class RuleDef:
    """A rule definition (e.g. Cursor .cursor/rules/*.mdc)."""

    name: str
    glob_pattern: str = ""
    content: str = ""
    auto_attach: bool = False


@dataclass(frozen=True)
class ProjectConfig:
    """The universal intermediate representation for any AI coding tool config."""

    instructions: str = ""
    agents: tuple[AgentDef, ...] = ()
    skills: tuple[SkillDef, ...] = ()
    settings: MappingProxyType[str, Any] = field(default_factory=_empty_mapping)
    hooks: tuple[HookDef, ...] = ()
    rules: tuple[RuleDef, ...] = ()
    metadata: MappingProxyType[str, Any] = field(default_factory=_empty_mapping)
