"""WordPress XML parser for wp2quarto."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from lxml import etree

# WordPress XML namespace map
NAMESPACES: dict[str, str] = {
    "wp": "http://wordpress.org/export/1.2/",
    "content": "http://purl.org/rss/1.0/modules/content/",
    "excerpt": "http://wordpress.org/export/1.2/excerpt/",
    "dc": "http://purl.org/dc/elements/1.1/",
    "wfw": "http://wellformedweb.org/CommentAPI/",
}

# Post types to skip entirely
IGNORED_POST_TYPES: frozenset[str] = frozenset(
    {
        "nav_menu_item",
        "custom_css",
        "wp_navigation",
        "wp_global_styles",
        "wp_block",
        "sureforms_form",
    }
)


def _text(element: etree._Element | None, default: str = "") -> str:
    """Return stripped text content of an element, or *default* if None."""
    if element is None:
        return default
    return (element.text or "").strip()


def _ns(tag: str, ns: str = "wp") -> str:
    """Return a Clark-notation tag for *tag* in namespace *ns*."""
    return f"{{{NAMESPACES[ns]}}}{tag}"


def parse_wordpress_xml(xml_path: str) -> dict[str, Any]:
    """Parse a WordPress WXR export file.

    Returns a dict with keys:
        - ``site_title``: blog title
        - ``site_description``: blog description
        - ``site_url``: blog URL
        - ``items``: list of page/post dicts
        - ``attachments``: list of media attachment dicts
    """
    tree = etree.parse(xml_path)  # noqa: S320 – local file, not network input
    root = tree.getroot()

    channel = root.find("channel")
    if channel is None:
        raise ValueError(f"No <channel> element found in {xml_path!r}")

    site_title = _text(channel.find("title"))
    site_description = _text(channel.find("description"))
    site_url = _text(channel.find("link"))

    items: list[dict[str, Any]] = []
    attachments: list[dict[str, Any]] = []

    for item in channel.findall("item"):
        post_type = _text(item.find(_ns("post_type")))
        if post_type in IGNORED_POST_TYPES:
            continue

        if post_type == "attachment":
            attachment_url = _text(item.find(_ns("attachment_url")))
            if attachment_url:
                attachments.append(
                    {
                        "slug": _text(item.find(_ns("post_name"))),
                        "title": _text(item.find("title")),
                        "url": attachment_url,
                        "description": _text(item.find(_ns("encoded", ns="content"))),
                    }
                )
            continue

        status = _text(item.find(_ns("status")))
        if status != "publish":
            continue

        title = _text(item.find("title"))
        slug = _text(item.find(_ns("post_name")))
        if not slug:
            # Fallback: derive slug from title
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")

        raw_date = _text(item.find(_ns("post_date")))
        try:
            date = datetime.strptime(raw_date, "%Y-%m-%d %H:%M:%S").date().isoformat()
        except (ValueError, TypeError):
            date = ""

        content_html = _text(
            item.find(_ns("encoded", ns="content")),
        )
        excerpt_html = _text(
            item.find(_ns("encoded", ns="excerpt")),
        )
        author = _text(item.find(_ns("creator", ns="dc")))

        # Categories / tags
        categories: list[str] = []
        for cat in item.findall("category"):
            domain = cat.get("domain", "")
            if domain in ("category", "post_tag"):
                text = (cat.text or "").strip()
                if text and text not in categories:
                    categories.append(text)

        items.append(
            {
                "type": post_type,
                "title": title,
                "slug": slug,
                "date": date,
                "content_html": content_html,
                "excerpt_html": excerpt_html,
                "author": author,
                "categories": categories,
            }
        )

    return {
        "site_title": site_title,
        "site_description": site_description,
        "site_url": site_url,
        "items": items,
        "attachments": attachments,
    }
