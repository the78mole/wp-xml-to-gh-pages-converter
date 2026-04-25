"""Quarto file generator for wp2quarto."""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path
from typing import Any

import yaml

from .converter import convert_html_to_markdown, make_description, rewrite_media_urls
from .downloader import download_attachments
from .templates import (
    BLOG_INDEX_QMD,
    CONTACT_QMD,
    CUSTOM_SCSS,
    DATENSCHUTZ_QMD,
    GITIGNORE,
    PUBLISH_YML,
    QUARTO_YML,
    REPO_README,
)

# ---------------------------------------------------------------------------
# Page-type detection
# ---------------------------------------------------------------------------

# Each rule is (slug_keywords, title_keywords, output_file, navbar_label_or_None).
# A rule matches when *any* keyword is found as a substring in slug_lower
# (or title_lower).  Keywords must be non-empty strings; use exact slug
# equality for the "home" / frontpage case (handled separately below).
# None label means "footer-only" (impressum, datenschutz).
_PAGE_RULES: list[tuple[tuple[str, ...], tuple[str, ...], str, str | None]] = [
    (
        # NOTE: empty string intentionally omitted – use exact-match logic below
        ("home", "startseite", "frontpage", "front-page"),
        ("willkommen",),
        "index.qmd",
        "Startseite",
    ),
    (
        ("about", "ueber", "uber", "ueber-uns", "about-us"),
        ("about", "über uns", "ueber uns", "about us"),
        "about.qmd",
        "Über uns",
    ),
    (
        ("services", "dienstleistungen", "leistungen"),
        ("services", "dienstleistungen", "leistungen"),
        "services.qmd",
        "Dienstleistungen",
    ),
    (
        ("contact", "kontakt"),
        ("contact", "kontakt"),
        "contact.qmd",
        "Kontakt",
    ),
    (
        ("impressum", "imprint", "legal-notice"),
        ("impressum", "imprint"),
        "impressum.qmd",
        None,
    ),
    (
        ("datenschutz", "datenschutzerklaerung", "privacy"),
        ("datenschutz", "privacy"),
        "datenschutz.qmd",
        None,
    ),
]


def detect_page_file(slug: str, title: str) -> tuple[str, str | None]:
    """Return (output_filename, navbar_label_or_None) for a WordPress page."""
    slug_lower = slug.lower().strip()
    title_lower = title.lower()

    # An empty slug (WordPress sometimes uses "" for the static front page)
    # maps directly to the home page.
    if slug_lower == "":
        return "index.qmd", "Startseite"

    for slug_kws, title_kws, filename, label in _PAGE_RULES:
        slug_match = any(kw and kw in slug_lower for kw in slug_kws)
        title_match = any(kw and kw in title_lower for kw in title_kws)
        if slug_match or title_match:
            return filename, label

    # Fallback: use slug as filename
    return f"{slug_lower}.qmd", title


# ---------------------------------------------------------------------------
# YAML frontmatter helpers
# ---------------------------------------------------------------------------


