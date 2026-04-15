"""Cursor configuration reader.

Reads:
  - .cursor/rules/*.mdc   -> IR.rules (YAML frontmatter + body)
  - .cursorrules (legacy)  -> IR.instructions
"""

from __future__ import annotations

import re
from pathlib import Path
from types import MappingProxyType

from ai_coding_bridge.ir import ProjectConfig, RuleDef
from ai_coding_bridge.readers.base import BaseReader
from ai_coding_bridge.utils import parse_frontmatter, read_text


class CursorReader(BaseReader):
    """Read Cursor project configuration into IR."""

    @staticmethod
    def tool_name() -> str:
        return "cursor"

    def read(self) -> ProjectConfig:
        instructions = self._read_legacy_cursorrules()
        rules = self._read_mdc_rules()

        return ProjectConfig(
            instructions=instructions,
            rules=tuple(rules),
            metadata=MappingProxyType({"source_tool": "cursor"}),
        )

    def _read_legacy_cursorrules(self) -> str:
        return read_text(self.project_path / ".cursorrules")

    def _read_mdc_rules(self) -> list[RuleDef]:
        rules_dir = self.project_path / ".cursor" / "rules"
        if not rules_dir.is_dir():
            return []

        result: list[RuleDef] = []
        for mdc_file in sorted(rules_dir.glob("*.mdc")):
            text = read_text(mdc_file)
            meta, body = parse_frontmatter(text)

            always_apply = meta.get("alwaysApply", False)
            if isinstance(always_apply, str):
                always_apply = always_apply.lower() in ("true", "yes")

            result.append(RuleDef(
                name=mdc_file.stem,
                glob_pattern=meta.get("globs", ""),
                content=body.strip(),
                auto_attach=bool(always_apply),
            ))
        return result
