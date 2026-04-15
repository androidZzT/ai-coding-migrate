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


def test_no_command(capsys):
    ret = main([])
    assert ret == 1
