"""Tests for the Codex CLI reader."""

from pathlib import Path

from ai_coding_bridge.readers.codex import CodexReader


FIXTURES = Path(__file__).parent / "fixtures" / "codex"


def test_read_instructions():
    reader = CodexReader(FIXTURES)
    config = reader.read()
    assert "Codex Test Project" in config.instructions


def test_read_agents():
    reader = CodexReader(FIXTURES)
    config = reader.read()
    assert len(config.agents) == 1
    agent = config.agents[0]
    assert agent.name == "reviewer"
    assert agent.model == "gpt-4"
    assert "Read" in agent.tools
    assert "Grep" in agent.tools
    assert "quality" in agent.instructions.lower()


def test_read_settings():
    reader = CodexReader(FIXTURES)
    config = reader.read()
    settings = dict(config.settings)
    assert settings["model"] == "gpt-4"
    assert "Bash(git:*)" in settings["permissions"]["allow"]


def test_read_skills():
    reader = CodexReader(FIXTURES)
    config = reader.read()
    assert len(config.skills) == 1
    skill = config.skills[0]
    assert skill.name == "deploy"
    assert "deploy script" in skill.instructions.lower()


def test_read_hooks():
    reader = CodexReader(FIXTURES)
    config = reader.read()
    assert len(config.hooks) == 1
    hook = config.hooks[0]
    assert hook.event == "PostToolUse"
    assert hook.command == "echo done"


def test_metadata():
    reader = CodexReader(FIXTURES)
    config = reader.read()
    assert config.metadata["source_tool"] == "codex"


def test_empty_project(tmp_path):
    reader = CodexReader(tmp_path)
    config = reader.read()
    assert config.instructions == ""
    assert config.agents == ()
    assert config.skills == ()
    assert config.hooks == ()
