"""Tests for the Codex CLI writer — end-to-end with Claude reader."""

from pathlib import Path

from ai_coding_bridge.converter import Converter


FIXTURES = Path(__file__).parent / "fixtures" / "claude"


def test_e2e_claude_to_codex(tmp_path):
    converter = Converter(
        source="claude",
        target="codex",
        project_path=FIXTURES,
        output_path=tmp_path,
    )
    created = converter.convert()
    assert len(created) > 0

    # Check AGENTS.md
    agents_md = tmp_path / "AGENTS.md"
    assert agents_md.exists()
    content = agents_md.read_text()
    assert "Test Project" in content

    # Check config.toml
    config_toml = tmp_path / ".codex" / "config.toml"
    assert config_toml.exists()
    toml_content = config_toml.read_text()
    assert "sonnet" in toml_content
    assert "[agents.reviewer]" in toml_content

    # Check hooks.json
    hooks_json = tmp_path / ".codex" / "hooks.json"
    assert hooks_json.exists()


def test_e2e_claude_to_codex_dry_run(tmp_path):
    converter = Converter(
        source="claude",
        target="codex",
        project_path=FIXTURES,
        output_path=tmp_path,
    )
    paths = converter.dry_run()
    assert len(paths) > 0
    # Dry run should not create files
    assert not (tmp_path / "AGENTS.md").exists()


def test_e2e_claude_to_gemini(tmp_path):
    converter = Converter(
        source="claude",
        target="gemini",
        project_path=FIXTURES,
        output_path=tmp_path,
    )
    created = converter.convert()
    assert len(created) > 0

    # Check GEMINI.md
    gemini_md = tmp_path / "GEMINI.md"
    assert gemini_md.exists()
    assert "Test Project" in gemini_md.read_text()

    # Check agent file
    agent_file = tmp_path / ".gemini" / "agents" / "reviewer.md"
    assert agent_file.exists()
    agent_content = agent_file.read_text()
    assert "reviewer" in agent_content
    assert "sonnet" in agent_content

    # Check settings
    settings_file = tmp_path / ".gemini" / "settings.json"
    assert settings_file.exists()
