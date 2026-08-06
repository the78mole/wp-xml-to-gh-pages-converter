"""Tests for the Quarto site generator."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from wp2quarto.generator import detect_page_file, generate_site
from wp2quarto.parser import parse_wordpress_xml

from .fixtures import SAMPLE_WXR


@pytest.fixture()
def wxr_path(tmp_path: Path) -> Path:
    p = tmp_path / "test.xml"
    p.write_text(SAMPLE_WXR, encoding="utf-8")
    return p


@pytest.fixture()
def generated(tmp_path: Path, wxr_path: Path) -> tuple[Path, list[str]]:
    parsed = parse_wordpress_xml(str(wxr_path))
    out = tmp_path / "output"
    written = generate_site(
        output_dir=str(out),
        parsed=parsed,
        site_url="https://testorg.github.io/testrepo",
        github_org="testorg",
        repo="testrepo",
        contact_email="test@example.com",
    )
    return out, written


# ---------------------------------------------------------------------------
# detect_page_file
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("slug", "title", "expected_file"),
    [
        ("home", "Home", "index.qmd"),
        ("startseite", "Startseite", "index.qmd"),
        ("about", "About", "about.qmd"),
        ("ueber-uns", "Über uns", "about.qmd"),
        ("kontakt", "Kontakt", "contact.qmd"),
        ("impressum", "Impressum", "impressum.qmd"),
        ("datenschutz", "Datenschutz", "datenschutz.qmd"),
        ("privacy-policy", "Privacy", "datenschutz.qmd"),
        ("services", "Services", "services.qmd"),
        ("my-custom-page", "My Custom Page", "my-custom-page.qmd"),
    ],
)
def test_detect_page_file(slug: str, title: str, expected_file: str) -> None:
    filename, _ = detect_page_file(slug, title)
    assert filename == expected_file


# ---------------------------------------------------------------------------
# generate_site
# ---------------------------------------------------------------------------


def test_quarto_yml_created(generated: tuple[Path, list[str]]) -> None:
    out, written = generated
    assert "_quarto.yml" in written
    quarto_yml = (out / "_quarto.yml").read_text(encoding="utf-8")
    assert "Test Blog" in quarto_yml
    assert "lang: de" in quarto_yml
    # lang must NOT appear directly under website:
    lines = quarto_yml.splitlines()
    in_website = False
    for line in lines:
        if line.startswith("website:"):
            in_website = True
        elif not line.startswith(" ") and not line.startswith("\t"):
            in_website = False
        if in_website and line.strip().startswith("lang:"):
            pytest.fail("'lang:' found under 'website:' – should be under 'format.html'")


def test_custom_scss_created(generated: tuple[Path, list[str]]) -> None:
    out, written = generated
    assert "custom.scss" in written
    assert (out / "custom.scss").exists()


def test_github_actions_workflow(generated: tuple[Path, list[str]]) -> None:
    out, written = generated
    assert ".github/workflows/publish.yml" in written
    yml = (out / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
    assert "actions/upload-pages-artifact" in yml
    assert "actions/deploy-pages" in yml
    # Must NOT use gh-pages branch push strategy
    assert "gh-pages" not in yml


def test_index_qmd_created(generated: tuple[Path, list[str]]) -> None:
    out, _ = generated
    assert (out / "index.qmd").exists()


def test_blog_index_created(generated: tuple[Path, list[str]]) -> None:
    out, written = generated
    assert "blog/index.qmd" in written
    blog_idx = (out / "blog" / "index.qmd").read_text(encoding="utf-8")
    assert "listing:" in blog_idx
    assert "contents: posts" in blog_idx


def test_blog_posts_created(generated: tuple[Path, list[str]]) -> None:
    out, written = generated
    assert "blog/posts/my-first-post/index.qmd" in written
    assert "blog/posts/second-post/index.qmd" in written


def test_post_frontmatter(generated: tuple[Path, list[str]]) -> None:
    out, _ = generated
    post_qmd = (out / "blog" / "posts" / "my-first-post" / "index.qmd").read_text(
        encoding="utf-8"
    )
    assert "title:" in post_qmd
    assert "date:" in post_qmd
    assert "My First Post" in post_qmd


def test_gutenberg_comments_not_in_output(generated: tuple[Path, list[str]]) -> None:
    out, _ = generated
    post_qmd = (out / "blog" / "posts" / "my-first-post" / "index.qmd").read_text(
        encoding="utf-8"
    )
    assert "wp:paragraph" not in post_qmd


def test_contact_qmd_uses_formspree(generated: tuple[Path, list[str]]) -> None:
    out, _ = generated
    contact = (out / "contact.qmd").read_text(encoding="utf-8")
    assert "https://formspree.io/f/" in contact
    assert "YOUR_FORM_ID" in contact


def test_datenschutz_references_github_pages(generated: tuple[Path, list[str]]) -> None:
    out, _ = generated
    datenschutz = (out / "datenschutz.qmd").read_text(encoding="utf-8")
    assert "GitHub Pages" in datenschutz


def test_impressum_created(generated: tuple[Path, list[str]]) -> None:
    out, _ = generated
    assert (out / "impressum.qmd").exists()


def test_gitignore_created(generated: tuple[Path, list[str]]) -> None:
    out, written = generated
    assert ".gitignore" in written
    gitignore = (out / ".gitignore").read_text(encoding="utf-8")
    assert "_site/" in gitignore
    assert ".quarto/" in gitignore


def test_readme_created(generated: tuple[Path, list[str]]) -> None:
    out, written = generated
    assert "README.md" in written
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert "GitHub Pages" in readme
    assert "Formspree" in readme
    assert "testorg" in readme
    assert "testrepo" in readme


# ---------------------------------------------------------------------------
# Media URL rewriting (download_media=True, HTTP mocked)
# ---------------------------------------------------------------------------

_IMG_URL = "https://testblog.example.com/wp-content/uploads/2024/01/some-image.jpg"
_IMG_BYTES = b"\xff\xd8\xff\xe0fake-jpeg"


def _mock_urlopen(url: str) -> MagicMock:
    from unittest.mock import MagicMock

    response = MagicMock()
    response.read.return_value = _IMG_BYTES
    cm = MagicMock()
    cm.__enter__ = MagicMock(return_value=response)
    cm.__exit__ = MagicMock(return_value=False)
    return cm


@pytest.fixture()
def generated_with_media(tmp_path: Path, wxr_path: Path) -> tuple[Path, list[str]]:
    from unittest.mock import patch

    parsed = parse_wordpress_xml(str(wxr_path))
    out = tmp_path / "output"
    with patch("wp2quarto.downloader.urllib.request.urlopen", side_effect=_mock_urlopen):
        written = generate_site(
            output_dir=str(out),
            parsed=parsed,
            site_url="https://testorg.github.io/testrepo",
            github_org="testorg",
            repo="testrepo",
            contact_email="test@example.com",
            download_media=True,
        )
    return out, written


def test_media_asset_downloaded(generated_with_media: tuple[Path, list[str]]) -> None:
    out, written = generated_with_media
    assert (out / "assets" / "images" / "some-image.jpg").read_bytes() == _IMG_BYTES
    assert "assets/images/some-image.jpg" in written


def test_post_image_url_rewritten(generated_with_media: tuple[Path, list[str]]) -> None:
    out, _ = generated_with_media
    post_qmd = (out / "blog" / "posts" / "second-post" / "index.qmd").read_text(encoding="utf-8")
    # Original WordPress URL must be gone
    assert "testblog.example.com/wp-content/uploads" not in post_qmd
    # Relative path for depth-3 file (blog/posts/{slug}/index.qmd)
    assert "../../../assets/images/some-image.jpg" in post_qmd


def test_original_url_untouched_without_download(generated: tuple[Path, list[str]]) -> None:
    """Without download_media, the original URL is preserved verbatim."""
    out, _ = generated
    post_qmd = (out / "blog" / "posts" / "second-post" / "index.qmd").read_text(encoding="utf-8")
    assert _IMG_URL in post_qmd
