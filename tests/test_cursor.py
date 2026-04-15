"""Tests for Cursor reader and writer."""

from pathlib import Path

from ai_coding_bridge.converter import Converter
from ai_coding_bridge.readers.cursor import CursorReader


FIXTURES = Path(__file__).parent / "fixtures" / "cursor"


# --- Reader tests ---

def test_read_legacy_cursorrules():
    reader = CursorReader(FIXTURES)
    config = reader.read()
    assert "TypeScript" in config.instructions
    assert "functional components" in config.instructions


def test_read_mdc_rules():
    reader = CursorReader(FIXTURES)
    config = reader.read()
    assert len(config.rules) == 2
    names = {r.name for r in config.rules}
    assert "typescript" in names
    assert "testing" in names


def test_rule_frontmatter():
    reader = CursorReader(FIXTURES)
    config = reader.read()
    ts_rule = next(r for r in config.rules if r.name == "typescript")
    assert ts_rule.glob_pattern == "**/*.ts"
    assert ts_rule.auto_attach is True
    assert "strict TypeScript" in ts_rule.content

    test_rule = next(r for r in config.rules if r.name == "testing")
    assert test_rule.glob_pattern == "**/*.test.ts"
    assert test_rule.auto_attach is False


def test_metadata():
    reader = CursorReader(FIXTURES)
    config = reader.read()
    assert config.metadata["source_tool"] == "cursor"


def test_empty_project(tmp_path):
    reader = CursorReader(tmp_path)
    config = reader.read()
    assert config.instructions == ""
    assert config.rules == ()


# --- Writer tests ---

def test_claude_to_cursor(tmp_path):
    """Claude config should be written as .cursor/rules/*.mdc files."""
    claude_fixtures = Path(__file__).parent / "fixtures" / "claude"
    converter = Converter(
        source="claude",
        target="cursor",
        project_path=claude_fixtures,
        output_path=tmp_path,
    )
    created = converter.convert()
    assert len(created) > 0

    # project.mdc from instructions
    project_mdc = tmp_path / ".cursor" / "rules" / "project.mdc"
    assert project_mdc.exists()
    content = project_mdc.read_text()
    assert "alwaysApply: true" in content
    assert "Test Project" in content

    # agent downgraded to rule
    agent_mdc = tmp_path / ".cursor" / "rules" / "agent-reviewer.mdc"
    assert agent_mdc.exists()
    assert "code reviewer" in agent_mdc.read_text().lower()

    # skill downgraded to rule
    skill_mdc = tmp_path / ".cursor" / "rules" / "skill-test-skill.mdc"
    assert skill_mdc.exists()


def test_cursor_to_cursor_roundtrip(tmp_path):
    """Cursor rules should survive a roundtrip through IR."""
    converter = Converter(
        source="cursor",
        target="cursor",
        project_path=FIXTURES,
        output_path=tmp_path,
    )
    created = converter.convert()
    assert len(created) > 0

    ts_mdc = tmp_path / ".cursor" / "rules" / "typescript.mdc"
    assert ts_mdc.exists()
    content = ts_mdc.read_text()
    assert "strict TypeScript" in content
