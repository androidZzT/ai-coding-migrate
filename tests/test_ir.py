"""Tests for the IR dataclasses."""

from types import MappingProxyType

from ai_coding_bridge.ir import (
    AgentDef,
    HookDef,
    ProjectConfig,
    RuleDef,
    SkillDef,
)


def test_agent_def_frozen():
    agent = AgentDef(name="test", description="desc", model="sonnet")
    assert agent.name == "test"
    assert agent.tools == ()


def test_skill_def_defaults():
    skill = SkillDef(name="my-skill")
    assert skill.description == ""
    assert skill.instructions == ""
    assert skill.scripts == ()


def test_hook_def():
    hook = HookDef(event="PreToolUse", command="echo hi", matcher="*.py")
    assert hook.event == "PreToolUse"
    assert hook.matcher == "*.py"


def test_rule_def():
    rule = RuleDef(name="lint", glob_pattern="**/*.ts", content="use strict", auto_attach=True)
    assert rule.auto_attach is True


def test_project_config_defaults():
    config = ProjectConfig()
    assert config.instructions == ""
    assert config.agents == ()
    assert config.skills == ()
    assert config.hooks == ()
    assert config.rules == ()
    assert isinstance(config.settings, MappingProxyType)
    assert isinstance(config.metadata, MappingProxyType)


def test_project_config_immutable():
    config = ProjectConfig(instructions="hello")
    try:
        config.instructions = "changed"  # type: ignore[misc]
        assert False, "Should have raised FrozenInstanceError"
    except AttributeError:
        pass
