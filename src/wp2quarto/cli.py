"""Click CLI for wp2quarto."""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.tree import Tree

from .generator import generate_site
from .parser import parse_wordpress_xml

console = Console()


@click.group()
@click.version_option()
def main() -> None:
    """wp2quarto – Convert WordPress export XML to a Quarto GitHub Pages site."""


@main.command()
@click.argument("xml_file", type=click.Path(exists=True, dir_okay=False))
@click.option("--output", "-o", default="./output", show_default=True,
              help="Output directory for the generated Quarto site.")
@click.option("--site-url", default="", show_default=True,
              help="Public URL of the site (overrides value from XML).")
@click.option("--github-org", default="your-org", show_default=True,
              help="GitHub organisation or user (used in README SSH instructions).")
@click.option("--repo", default="your-repo", show_default=True,
              help="Repository name (used in README SSH instructions).")
@click.option("--contact-email", default="info@example.com", show_default=True,
              help="Contact e-mail shown in the navbar.")
@click.option("--download-media", is_flag=True, default=False,
              help="Download media attachments from the original WordPress site into assets/images/.")
def convert(
    xml_file: str,
    output: str,
    site_url: str,
    github_org: str,
    repo: str,
    contact_email: str,
    download_media: bool,
) -> None:
    """Convert XML_FILE (WordPress WXR export) into a Quarto site."""
    console.print(Panel(
        f"[bold cyan]wp2quarto[/] – converting [green]{xml_file}[/]",
        expand=False,
    ))

    # 1. Parse
    console.print("[yellow]→[/] Parsing WordPress XML …")
    try:
        parsed = parse_wordpress_xml(xml_file)
    except Exception as exc:  # noqa: BLE001
        console.print(f"[bold red]✗ Failed to parse XML:[/] {exc}")
        sys.exit(1)

    items = parsed.get("items", [])
    pages = [i for i in items if i["type"] == "page"]
    posts = [i for i in items if i["type"] == "post"]
    attachments = parsed.get("attachments", [])
    console.print(
        f"  [dim]Site:[/] {parsed['site_title']!r}  "
        f"[dim]Pages:[/] {len(pages)}  "
        f"[dim]Posts:[/] {len(posts)}  "
        f"[dim]Media:[/] {len(attachments)}"
    )

    # 2. Generate
    console.print("[yellow]→[/] Generating Quarto site …")
    try:
        written = generate_site(
            output_dir=output,
            parsed=parsed,
            site_url=site_url,
            github_org=github_org,
            repo=repo,
            contact_email=contact_email,
            download_media=download_media,
        )
    except Exception as exc:  # noqa: BLE001
        console.print(f"[bold red]✗ Generation failed:[/] {exc}")
        sys.exit(1)

    # 3. Print file tree
    tree = Tree(f"[bold]{output}[/]")
    _build_tree(tree, written)
    console.print(tree)

    console.print(f"\n[bold green]✓ Done![/] {len(written)} files written to [cyan]{output}[/]\n")

    # 4. Next steps
    console.print(Panel(
        _next_steps(output, github_org, repo),
        title="[bold]Next steps[/]",
        expand=False,
    ))


def _build_tree(tree: Tree, paths: list[str]) -> None:
    """Build a rich Tree from a list of relative paths."""
    nodes: dict[str, Tree] = {"": tree}
    for path in sorted(paths):
        parts = Path(path).parts
        parent_key = ""
        for i, part in enumerate(parts):
            key = "/".join(parts[: i + 1])
            if key not in nodes:
                nodes[key] = nodes[parent_key].add(
                    f"[green]{part}[/]" if i == len(parts) - 1 else f"[blue]{part}/[/]"
                )
            parent_key = key


def _next_steps(output: str, github_org: str, repo: str) -> str:
    return f"""\
1. [bold]Review[/] the generated files in [cyan]{output}/[/]
2. [bold]Create[/] a new GitHub repository: [cyan]https://github.com/new[/]
3. [bold]Push[/] (use SSH remote to allow workflow files):
   [dim]cd {output}
   git init && git add .
   git commit -m "Initial Quarto site"
   git remote add origin git@github.com:{github_org}/{repo}.git
   git push -u origin main[/]
4. [bold]Enable GitHub Pages:[/] Settings → Pages → Source: [cyan]GitHub Actions[/]
5. [bold]Enter Formspree ID[/] in [cyan]contact.qmd[/] (replace YOUR_FORM_ID)
"""
