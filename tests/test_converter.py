"""Tests for the HTML → Markdown converter."""

from __future__ import annotations

import pytest

from wp2quarto.converter import convert_html_to_markdown, make_description, rewrite_media_urls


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


# ---------------------------------------------------------------------------
# rewrite_media_urls
# ---------------------------------------------------------------------------


def test_rewrite_media_urls_replaces_src() -> None:
    html = '<img src="https://old.example.com/wp-content/uploads/2024/01/photo.jpg" alt="x">'
    url_map = {"https://old.example.com/wp-content/uploads/2024/01/photo.jpg": "assets/images/photo.jpg"}
    result = rewrite_media_urls(html, url_map)
    assert "assets/images/photo.jpg" in result
    assert "https://old.example.com" not in result


def test_rewrite_media_urls_empty_map() -> None:
    html = '<img src="https://old.example.com/image.jpg">'
    assert rewrite_media_urls(html, {}) == html


def test_rewrite_media_urls_multiple_occurrences() -> None:
    url = "https://old.example.com/photo.jpg"
    html = f'<img src="{url}"><a href="{url}">link</a>'
    url_map = {url: "assets/images/photo.jpg"}
    result = rewrite_media_urls(html, url_map)
    assert result.count("assets/images/photo.jpg") == 2
    assert url not in result


def test_rewrite_media_urls_multiple_entries() -> None:
    url1 = "https://old.example.com/img1.jpg"
    url2 = "https://old.example.com/img2.png"
    html = f'<img src="{url1}"><img src="{url2}">'
    url_map = {url1: "assets/images/img1.jpg", url2: "assets/images/img2.png"}
    result = rewrite_media_urls(html, url_map)
    assert "assets/images/img1.jpg" in result
    assert "assets/images/img2.png" in result
    assert url1 not in result
    assert url2 not in result
