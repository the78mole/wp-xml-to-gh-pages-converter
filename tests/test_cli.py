"""Tests for the Click CLI."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from wp2quarto.cli import main

from .fixtures import SAMPLE_WXR


def test_cli_convert_basic(tmp_path: Path) -> None:
    xml_file = tmp_path / "test.xml"
    xml_file.write_text(SAMPLE_WXR, encoding="utf-8")
    out_dir = tmp_path / "out"

    runner = CliRunner()
    result = runner.invoke(
        main,
        ["convert", str(xml_file), "--output", str(out_dir)],
    )
    assert result.exit_code == 0, result.output
    assert (out_dir / "_quarto.yml").exists()
    assert (out_dir / "index.qmd").exists()


def test_cli_convert_with_options(tmp_path: Path) -> None:
    xml_file = tmp_path / "test.xml"
    xml_file.write_text(SAMPLE_WXR, encoding="utf-8")
    out_dir = tmp_path / "out"

    runner = CliRunner()
    result = runner.invoke(
        main,
        [
            "convert",
            str(xml_file),
            "--output", str(out_dir),
            "--site-url", "https://myorg.github.io/myrepo",
            "--github-org", "myorg",
            "--repo", "myrepo",
            "--contact-email", "hello@example.com",
        ],
    )
    assert result.exit_code == 0, result.output
    quarto_yml = (out_dir / "_quarto.yml").read_text(encoding="utf-8")
    assert "https://myorg.github.io/myrepo" in quarto_yml
    assert "hello@example.com" in quarto_yml


def test_cli_missing_xml(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        main,
        ["convert", str(tmp_path / "nonexistent.xml")],
    )
    assert result.exit_code != 0


def test_cli_version() -> None:
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output
