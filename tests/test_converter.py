"""Tests for the HTML → Markdown converter."""

from __future__ import annotations

import pytest

from wp2quarto.converter import convert_html_to_markdown, make_description


def test_empty_input() -> None:
    assert convert_html_to_markdown("") == ""
    assert convert_html_to_markdown("   ") == ""


def test_basic_html() -> None:
    md = convert_html_to_markdown("<p>Hello world!</p>")
    assert "Hello world!" in md


def test_gutenberg_comments_removed() -> None:
    html = "<!-- wp:paragraph --><p>Content</p><!-- /wp:paragraph -->"
    md = convert_html_to_markdown(html)
    assert "wp:paragraph" not in md
    assert "Content" in md


def test_gutenberg_block_with_attrs_removed() -> None:
    html = '<!-- wp:image {"id":42,"sizeSlug":"large"} --><figure><img src="x.jpg"></figure><!-- /wp:image -->'
    md = convert_html_to_markdown(html)
    assert "wp:image" not in md


def test_uagb_wrappers_unwrapped() -> None:
    html = '<div class="uagb-container"><p>Inner text</p></div>'
    md = convert_html_to_markdown(html)
    assert "Inner text" in md
    assert "uagb-container" not in md


def test_multiple_blank_lines_collapsed() -> None:
    html = "<p>A</p><p></p><p></p><p></p><p>B</p>"
    md = convert_html_to_markdown(html)
    # Should not have more than 2 consecutive newlines
    assert "\n\n\n" not in md


def test_headings_converted() -> None:
    md = convert_html_to_markdown("<h2>Section</h2><p>Body</p>")
    assert "## Section" in md


def test_make_description_from_excerpt() -> None:
    desc = make_description("<p>Short excerpt.</p>", "<p>Long content here.</p>")
    assert "Short excerpt" in desc


def test_make_description_from_content_fallback() -> None:
    desc = make_description("", "<p>Only content available.</p>")
    assert "Only content available" in desc


def test_make_description_truncated() -> None:
    long_text = "word " * 50
    desc = make_description("", f"<p>{long_text}</p>", max_len=50)
    assert len(desc) <= 55  # some tolerance for the ellipsis


def test_make_description_strips_markdown() -> None:
    desc = make_description("", "<h1>**Bold** heading</h1>")
    assert "**" not in desc
