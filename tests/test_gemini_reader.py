"""Tests for the Gemini CLI reader."""

from pathlib import Path

from ai_coding_bridge.readers.gemini import GeminiReader


FIXTURES = Path(__file__).parent / "fixtures" / "gemini"


def test_read_instructions():
    reader = GeminiReader(FIXTURES)
    config = reader.read()
    assert "Gemini Test Project" in config.instructions


def test_read_agents():
    reader = GeminiReader(FIXTURES)
    config = reader.read()
    assert len(config.agents) == 1
    agent = config.agents[0]
    assert agent.name == "helper"
    assert agent.model == "gemini-pro"
    assert "Read" in agent.tools
    assert "Write" in agent.tools
    assert "helpful" in agent.instructions.lower()


def test_read_settings():
    reader = GeminiReader(FIXTURES)
    config = reader.read()
    settings = dict(config.settings)
    assert settings["model"] == "gemini-pro"
    assert settings["temperature"] == 0.7


def test_metadata():
    reader = GeminiReader(FIXTURES)
    config = reader.read()
    assert config.metadata["source_tool"] == "gemini"


def test_empty_project(tmp_path):
    reader = GeminiReader(tmp_path)
    config = reader.read()
    assert config.instructions == ""
    assert config.agents == ()
