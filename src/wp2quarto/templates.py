"""Quarto/YAML/Markdown templates for wp2quarto."""

from __future__ import annotations

# ---------------------------------------------------------------------------
# _quarto.yml
# ---------------------------------------------------------------------------

QUARTO_YML = """\
project:
  type: website
  output-dir: _site

website:
  title: "{site_title}"
  description: "{site_description}"
  site-url: "{site_url}"
  favicon: "assets/favicon.ico"

  navbar:
    logo: "assets/logo.svg"
    logo-alt: "{site_title} Logo"
    title: false
    left:
{navbar_left}
    right:
      - icon: envelope
        href: "mailto:{contact_email}"

  page-footer:
    left: "© {year} {site_title}"
    right:
      - text: "Impressum"
        href: impressum.qmd
      - text: "Datenschutz"
        href: datenschutz.qmd

  open-graph:
    locale: de_DE
    site-name: "{site_title}"

format:
  html:
    theme:
      light: [flatly, custom.scss]
    css: custom.scss
    toc: false
    lang: de
    link-external-newwindow: true
    smooth-scroll: true

execute:
  freeze: auto
"""

# ---------------------------------------------------------------------------
# custom.scss
# ---------------------------------------------------------------------------

CUSTOM_SCSS = """\
/*-- scss:defaults --*/

// Primary brand colour – adjust as needed
$primary: #2c7be5;
$link-color: $primary;

// Body
$body-bg: #ffffff;
$body-color: #212529;

// Navbar
$navbar-bg: #1a1a2e;
$navbar-fg: #ffffff;

/*-- scss:rules --*/

.navbar-brand img {
  max-height: 40px;
}

footer.page-footer {
  border-top: 1px solid #dee2e6;
  padding-top: 1rem;
}
"""

# ---------------------------------------------------------------------------
# publish.yml (GitHub Actions)
# ---------------------------------------------------------------------------

PUBLISH_YML = """\
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: "pages-${{ github.ref }}"
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: quarto-dev/quarto-actions/setup@v2
        with:
          version: "1.6.40"
      - run: quarto render

      - name: Upload Pages artifact
        if: github.ref == 'refs/heads/main'
        uses: actions/upload-pages-artifact@v3
        with:
          path: "_site"

      - name: Upload PR preview artifact
        if: github.event_name == 'pull_request'
        uses: actions/upload-artifact@v4
        with:
          name: "pr-preview-${{ github.event.pull_request.number }}"
          path: "_site"
          retention-days: 7

  deploy:
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/deploy-pages@v4
        id: deployment
"""

# ---------------------------------------------------------------------------
# blog/index.qmd
# ---------------------------------------------------------------------------

BLOG_INDEX_QMD = """\
---
title: "Blog"
listing:
  contents: posts
  sort: "date desc"
  type: default
  categories: true
  fields: [date, title, description, categories, reading-time]
page-layout: full
toc: false
---
"""

# ---------------------------------------------------------------------------
# .gitignore
# ---------------------------------------------------------------------------

GITIGNORE = """\
_site/
.quarto/
*.xml
"""

# ---------------------------------------------------------------------------
# contact.qmd  (static Formspree form)
# ---------------------------------------------------------------------------

CONTACT_QMD = """\
---
title: "Kontakt"
---

Haben Sie Fragen oder Anliegen? Schreiben Sie uns gerne!

> **Hinweis:** Ersetzen Sie `YOUR_FORM_ID` in der Formular-Action durch Ihre
> echte [Formspree](https://formspree.io)-ID, bevor Sie die Seite veröffentlichen.

```{=html}
<form action="https://formspree.io/f/YOUR_FORM_ID" method="POST" style="max-width:520px">
  <div style="margin-bottom:1rem">
    <label for="name">Name</label><br>
    <input type="text" id="name" name="name" required
           style="width:100%;padding:.5rem;border:1px solid #ced4da;border-radius:.25rem">
  </div>
  <div style="margin-bottom:1rem">
    <label for="email">E-Mail</label><br>
    <input type="email" id="email" name="_replyto" required
           style="width:100%;padding:.5rem;border:1px solid #ced4da;border-radius:.25rem">
  </div>
  <div style="margin-bottom:1rem">
    <label for="message">Nachricht</label><br>
    <textarea id="message" name="message" rows="5" required
              style="width:100%;padding:.5rem;border:1px solid #ced4da;border-radius:.25rem"></textarea>
  </div>
  <button type="submit"
          style="padding:.5rem 1.5rem;background:#2c7be5;color:#fff;border:none;border-radius:.25rem;cursor:pointer">
    Absenden
  </button>
</form>
```
"""

# ---------------------------------------------------------------------------
# datenschutz.qmd  (GDPR notice for GitHub Pages static site)
# ---------------------------------------------------------------------------

