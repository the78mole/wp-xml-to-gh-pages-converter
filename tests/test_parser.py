"""Tests for the WordPress XML parser."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from wp2quarto.parser import parse_wordpress_xml

from .fixtures import SAMPLE_WXR


@pytest.fixture()
def wxr_file(tmp_path: Path) -> Path:
    """Write the sample WXR to a temporary file and return its path."""
    p = tmp_path / "test.xml"
    p.write_text(SAMPLE_WXR, encoding="utf-8")
    return p


def test_site_metadata(wxr_file: Path) -> None:
    result = parse_wordpress_xml(str(wxr_file))
    assert result["site_title"] == "Test Blog"
    assert result["site_description"] == "A test WordPress blog"
    assert result["site_url"] == "https://testblog.example.com"


def test_item_count(wxr_file: Path) -> None:
    result = parse_wordpress_xml(str(wxr_file))
    items = result["items"]
    # draft page and attachment must be excluded
    assert len(items) == 5  # home + about + impressum + 2 posts


def test_pages_extracted(wxr_file: Path) -> None:
    result = parse_wordpress_xml(str(wxr_file))
    pages = [i for i in result["items"] if i["type"] == "page"]
    slugs = {p["slug"] for p in pages}
    assert "home" in slugs
    assert "about" in slugs
    assert "impressum" in slugs
    # draft-page must NOT be present
    assert "draft-page" not in slugs


def test_post_fields(wxr_file: Path) -> None:
    result = parse_wordpress_xml(str(wxr_file))
    posts = [i for i in result["items"] if i["type"] == "post"]
    assert len(posts) == 2

    first = next(p for p in posts if p["slug"] == "my-first-post")
    assert first["title"] == "My First Post"
    assert first["date"] == "2024-02-14"
    assert first["author"] == "jdoe"
    assert "News" in first["categories"]
    assert "hello" in first["categories"]


def test_attachment_ignored(wxr_file: Path) -> None:
    result = parse_wordpress_xml(str(wxr_file))
    types = {i["type"] for i in result["items"]}
    assert "attachment" not in types


def test_invalid_xml_raises(tmp_path: Path) -> None:
    bad = tmp_path / "bad.xml"
    bad.write_text("<not valid xml", encoding="utf-8")
    with pytest.raises(Exception):
        parse_wordpress_xml(str(bad))
