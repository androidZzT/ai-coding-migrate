"""Tests for the Claude Code reader."""

from pathlib import Path

from ai_coding_bridge.readers.claude import ClaudeReader


FIXTURES = Path(__file__).parent / "fixtures" / "claude"


def test_read_instructions():
    reader = ClaudeReader(FIXTURES)
    config = reader.read()
    assert "Test Project" in config.instructions
    assert "Follow TDD" in config.instructions


def test_read_agents():
    reader = ClaudeReader(FIXTURES)
    config = reader.read()
    assert len(config.agents) == 1
    agent = config.agents[0]
    assert agent.name == "reviewer"
    assert agent.model == "sonnet"
    assert "Read" in agent.tools
    assert "Grep" in agent.tools
    assert "Glob" in agent.tools
    assert "code reviewer" in agent.instructions.lower()


def test_read_skills():
    reader = ClaudeReader(FIXTURES)
    config = reader.read()
    assert len(config.skills) == 1
    skill = config.skills[0]
    assert skill.name == "test-skill"
    assert "test suite" in skill.instructions.lower()


def test_read_settings():
    reader = ClaudeReader(FIXTURES)
    config = reader.read()
    settings = dict(config.settings)
    assert settings["model"] == "sonnet"
    assert "Bash(git:*)" in settings["permissions"]["allow"]


def test_read_hooks():
    reader = ClaudeReader(FIXTURES)
    config = reader.read()
    assert len(config.hooks) == 2
    events = {h.event for h in config.hooks}
    assert "PostToolUse" in events
    assert "PreToolUse" in events


def test_metadata():
    reader = ClaudeReader(FIXTURES)
    config = reader.read()
    assert config.metadata["source_tool"] == "claude"


def test_empty_project(tmp_path):
    reader = ClaudeReader(tmp_path)
    config = reader.read()
    assert config.instructions == ""
    assert config.agents == ()
    assert config.skills == ()
    assert config.hooks == ()


def test_strip_default_claude_header(tmp_path):
    (tmp_path / "CLAUDE.md").write_text(
        "# CLAUDE.md\n\n"
        "This file provides guidance to Claude Code (claude.ai/code) "
        "when working with code in this repository.\n\n"
        "## Project Rules\n\n"
        "- Keep changes minimal\n",
        encoding="utf-8",
    )
    reader = ClaudeReader(tmp_path)
    config = reader.read()
    assert config.instructions.startswith("## Project Rules")
    assert "# CLAUDE.md" not in config.instructions
    assert "This file provides guidance to Claude Code" not in config.instructions
