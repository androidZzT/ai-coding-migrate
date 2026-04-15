"""Tests for Trae placeholders."""

import pytest

from ai_coding_bridge.readers.trae import TraeReader
from ai_coding_bridge.writers.trae import TraeWriter


def test_trae_reader_raises(tmp_path):
    reader = TraeReader(tmp_path)
    with pytest.raises(NotImplementedError, match="Trae support coming soon"):
        reader.read()


def test_trae_writer_write_raises(tmp_path):
    from ai_coding_bridge.ir import ProjectConfig
    writer = TraeWriter(tmp_path)
    with pytest.raises(NotImplementedError, match="Trae support coming soon"):
        writer.write(ProjectConfig())


def test_trae_writer_preview_raises(tmp_path):
    from ai_coding_bridge.ir import ProjectConfig
    writer = TraeWriter(tmp_path)
    with pytest.raises(NotImplementedError, match="Trae support coming soon"):
        writer.preview(ProjectConfig())
