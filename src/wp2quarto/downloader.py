"""Media downloader for wp2quarto."""

from __future__ import annotations

import urllib.error
import urllib.request
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlparse

if TYPE_CHECKING:
    from rich.console import Console


def download_attachments(
    attachments: list[dict[str, Any]],
    assets_dir: Path,
    *,
    console: Console | None = None,
) -> dict[str, str]:
    """Download attachment media files to *assets_dir*.

    Returns a mapping ``{original_url: local_filename}`` for each
    successfully downloaded file, where *local_filename* is the bare
    filename stored under *assets_dir*.

    Failed downloads are skipped with an optional warning printed to
    *console*; they are not included in the returned mapping.
    """
    assets_dir.mkdir(parents=True, exist_ok=True)
    url_map: dict[str, str] = {}

    for att in attachments:
        url = att.get("url", "").strip()
        if not url:
            continue
        filename = Path(urlparse(url).path).name
        if not filename:
            continue
        dest = assets_dir / filename
        try:
            with urllib.request.urlopen(url) as response:  # noqa: S310
                dest.write_bytes(response.read())
            url_map[url] = filename
        except (urllib.error.URLError, urllib.error.HTTPError, OSError) as exc:
            if console:
                console.print(f"[yellow]⚠ Skipped {url}: {exc}[/]")

    return url_map
