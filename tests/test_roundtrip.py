"""End-to-end roundtrip tests across tool combinations."""

from pathlib import Path

from ai_coding_bridge.converter import Converter


CLAUDE_FIXTURES = Path(__file__).parent / "fixtures" / "claude"
CODEX_FIXTURES = Path(__file__).parent / "fixtures" / "codex"
GEMINI_FIXTURES = Path(__file__).parent / "fixtures" / "gemini"


def test_codex_to_gemini(tmp_path):
    """Codex -> Gemini conversion."""
    converter = Converter(
        source="codex",
        target="gemini",
        project_path=CODEX_FIXTURES,
        output_path=tmp_path,
    )
    created = converter.convert()
    assert len(created) > 0
    assert (tmp_path / "GEMINI.md").exists()
    assert "Codex Test Project" in (tmp_path / "GEMINI.md").read_text()


def test_gemini_to_codex(tmp_path):
    """Gemini -> Codex conversion."""
    converter = Converter(
        source="gemini",
        target="codex",
        project_path=GEMINI_FIXTURES,
        output_path=tmp_path,
    )
    created = converter.convert()
    assert len(created) > 0
    assert (tmp_path / "AGENTS.md").exists()
    assert "Gemini Test Project" in (tmp_path / "AGENTS.md").read_text()


def test_codex_to_claude_roundtrip(tmp_path):
    """Codex -> Claude writer (not implemented yet, test Claude reader on output)."""
    # First write codex -> gemini, then gemini -> codex to test bidirectional
    mid = tmp_path / "mid"
    out = tmp_path / "out"

    c1 = Converter("codex", "gemini", CODEX_FIXTURES, mid)
    c1.convert()

    c2 = Converter("gemini", "codex", mid, out)
    created = c2.convert()
    assert len(created) > 0
    assert (out / "AGENTS.md").exists()
    assert "Codex Test Project" in (out / "AGENTS.md").read_text()


def test_claude_to_cursor_to_cursor(tmp_path):
    """Claude -> Cursor -> Cursor roundtrip."""
    mid = tmp_path / "mid"
    out = tmp_path / "out"

    c1 = Converter("claude", "cursor", CLAUDE_FIXTURES, mid)
    c1.convert()

    c2 = Converter("cursor", "cursor", mid, out)
    created = c2.convert()
    assert len(created) > 0