DATENSCHUTZ_QMD = """\
---
title: "Datenschutzerklärung"
---

## 1. Verantwortlicher

Der Verantwortliche im Sinne der Datenschutz-Grundverordnung (DSGVO) ist der
Betreiber dieser Website. Kontaktdaten entnehmen Sie bitte der Impressumsseite.

## 2. Hosting – GitHub Pages

Diese Website wird über **GitHub Pages** (GitHub, Inc., 88 Colin P. Kelly Jr. St.,
San Francisco, CA 94107, USA) bereitgestellt. Wenn Sie diese Website aufrufen,
verarbeitet GitHub automatisch Zugriffsdaten in sogenannten **Server-Log-Dateien**:

- IP-Adresse des anfragenden Geräts
- Datum und Uhrzeit der Anfrage
- Name und URL der abgerufenen Datei
- Verwendeter Browser und Betriebssystem
- HTTP-Statuscode

Die Verarbeitung erfolgt gemäß Art. 6 Abs. 1 lit. f DSGVO (berechtigte Interessen
an einem sicheren und stabilen Betrieb). Weitere Informationen finden Sie in der
[Datenschutzerklärung von GitHub](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

## 3. Kontaktformular – Formspree

Das Kontaktformular auf dieser Website wird über den Dienst **Formspree**
(Formspree, Inc.) verarbeitet. Wenn Sie das Formular absenden, werden die von
Ihnen eingegebenen Daten (Name, E-Mail-Adresse, Nachricht) an Formspree
übertragen und von dort an den Betreiber weitergeleitet.

Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO (Vertragsanbahnung) bzw.
Art. 6 Abs. 1 lit. a DSGVO (Einwilligung). Die Daten werden nur zur Bearbeitung
Ihrer Anfrage verwendet. Weitere Informationen:
[https://formspree.io/legal/privacy-policy](https://formspree.io/legal/privacy-policy)

## 4. Cookies und Tracking

Diese Website verwendet **keine** Cookies und kein Tracking. Als vollständig
statische Website werden keine personenbezogenen Daten durch den Betreiber
gespeichert oder analysiert.

## 5. Ihre Rechte

Nach der DSGVO stehen Ihnen folgende Rechte zu:

- **Auskunft** (Art. 15 DSGVO)
- **Berichtigung** (Art. 16 DSGVO)
- **Löschung** (Art. 17 DSGVO)
- **Einschränkung der Verarbeitung** (Art. 18 DSGVO)
- **Datenübertragbarkeit** (Art. 20 DSGVO)
- **Widerspruch** (Art. 21 DSGVO)

Zur Ausübung Ihrer Rechte wenden Sie sich bitte an den oben genannten
Verantwortlichen.

## 6. Aufsichtsbehörde

Sie haben das Recht, sich bei einer Datenschutz-Aufsichtsbehörde zu beschweren.
Die zuständige Behörde richtet sich nach Ihrem Wohnsitz oder dem Sitz des
Verantwortlichen.
"""

# ---------------------------------------------------------------------------
# README.md for the generated repository
# ---------------------------------------------------------------------------

REPO_README = """\
# {site_title}

{site_description}

Diese Website wurde mit [Quarto](https://quarto.org/) erstellt und wird über
**GitHub Pages** bereitgestellt.

---

## GitHub Pages aktivieren

1. Öffnen Sie das Repository auf GitHub.
2. Gehen Sie zu **Settings → Pages**.
3. Wählen Sie unter **Source** die Option **GitHub Actions**.
4. Pushen Sie einen Commit auf `main` – der Workflow deployt automatisch.

---

## Formspree-ID eintragen

Das Kontaktformular in `contact.qmd` nutzt [Formspree](https://formspree.io):

1. Registrieren Sie sich kostenlos auf formspree.io.
2. Erstellen Sie ein neues Formular und notieren Sie die Form-ID (z. B. `xpwzabcd`).
3. Öffnen Sie `contact.qmd` und ersetzen Sie `YOUR_FORM_ID` durch Ihre ID.

---

## Custom Domain einrichten

1. Fügen Sie eine Datei `CNAME` im Wurzelverzeichnis mit Ihrer Domain hinzu, z. B.:
   ```
   www.example.com
   ```
2. Passen Sie `site-url` in `_quarto.yml` entsprechend an.
3. Konfigurieren Sie bei Ihrem DNS-Anbieter einen CNAME-Eintrag auf
   `<github-org>.github.io`.

---

## Lokale Entwicklung

```bash
# Vorschau mit Live-Reload
quarto preview
```

Anforderungen: [Quarto ≥ 1.6](https://quarto.org/docs/get-started/)

---

## Erster Push mit Workflow-Dateien

Der Standard-HTTPS-Token hat oft keinen `workflow`-Scope und kann
`.github/workflows/`-Dateien nicht pushen. Stellen Sie das Remote auf SSH um:

```bash
git remote set-url origin git@github.com:{github_org}/{repo}.git
git push -u origin main
```
"""
