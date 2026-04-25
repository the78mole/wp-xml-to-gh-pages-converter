# wp-xml-to-gh-pages-converter

A Python CLI tool (`wp2quarto`) that automatically converts a WordPress WXR export file into a complete [Quarto](https://quarto.org/) website ready for deployment to **GitHub Pages**.

## Features

- 🔄 Parses WordPress XML export (WXR) files
- 📝 Converts WordPress HTML content (including Gutenberg blocks) to clean Markdown
- 🗂️ Automatically detects page types (Home, About, Contact, Impressum, Datenschutz, …)
- 📰 Generates a blog listing with all published posts
- 📋 Generates ready-to-use GitHub Actions workflow (`publish.yml`) using `upload-pages-artifact` + `deploy-pages` (no `gh-pages` branch needed)
- 📬 Creates a static contact form via [Formspree](https://formspree.io)
- 🛡️ Generates a GDPR-compliant Datenschutzerklärung for GitHub Pages static hosting
- 📖 Generates a project README with setup instructions

## Installation

Requires Python ≥ 3.11 and [uv](https://docs.astral.sh/uv/).

```bash
# Clone the repo
git clone https://github.com/the78mole/wp-xml-to-gh-pages-converter.git
cd wp-xml-to-gh-pages-converter

# Run directly with uv (no install needed)
uv run wp2quarto --help

# Or install in a virtual env
uv venv && source .venv/bin/activate
uv pip install -e .
```

## Usage

```bash
wp2quarto convert <wordpress-export.xml> \
  --output ./output \
  --site-url https://your-org.github.io/your-repo \
  --github-org your-org \
  --repo your-repo \
  --contact-email hello@example.com
```

### Options

| Option | Default | Description |
|---|---|---|
| `--output` | `./output` | Output directory for the generated site |
| `--site-url` | *(from XML)* | Public URL of the site |
| `--github-org` | `your-org` | GitHub organisation/user for README SSH instructions |
| `--repo` | `your-repo` | Repository name |
| `--contact-email` | `info@example.com` | E-mail shown in the navbar |
| `--download-media` | *(off)* | Download media attachments from the original WordPress site into `assets/images/` and rewrite image URLs in the generated content |

## Generated Structure

```
output/
├── _quarto.yml          # Quarto project config (lang: de under format.html)
├── custom.scss          # Customisable colour scheme
├── index.qmd            # Home page
├── about.qmd            # About page (if found in XML)
├── services.qmd         # Services page (if found in XML)
├── contact.qmd          # Static Formspree contact form
├── impressum.qmd        # Legal notice
├── datenschutz.qmd      # GDPR privacy notice (GitHub Pages / Formspree)
├── .gitignore
├── README.md            # Setup instructions for the generated repo
├── blog/
│   ├── index.qmd        # Blog listing
│   └── posts/
│       └── <slug>/
│           └── index.qmd
└── .github/
    └── workflows/
        └── publish.yml  # GitHub Actions: build + deploy to GitHub Pages
```

## After Generation

1. Create a new GitHub repository.
2. **Enable GitHub Pages**: Settings → Pages → Source: **GitHub Actions**.
3. Push using SSH (HTTPS token often lacks the `workflow` scope):
   ```bash
   cd output
   git init && git add .
   git commit -m "Initial Quarto site"
   git remote add origin git@github.com:your-org/your-repo.git
   git push -u origin main
   ```
4. Replace `YOUR_FORM_ID` in `contact.qmd` with your [Formspree](https://formspree.io) form ID.

## Development

```bash
# Install with dev dependencies
uv pip install -e .
pip install pytest

# Run tests
python -m pytest tests/ -v
```

## License

MIT – see [LICENSE](LICENSE).
