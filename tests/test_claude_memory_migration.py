"""Tests for optional Claude memory migration."""

from pathlib import Path

from ai_coding_bridge.converter import Converter


def test_claude_memory_migration_to_gemini(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "CLAUDE.md").write_text(
        "# Project Rules\n\n- Keep tests fast\n",
        encoding="utf-8",
    )
    (project / "CLAUDE.local.md").write_text(
        "- Prefer Chinese comments for docs\n",
        encoding="utf-8",
    )

    claude_home = tmp_path / "claude-home"
    (claude_home / "CLAUDE.md").parent.mkdir(parents=True, exist_ok=True)
    (claude_home / "CLAUDE.md").write_text(
        "- Reply concisely\n",
        encoding="utf-8",
    )

    key = str(project.resolve()).replace("\\", "/")
    if not key.startswith("/"):
        key = f"/{key}"
    memory_dir = claude_home / "projects" / key.replace("/", "-") / "memory"
    memory_dir.mkdir(parents=True, exist_ok=True)
    (memory_dir / "MEMORY.md").write_text(
        "- [Build Notes](build_notes.md)\n",
        encoding="utf-8",
    )
    (memory_dir / "build_notes.md").write_text(
        "Run `pnpm test` before PR.\n",
        encoding="utf-8",
    )

    out = tmp_path / "out-gemini"
    converter = Converter(
        source="claude",
        target="gemini",
        project_path=project,
        output_path=out,
        include_claude_memory=True,
        claude_home=claude_home,
    )
    converter.convert()

    text = (out / "GEMINI.md").read_text(encoding="utf-8")
    assert "## Migrated Claude Memories" in text
    assert "### Claude Global Memory" in text
    assert "Reply concisely" in text
    assert "### Claude Project Local Memory" in text
    assert "Prefer Chinese comments for docs" in text
    assert "### Claude Auto Memory: MEMORY.md" in text
    assert "### Claude Auto Memory: build_notes.md" in text
    assert "Run `pnpm test` before PR." in text


def test_claude_memory_migration_to_qwen_and_cursor(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "CLAUDE.md").write_text(
        "# Project Rules\n\n- Keep tests fast\n",
        encoding="utf-8",
    )

    claude_home = tmp_path / "claude-home"
    key = str(project.resolve()).replace("\\", "/")
    if not key.startswith("/"):
        key = f"/{key}"
    memory_dir = claude_home / "projects" / key.replace("/", "-") / "memory"
    memory_dir.mkdir(parents=True, exist_ok=True)
    (memory_dir / "MEMORY.md").write_text(
        "- API tests are flaky on Mondays.\n",
        encoding="utf-8",
    )

    out_qwen = tmp_path / "out-qwen"
    c_qwen = Converter(
        source="claude",
        target="qwen",
        project_path=project,
        output_path=out_qwen,
        include_claude_memory=True,
        claude_home=claude_home,
    )
    c_qwen.convert()
    qwen_text = (out_qwen / "QWEN.md").read_text(encoding="utf-8")
    assert "## Migrated Claude Memories" in qwen_text
    assert "API tests are flaky on Mondays." in qwen_text

    out_cursor = tmp_path / "out-cursor"
    c_cursor = Converter(
        source="claude",
        target="cursor",
        project_path=project,
        output_path=out_cursor,
        include_claude_memory=True,
        claude_home=claude_home,
    )
    c_cursor.convert()
    cursor_text = (out_cursor / ".cursor" / "rules" / "project.mdc").read_text(
        encoding="utf-8"
    )
    assert "## Migrated Claude Memories" in cursor_text
    assert "API tests are flaky on Mondays." in cursor_text


def test_claude_memory_is_opt_in(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "CLAUDE.md").write_text(
        "# Project Rules\n\n- Keep tests fast\n",
        encoding="utf-8",
    )

    claude_home = tmp_path / "claude-home"
    key = str(project.resolve()).replace("\\", "/")
    if not key.startswith("/"):
        key = f"/{key}"
    memory_dir = claude_home / "projects" / key.replace("/", "-") / "memory"
    memory_dir.mkdir(parents=True, exist_ok=True)
    (memory_dir / "MEMORY.md").write_text(
        "- This should not appear without the flag.\n",
        encoding="utf-8",
    )

    out = tmp_path / "out"
    converter = Converter(
        source="claude",
        target="gemini",
        project_path=project,
        output_path=out,
        include_claude_memory=False,
        claude_home=claude_home,
    )
    converter.convert()

    text = (out / "GEMINI.md").read_text(encoding="utf-8")
    assert "Migrated Claude Memories" not in text
    assert "This should not appear without the flag." not in text
