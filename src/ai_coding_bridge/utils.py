"""Utility functions for parsing frontmatter and other common operations."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


_FRONTMATTER_RE = re.compile(
    r"\A---\s*\n(.*?)\n---\s*\n(.*)",
    re.DOTALL,
)


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse YAML-like frontmatter from a markdown file.

    Returns (metadata_dict, body_text).
    Uses a minimal parser (no PyYAML dependency) that handles
    the simple key: value pairs used by Claude/Gemini agent files.
    """
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return {}, text

    raw_meta = match.group(1)
    body = match.group(2)

    metadata: dict[str, Any] = {}
    current_key: str | None = None
    current_value_lines: list[str] = []

    for line in raw_meta.split("\n"):
        stripped = line.strip()

        # Check for a new key: value pair (not indented)
        kv_match = re.match(r'^(\w[\w-]*)\s*:\s*(.*)', line)
        if kv_match and not line.startswith(" ") and not line.startswith("\t"):
            # Save previous key if any
            if current_key is not None:
                metadata[current_key] = _finalize_value(
                    current_key, current_value_lines
                )
            current_key = kv_match.group(1)
            current_value_lines = [kv_match.group(2).strip()]
        elif current_key is not None:
            current_value_lines.append(stripped)

    # Save last key
    if current_key is not None:
        metadata[current_key] = _finalize_value(current_key, current_value_lines)

    return metadata, body


def _finalize_value(key: str, lines: list[str]) -> Any:
    """Convert collected value lines into the appropriate Python type."""
    raw = " ".join(line for line in lines if line).strip()

    # Remove leading > for YAML multi-line indicator
    if raw.startswith(">"):
        raw = raw[1:].strip()

    # Try JSON array (e.g. tools: ["Read", "Grep"])
    if raw.startswith("["):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass

    # Boolean
    if raw.lower() in ("true", "yes"):
        return True
    if raw.lower() in ("false", "no"):
        return False

    return raw


def read_text(path: Path) -> str:
    """Read a text file, returning empty string if it doesn't exist."""
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def read_json(path: Path) -> dict[str, Any]:
    """Read a JSON file, returning empty dict if it doesn't exist."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def write_text(path: Path, content: str) -> None:
    """Write text to a file, creating parent directories as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_json(path: Path, data: Any, indent: int = 2) -> None:
    """Write JSON to a file, creating parent directories as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=indent, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
