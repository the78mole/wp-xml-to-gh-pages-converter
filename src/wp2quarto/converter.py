"""HTML → Markdown converter for wp2quarto."""

from __future__ import annotations

import re

from bs4 import BeautifulSoup
from markdownify import markdownify


# ---------------------------------------------------------------------------
# Patterns
# ---------------------------------------------------------------------------

# Gutenberg block comments: <!-- wp:anything --> and <!-- /wp:anything -->
_GUTENBERG_COMMENT_RE = re.compile(
    r"<!--\s*/?\s*wp:[^>]*-->",
    re.DOTALL,
)

# Patterns for classes that are purely layout/builder wrappers with no content
_WRAPPER_CLASS_PATTERNS = re.compile(
    r"\b(uagb-[\w-]+|wp-block-uagb-[\w-]+|elementor-[\w-]+|e-[\w-]+)\b"
)

# Collapse runs of 3+ blank lines to at most 1 blank line
_MULTI_BLANK_RE = re.compile(r"\n{3,}")


def _remove_gutenberg_comments(html: str) -> str:
    """Strip Gutenberg block delimiter comments from *html*."""
    return _GUTENBERG_COMMENT_RE.sub("", html)


def _unwrap_builder_divs(html: str) -> str:
    """Replace pure-layout builder wrapper <div>s with their inner content.

    Only divs whose *every* class matches a builder-specific pattern are
    unwrapped; divs that carry at least one content-bearing class are left
    alone.
    """
    soup = BeautifulSoup(html, "html.parser")
    changed = True
    while changed:
        changed = False
        for tag in soup.find_all(True):
            if tag.name not in {"div", "section", "article"}:
                continue
            classes: list[str] = tag.get("class") or []
            if not classes:
                continue
            if all(_WRAPPER_CLASS_PATTERNS.search(c) for c in classes):
                tag.unwrap()
                changed = True
    return str(soup)


def rewrite_media_urls(html: str, url_map: dict[str, str]) -> str:
    """Replace media URLs in *html* according to *url_map*.

    *url_map* maps original URL strings to replacement URL strings.
    Replacement is performed as a literal string substitution so that
    both ``src="..."`` attributes and bare URL occurrences are covered.
    """
    for original, replacement in url_map.items():
        html = html.replace(original, replacement)
    return html


def convert_html_to_markdown(html: str) -> str:
    """Convert a WordPress HTML content blob to clean Markdown.

    Steps:
    1. Strip Gutenberg block comments.
    2. Unwrap builder-specific wrapper divs.
    3. Convert remaining HTML to Markdown via *markdownify*.
    4. Clean up whitespace.
    """
    if not html or not html.strip():
        return ""

    html = _remove_gutenberg_comments(html)
    html = _unwrap_builder_divs(html)

    md = markdownify(html, heading_style="ATX", strip=["script", "style"])

    # Collapse 3+ consecutive blank lines
    md = _MULTI_BLANK_RE.sub("\n\n", md)

    return md.strip()


def make_description(excerpt_html: str, content_html: str, max_len: int = 160) -> str:
    """Return a plain-text description suitable for Quarto frontmatter.

    Prefers *excerpt_html*; falls back to the first *max_len* characters of
    the converted *content_html*.
    """
    if excerpt_html and excerpt_html.strip():
        raw = convert_html_to_markdown(excerpt_html)
    else:
        raw = convert_html_to_markdown(content_html)

    # Strip markdown syntax for a plain description
    plain = re.sub(r"[#*_`>\[\]()!]", "", raw)
    plain = re.sub(r"\s+", " ", plain).strip()

    if len(plain) > max_len:
        plain = plain[:max_len].rsplit(" ", 1)[0] + "…"

    return plain
