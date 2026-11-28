# naenumtou.github.io

Personal site and blog on quantitative credit risk modelling, built with [Quarto](https://quarto.org) and hosted on GitHub Pages at <https://naenumtou.github.io>.

## How publishing works

Push to `main` → GitHub Actions renders the site → publishes to the `gh-pages` branch → live in about 1–2 minutes.

Code results are stored in `_freeze/`. CI never runs Python; it reuses those stored results. Re-render a post (locally or in Codespaces) only when its **code** changes.

## Write a new article

1. Copy `posts/_template/` to `posts/<yyyy-mm-short-name>/`.
2. Edit the header (`title`, `description`, `date`, `categories`, `cover`, `tone`) and write.
   - `cover`: chart motif for the card and article cover — `histogram`, `survival`, `roc`, `decay`, `heatmap`, `calibration`, `code` or `lines`.
   - `tone`: cover colour — `blue` (modelling), `pink` (validation), `green` (Python/tools), `orange` (regulation) or `brand`.
3. If the post has code: run `quarto render posts/<folder>/` so `_freeze/` is updated.
4. Remove `draft: true`, commit, push.

## Edit an existing article

- **Text only:** edit anywhere — github.dev (press `.` on the repo page), Codespaces, or locally — then commit. Add `date-modified: YYYY-MM-DD` to the header.
- **Code changed:** re-render the post as in step 3 above before pushing.
- Never rename a post folder; if you must, add `aliases: [/posts/old-name/]` to its header.

## Work in the cloud (no local install)

Click **Code → Codespaces → Create codespace on main**. Quarto, Python and all libraries install automatically. Run:

```bash
quarto preview
```

## Migrate from Medium

```bash
python scripts/medium_to_qmd.py medium-export/posts posts --draft
```

Converted posts arrive as drafts; review each one, add categories, then remove `draft: true`.

## Structure

```
_quarto.yml          site settings, navbar, theme
index.qmd            home
blog.qmd             article listing (+ RSS at /blog.xml)
projects.qmd         featured repositories
about.qmd            profile
posts/_template/     starting point for new articles (never published)
posts/<folder>/      one folder per article
assets/              design tokens, theme SCSS, site.css, site.js (covers, filters), logo
_templates/          listing templates (home, blog grid) and article title block
_freeze/             stored code results (commit this)
scripts/             Medium migration
```
