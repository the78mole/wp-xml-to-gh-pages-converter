"""Tests for the media downloader."""

from __future__ import annotations

import io
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from wp2quarto.downloader import download_attachments

_ATTACHMENT_URL = "https://testblog.example.com/wp-content/uploads/2024/01/photo.jpg"
_ATTACHMENT_BYTES = b"\xff\xd8\xff\xe0fake-jpeg-bytes"


def _mock_urlopen(url: str) -> MagicMock:
    """Return a context-manager mock that yields fake image bytes."""
    response = MagicMock()
    response.read.return_value = _ATTACHMENT_BYTES
    cm = MagicMock()
    cm.__enter__ = MagicMock(return_value=response)
    cm.__exit__ = MagicMock(return_value=False)
    return cm


def test_download_creates_file(tmp_path: Path) -> None:
    attachments = [{"slug": "photo", "title": "Photo", "url": _ATTACHMENT_URL, "description": ""}]
    assets_dir = tmp_path / "assets" / "images"

    with patch("wp2quarto.downloader.urllib.request.urlopen", side_effect=_mock_urlopen):
        url_map = download_attachments(attachments, assets_dir)

    assert _ATTACHMENT_URL in url_map
    assert url_map[_ATTACHMENT_URL] == "photo.jpg"
    assert (assets_dir / "photo.jpg").read_bytes() == _ATTACHMENT_BYTES


def test_download_creates_assets_dir(tmp_path: Path) -> None:
    attachments = [{"slug": "photo", "title": "Photo", "url": _ATTACHMENT_URL, "description": ""}]
    assets_dir = tmp_path / "does" / "not" / "exist"

    with patch("wp2quarto.downloader.urllib.request.urlopen", side_effect=_mock_urlopen):
        download_attachments(attachments, assets_dir)

    assert assets_dir.is_dir()


def test_download_skips_on_error(tmp_path: Path) -> None:
    attachments = [{"slug": "photo", "title": "Photo", "url": _ATTACHMENT_URL, "description": ""}]
    assets_dir = tmp_path / "assets" / "images"

    with patch(
        "wp2quarto.downloader.urllib.request.urlopen",
        side_effect=OSError("connection refused"),
    ):
        url_map = download_attachments(attachments, assets_dir)

    assert url_map == {}
    assert not (assets_dir / "photo.jpg").exists()


def test_download_skips_missing_url(tmp_path: Path) -> None:
    attachments = [{"slug": "photo", "title": "Photo", "url": "", "description": ""}]
    assets_dir = tmp_path / "assets" / "images"

    with patch("wp2quarto.downloader.urllib.request.urlopen") as mock_open:
        url_map = download_attachments(attachments, assets_dir)

    mock_open.assert_not_called()
    assert url_map == {}


def test_download_empty_list(tmp_path: Path) -> None:
    assets_dir = tmp_path / "assets" / "images"
    url_map = download_attachments([], assets_dir)
    assert url_map == {}


def test_download_skips_error_logs_to_console(tmp_path: Path) -> None:
    attachments = [{"slug": "photo", "title": "Photo", "url": _ATTACHMENT_URL, "description": ""}]
    assets_dir = tmp_path / "assets" / "images"
    console = MagicMock()

    with patch(
        "wp2quarto.downloader.urllib.request.urlopen",
        side_effect=OSError("timeout"),
    ):
        download_attachments(attachments, assets_dir, console=console)

    console.print.assert_called_once()
    assert "timeout" in console.print.call_args[0][0]


def test_download_multiple_attachments(tmp_path: Path) -> None:
    url2 = "https://testblog.example.com/wp-content/uploads/2024/02/banner.png"
    attachments = [
        {"slug": "photo", "title": "Photo", "url": _ATTACHMENT_URL, "description": ""},
        {"slug": "banner", "title": "Banner", "url": url2, "description": ""},
    ]
    assets_dir = tmp_path / "assets" / "images"

    with patch("wp2quarto.downloader.urllib.request.urlopen", side_effect=_mock_urlopen):
        url_map = download_attachments(attachments, assets_dir)

    assert url_map[_ATTACHMENT_URL] == "photo.jpg"
    assert url_map[url2] == "banner.png"
    assert (assets_dir / "photo.jpg").exists()
    assert (assets_dir / "banner.png").exists()
