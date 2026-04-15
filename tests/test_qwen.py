"""Tests for Qwen Code reader and writer."""

from pathlib import Path

from ai_coding_bridge.converter import Converter
from ai_coding_bridge.readers.qwen import QwenReader


FIXTURES = Path(__file__).parent / "fixtures" / "qwen"


# --- Reader tests ---

def test_read_instructions():
    reader = QwenReader(FIXTURES)
    config = reader.read()
    assert "Qwen Test Project" in config.instructions


def test_read_skills():
    reader = QwenReader(FIXTURES)
    config = reader.read()
    assert len(config.skills) == 1
    skill = config.skills[0]
    assert skill.name == "format"
    assert "formatter" in skill.instructions.lower()


def test_read_settings():
    reader = QwenReader(FIXTURES)
    config = reader.read()
    settings = dict(config.settings)
    assert settings["model"] == "qwen-coder"


def test_metadata():
    reader = QwenReader(FIXTURES)
    config = reader.read()
    assert config.metadata["source_tool"] == "qwen"


def test_empty_project(tmp_path):
    reader = QwenReader(tmp_path)
    config = reader.read()
    assert config.instructions == ""
    assert config.skills == ()


# --- Writer tests ---

def test_claude_to_qwen(tmp_path):
    """Claude config should produce QWEN.md + skills + settings."""
    claude_fixtures = Path(__file__).parent / "fixtures" / "claude"
    converter = Converter(
        source="claude",
        target="qwen",
        project_path=claude_fixtures,
        output_path=tmp_path,
    )
    created = converter.convert()
    assert len(created) > 0

    qwen_md = tmp_path / "QWEN.md"
    assert qwen_md.exists()
    assert "Test Project" in qwen_md.read_text()

    skill_file = tmp_path / ".qwen" / "skills" / "test-skill" / "SKILL.md"
    assert skill_file.exists()

    settings_file = tmp_path / ".qwen" / "settings.json"
    assert settings_file.exists()


def test_qwen_roundtrip(tmp_path):
    """Qwen config should survive a roundtrip through IR."""
    converter = Converter(
        source="qwen",
        target="qwen",
        project_path=FIXTURES,
        output_path=tmp_path,
    )
    created = converter.convert()
    assert len(created) > 0

    qwen_md = tmp_path / "QWEN.md"
    assert qwen_md.exists()
    assert "Qwen Test Project" in qwen_md.read_text()
