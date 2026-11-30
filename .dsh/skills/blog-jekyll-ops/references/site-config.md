# Site configuration map

## Files and roles

| Path | Role | Notes |
|---|---|---|
| `_config.yml` | site config | `permalink: pretty`, `exclude`, title/tagline/author, `production_url`, comments/sharing |
| `index.html` | homepage | grouped index; `sections = "目录名|显示名;..."`, matched by `post.path contains "/目录/"` |
| `_layouts/default.html` | page shell | hero typewriter text (line ~12 `data-type`), nav GitHub link, sidebar cards, footer links, script tags |
| `_layouts/post.html` | article | title, date meta, content, comments include |
| `_layouts/page.html` | page | title + content box |
| `_includes/head.html` | head | CSS links, `<title>`, description/canonical/OG, optional MathJax |
| `_includes/JB/` | helpers | archive/tags/comments/analytics templates from Jekyll-Bootstrap |
| `archive.html` / `tags.html` | index pages | auto-generated listings |
| `404.html` | error page | must keep `permalink: /404.html` |
| `sitemap.txt` | sitemap | Liquid page; filters `.xml/.txt/.css`; uses `production_url` |
| `atom.xml` / `rss.xml` | feeds | use `production_url` and site title/author |
| `assets/css/syntax.css` | Rouge colors | dark theme `.highlight`; also sets bare `pre` text color |
| `assets/css/custom.css` | custom styles | `.post-text pre` code-block fallback, inline `code`, layout tweaks |
| `assets/js/custom.js` | behavior | nav toggle, random quote, Google `site:` search |
| `quotes.txt` | hero quotes | fetched by `custom.js` |
| `README.md` | manual | excluded from build; keep in sync with real state |
| `CHANGELOG.MD` | change log | excluded; append on every change |

## `_config.yml` keys

| Key | Current | Meaning |
|---|---|---|
| `permalink` | `pretty` | `/YYYY/MM/DD/slug/` for posts |
| `exclude` | list | README/CHANGELOG/Gemfile/serve.bat/tmp/_site/PPTX/scripts/style.css |
| `title` / `tagline` | `lordtoSky` / `PCIe · RTL · 体系结构 · 随笔` | `<title>`, feeds |
| `author.name/email/github` | `lordtoSky` / QQ mail / `lordtoSky` | feeds, footers |
| `production_url` | `https://lordtosky.github.io` | sitemap/feeds absolute links |
| `JB.comments.provider` | `false` | Disqus disabled; `short_name` empty |
| `JB.sharing.provider` | `false` | no share buttons |
| `paginate` | **absent** | pagination intentionally removed; no `/blog/pageN/` |

`_plugins/` is local-only (safe mode). `Gemfile`/`Gemfile.lock` are local tooling; Pages ignores them.

## Homepage groups

Edit the first Liquid line of `index.html`:

```liquid
{% assign sections = "SystemVerilog|SystemVerilog 与 UVM;PCIe|PCIe 协议栈;AXI|AXI 与总线;..." | split: ";" %}
```

- Format: `folder|display name`, semicolon separated.
- A post belongs to a group when `post.path contains "/folder/"`.
- Adding a folder without a row hides its posts from the homepage (they remain in archive/tags/sitemap).
- Ordering follows `site.posts` (date descending) inside each group.

## Visual/text changes

| Want | File |
|---|---|
| Hero typewriter lines | `_layouts/default.html` `data-type='["..."]'` |
| Nav GitHub / footer social | `_layouts/default.html` |
| Sidebar cards (Recent/Sponsored/Recommended) | `_layouts/default.html` |
| Random hero quote | `quotes.txt` |
| Search domain | `assets/js/custom.js` |
| Code block look | `assets/css/custom.css` (`.post-text pre`, `.post-text code`) |
| Rouge token colors | `assets/css/syntax.css` |
| Site title/tagline/author | `_config.yml` |
| Homepage grouping | `index.html` |
| Error page | `404.html` |

## Safe edit checks

- YAML: `python -c "import yaml; yaml.safe_load(open('_config.yml', encoding='utf-8'))"`.
- Liquid: keep `sections` syntax exact; a broken tag fails the whole build.
- Excluded files: adding to `exclude` stops publishing but keeps the repo file.
- After pushing config/layout changes, verify at least `/` and one article.
