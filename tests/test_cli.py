"""Tests for the CLI module."""

from pathlib import Path

from ai_coding_bridge.cli import main


FIXTURES = Path(__file__).parent / "fixtures" / "claude"


def test_list_command(capsys):
    ret = main(["list"])
    assert ret == 0
    out = capsys.readouterr().out
    assert "claude" in out
    assert "codex" in out
    assert "gemini" in out


def test_migrate_dry_run(capsys, tmp_path):
    ret = main([
        "migrate",
        "--from", "claude",
        "--to", "codex",
        "--project", str(FIXTURES),
        "--output", str(tmp_path),
        "--dry-run",
    ])
    assert ret == 0
    out = capsys.readouterr().out
    assert "Would create" in out


def test_migrate_real(capsys, tmp_path):
    ret = main([
        "migrate",
        "--from", "claude",
        "--to", "codex",
        "--project", str(FIXTURES),
        "--output", str(tmp_path),
    ])
    assert ret == 0
    out = capsys.readouterr().out
    assert "Created" in out
    assert (tmp_path / "AGENTS.md").exists()


def test_migrate_with_claude_memory_flag(capsys, tmp_path, monkeypatch):
    project = tmp_path / "project"
    project.mkdir()
    (project / "CLAUDE.md").write_text("# Base\n", encoding="utf-8")

    fake_home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(fake_home))
    claude_home = fake_home / ".claude"
    key = str(project.resolve()).replace("\\", "/")
    if not key.startswith("/"):
        key = f"/{key}"
    memory_dir = claude_home / "projects" / key.replace("/", "-") / "memory"
    memory_dir.mkdir(parents=True, exist_ok=True)
    (memory_dir / "MEMORY.md").write_text("- CLI memory line\n", encoding="utf-8")

    out_dir = tmp_path / "out"
    ret = main([
        "migrate",
        "--from", "claude",
        "--to", "gemini",
        "--project", str(project),
        "--output", str(out_dir),
        "--include-claude-memory",
    ])
    assert ret == 0
    out = capsys.readouterr().out
    assert "Created" in out
    content = (out_dir / "GEMINI.md").read_text(encoding="utf-8")
    assert "Migrated Claude Memories" in content
    assert "CLI memory line" in content


def test_no_command(capsys):
    ret = main([])
    assert ret == 1
