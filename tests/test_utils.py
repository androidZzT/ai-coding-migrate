"""Tests for utility functions."""

from ai_coding_bridge.utils import parse_frontmatter


def test_parse_simple_frontmatter():
    text = "---\nname: test\ndescription: A test\n---\n\nBody content here."
    meta, body = parse_frontmatter(text)
    assert meta["name"] == "test"
    assert meta["description"] == "A test"
    assert "Body content here." in body


def test_parse_no_frontmatter():
    text = "Just plain text."
    meta, body = parse_frontmatter(text)
    assert meta == {}
    assert body == "Just plain text."


def test_parse_json_array_value():
    text = '---\ntools: ["Read", "Grep"]\n---\n\nBody.'
    meta, body = parse_frontmatter(text)
    assert meta["tools"] == ["Read", "Grep"]


def test_parse_boolean_values():
    text = "---\nenabled: true\ndisabled: false\n---\n\nBody."
    meta, body = parse_frontmatter(text)
    assert meta["enabled"] is True
    assert meta["disabled"] is False


def test_parse_multiline_value():
    text = "---\ndescription: >\n  A long\n  description\nname: test\n---\n\nBody."
    meta, body = parse_frontmatter(text)
    assert "long" in meta["description"]
    assert meta["name"] == "test"