def _frontmatter(data: dict[str, Any]) -> str:
    """Serialise *data* as a YAML frontmatter block."""
    return "---\n" + yaml.dump(data, allow_unicode=True, default_flow_style=False) + "---\n"


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def generate_site(
    output_dir: str,
    parsed: dict[str, Any],
    site_url: str = "",
    github_org: str = "your-org",
    repo: str = "your-repo",
    contact_email: str = "info@example.com",
    download_media: bool = False,
) -> list[str]:
    """Generate a complete Quarto site in *output_dir* from *parsed* WXR data.

    When *download_media* is ``True`` the media attachments listed in
    ``parsed["attachments"]`` are fetched from their original WordPress URLs
    and stored under ``assets/images/`` in the output directory.  All
    occurrences of those URLs in page/post content are rewritten to
    depth-correct relative paths so images render correctly in the
    generated site.

    Returns a list of paths that were written (relative to *output_dir*).
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    site_title = parsed.get("site_title") or "My Website"
    site_description = parsed.get("site_description") or ""
    if not site_url:
        site_url = parsed.get("site_url") or "https://example.github.io"

    year = date.today().year
    written: list[str] = []

    # -----------------------------------------------------------------------
    # Download media attachments (optional)
    # -----------------------------------------------------------------------
    # filename_map: {original_url: bare_filename}  (populated only when
    # download_media is True and at least one download succeeds)
    filename_map: dict[str, str] = {}
    if download_media:
        filename_map = download_attachments(
            parsed.get("attachments", []),
            out / "assets" / "images",
        )
        for filename in filename_map.values():
            written.append(f"assets/images/{filename}")

    def _url_map_for_depth(depth: int) -> dict[str, str]:
        """Return a URL-rewrite map for a content file *depth* dirs from root.

        depth=0 → root-level page  (assets/images/foo.jpg)
        depth=3 → blog post        (../../../assets/images/foo.jpg)
        """
        if not filename_map:
            return {}
        prefix = "../" * depth + "assets/images/"
        return {orig: prefix + fname for orig, fname in filename_map.items()}

    # -----------------------------------------------------------------------
    # Categorise items
    # -----------------------------------------------------------------------
    pages: list[dict[str, Any]] = []
    posts: list[dict[str, Any]] = []

    for item in parsed.get("items", []):
        if item["type"] == "post":
            posts.append(item)
        elif item["type"] == "page":
            pages.append(item)

    # -----------------------------------------------------------------------
    # Navbar left links (pages only, excluding footer-only pages)
    # -----------------------------------------------------------------------
    navbar_entries: list[tuple[str, str]] = []  # (label, href)
    page_file_map: dict[str, str] = {}  # slug → output filename

    # Always ensure home is first
    has_home = False
    contact_qmd_override = False
    datenschutz_qmd_override = False
    impressum_qmd_override = False

    for page in pages:
        filename, label = detect_page_file(page["slug"], page["title"])
        page_file_map[page["slug"]] = filename
        if filename == "index.qmd":
            has_home = True
        if filename == "contact.qmd":
            contact_qmd_override = True
        if filename == "datenschutz.qmd":
            datenschutz_qmd_override = True
        if filename == "impressum.qmd":
            impressum_qmd_override = True
        if label is not None:
            navbar_entries.append((label, filename))

    # Ensure Startseite is first in navbar
    navbar_entries.sort(key=lambda e: (e[1] != "index.qmd", e[0]))

    # Add Blog link if there are posts
    if posts:
        navbar_entries.append(("Blog", "blog/index.qmd"))

    navbar_left = "\n".join(
        f'      - text: "{label}"\n        href: {href}'
        for label, href in navbar_entries
    )

    # -----------------------------------------------------------------------
    # _quarto.yml
    # -----------------------------------------------------------------------
    quarto_yml_content = QUARTO_YML.format(
        site_title=site_title,
        site_description=site_description,
        site_url=site_url.rstrip("/"),
        navbar_left=navbar_left,
        contact_email=contact_email,
        year=year,
    )
    _write(out / "_quarto.yml", quarto_yml_content)
    written.append("_quarto.yml")

    # -----------------------------------------------------------------------
    # custom.scss
    # -----------------------------------------------------------------------
    _write(out / "custom.scss", CUSTOM_SCSS)
    written.append("custom.scss")

    # -----------------------------------------------------------------------
    # .gitignore
    # -----------------------------------------------------------------------
    _write(out / ".gitignore", GITIGNORE)
    written.append(".gitignore")

    # -----------------------------------------------------------------------
    # .github/workflows/publish.yml
    # -----------------------------------------------------------------------
    _write(out / ".github" / "workflows" / "publish.yml", PUBLISH_YML)
    written.append(".github/workflows/publish.yml")

    # -----------------------------------------------------------------------
    # Pages
    # -----------------------------------------------------------------------
    for page in pages:
        filename, _label = detect_page_file(page["slug"], page["title"])
        rel_path = filename

        if filename == "contact.qmd":
            # Use the static Formspree template instead of WP content
            _write(out / filename, CONTACT_QMD)
        elif filename == "datenschutz.qmd":
            _write(out / filename, DATENSCHUTZ_QMD)
        else:
            content_html = rewrite_media_urls(page["content_html"], _url_map_for_depth(0))
            excerpt_html = rewrite_media_urls(page["excerpt_html"], _url_map_for_depth(0))
            md_body = convert_html_to_markdown(content_html)
            fm: dict[str, Any] = {"title": page["title"]}
            description = make_description(excerpt_html, content_html)
            if description:
                fm["description"] = description
            if filename == "index.qmd":
                fm["page-layout"] = "full"
                fm["toc"] = False
            content = _frontmatter(fm) + "\n" + md_body + "\n"
            _write(out / filename, content)

        written.append(rel_path)

    # If no home page was found in XML, create a minimal index.qmd
    if not has_home:
        fm = {
            "title": site_title,
            "description": site_description,
            "page-layout": "full",
            "toc": False,
        }
        _write(out / "index.qmd", _frontmatter(fm) + "\n" + site_description + "\n")
        written.append("index.qmd")

    # Ensure impressum.qmd exists (even if not in XML)
    if not impressum_qmd_override:
        fm = {"title": "Impressum"}
        _write(
            out / "impressum.qmd",
            _frontmatter(fm) + "\nAngaben gemäß § 5 TMG\n\n*Hier Impressum eintragen.*\n",
        )
        written.append("impressum.qmd")

    # Ensure datenschutz.qmd exists
    if not datenschutz_qmd_override:
        _write(out / "datenschutz.qmd", DATENSCHUTZ_QMD)
        written.append("datenschutz.qmd")

    # Ensure contact.qmd exists
    if not contact_qmd_override:
        _write(out / "contact.qmd", CONTACT_QMD)
        written.append("contact.qmd")

    # -----------------------------------------------------------------------
    # Blog
    # -----------------------------------------------------------------------
    if posts:
        _write(out / "blog" / "index.qmd", BLOG_INDEX_QMD)
        written.append("blog/index.qmd")

        for post in posts:
            # Rewrite media URLs before generating description and body so
            # both consistently use local paths.
            content_html = rewrite_media_urls(post["content_html"], _url_map_for_depth(3))
            excerpt_html = rewrite_media_urls(post["excerpt_html"], _url_map_for_depth(3))
            description = make_description(excerpt_html, content_html)
            fm = {
                "title": post["title"],
                "date": post["date"],
            }
            if description:
                fm["description"] = description
            if post["categories"]:
                fm["categories"] = post["categories"]
            if post["author"]:
                fm["author"] = post["author"]

            md_body = convert_html_to_markdown(content_html)
            content = _frontmatter(fm) + "\n" + md_body + "\n"
            post_path = out / "blog" / "posts" / post["slug"] / "index.qmd"
            _write(post_path, content)
            written.append(f"blog/posts/{post['slug']}/index.qmd")

    # -----------------------------------------------------------------------
    # README.md for the generated repo
    # -----------------------------------------------------------------------
    readme = REPO_README.format(
        site_title=site_title,
        site_description=site_description,
        github_org=github_org,
        repo=repo,
    )
    _write(out / "README.md", readme)
    written.append("README.md")

    return written
