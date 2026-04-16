"""Helpers for migrating memory content between tools."""

from __future__ import annotations

from pathlib import Path

from ai_coding_bridge.utils import read_text


def build_claude_memory_appendix(
    project_path: Path,
    *,
    claude_home: Path | None = None,
) -> str:
    """Build a markdown appendix from Claude memory sources.

    Sources (when present):
      - ~/.claude/CLAUDE.md
      - <project>/CLAUDE.local.md
      - ~/.claude/projects/<encoded_project_path>/memory/*.md
    """
    home = claude_home or (Path.home() / ".claude")
    sections: list[tuple[str, str]] = []

    global_memory = read_text(home / "CLAUDE.md").strip()
    if global_memory:
        sections.append(("Claude Global Memory", global_memory))

    local_memory = read_text(project_path / "CLAUDE.local.md").strip()
    if local_memory:
        sections.append(("Claude Project Local Memory", local_memory))

    auto_memory_dir = _resolve_claude_auto_memory_dir(project_path, home)
    if auto_memory_dir:
        for file in _ordered_markdown_files(auto_memory_dir):
            content = read_text(file).strip()
            if content:
                sections.append((f"Claude Auto Memory: {file.name}", content))

    if not sections:
        return ""

    lines = [
        "## Migrated Claude Memories",
        "",
        (
            "This section was auto-migrated from Claude memory files. "
            "Review and trim outdated or overly specific items."
        ),
        "",
    ]

    for title, content in sections:
        lines.append(f"### {title}")
        lines.append("")
        lines.append(content)
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _resolve_claude_auto_memory_dir(project_path: Path, claude_home: Path) -> Path | None:
    projects_dir = claude_home / "projects"
    if not projects_dir.is_dir():
        return None

    key = _encode_claude_project_key(project_path)
    direct = projects_dir / key / "memory"
    if direct.is_dir():
        return direct

    # Fallback for edge cases where absolute path normalization differs.
    basename = project_path.resolve().name
    candidates = sorted(
        path / "memory"
        for path in projects_dir.iterdir()
        if path.is_dir() and path.name.endswith(f"-{basename}") and (path / "memory").is_dir()
    )
    if len(candidates) == 1:
        return candidates[0]
    return None


def _encode_claude_project_key(project_path: Path) -> str:
    normalized = str(project_path.resolve()).replace("\\", "/")
    if not normalized.startswith("/"):
        normalized = f"/{normalized}"
    return normalized.replace("/", "-")


def _ordered_markdown_files(memory_dir: Path) -> list[Path]:
    files = [p for p in memory_dir.glob("*.md") if p.is_file()]
    return sorted(files, key=lambda p: (p.name != "MEMORY.md", p.name.lower()))
