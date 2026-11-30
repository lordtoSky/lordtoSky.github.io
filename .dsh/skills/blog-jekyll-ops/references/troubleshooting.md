# Troubleshooting

## Fast diagnosis

1. Is the commit on the remote? `git log origin/main..HEAD` / `git ls-remote origin main`.
2. Did the build run and succeed? GitHub → Actions → `pages build and deployment` for the HEAD sha; Deployments → `github-pages`.
3. Is it a cache? Request with `?v=<random>` and hard-refresh.
4. If the build failed, the previous successful site stays live — the page may be old rather than missing.

## Symptom → cause → fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Whole site not updating | push missing, build failed, CDN cache | check Actions, push again (empty commit is fine), hard refresh |
| Build succeeds, one post missing | future-dated post (UTC + `future: false`) | change `date` to the past / date-only, push again |
| Post 404 | filename lacks `YYYY-MM-DD-` prefix, file outside `_posts`, `published: false`, or URL date mismatch | rename/add front matter/remove flag; check front-matter date |
| Post page looks unstyled/title from filename | missing/invalid front matter | add `layout: post`, `title`, `date` |
| Homepage missing a post that exists | its `_posts` folder has no `sections` row in `index.html` | add `folder|display name` |
| Code block plain text or light-on-white | fence language unknown to Rouge (e.g. `systemverilog`), or missing CSS fallback | use `verilog`; keep `.post-text pre` styles in `custom.css` |
| Sitemap URLs point to another domain | wrong `production_url` | fix `_config.yml` and rebuild |
| Ghost pages `/CHANGELOG/`, `/Gemfile`, `/tmp/*` | file not in `exclude`, or stale `_site` tracked | add to `exclude`; confirm `_site` untracked and gitignored |
| `/404.html` missing or default GitHub 404 | page lacks `permalink: /404.html` (pretty permalinks output `/404/`) | keep the permalink in `404.html` |
| Search goes to another blog | `assets/js/custom.js` has `site:nagekar.com` | use `site:lordtosky.github.io` |
| Comments appear on someone else's Disqus | `JB.comments` shortname from the theme | keep `provider: false` or set your own shortname |
| `/blog/pageN/` links 404 | pagination intentionally removed | update external links; no pages are generated |
| Build fails (YAML/Liquid) | `_config.yml` syntax, front matter colon/quote, `{{`/`{%` in prose | read the build log's file and line, fix, push |
| Build fails (encoding) | invalid UTF-8 or BOM | save UTF-8 without BOM |
| `git push` fails to `127.0.0.1` | stale `http.proxy` while the proxy is off | `git -c http.proxy= -c https.proxy= push origin main` |
| `Connection was reset` | transient network | retry direct/proxy a few times |
| Layout/theme edit not visible | edited a file excluded from build, or wrong layout | verify path under `_layouts`/`_includes`, check build output |

## Past incidents already diagnosed

- **Stale homepage (Nov 2026)** — the newest post (`2026-11-05`, time 16:00 naive) was future-dated relative to the UTC builds and no later push happened. Builds were green; the post appeared only after the next push. Fix: date-only or `+0800`, verify after each push.
- **Ghost pages** — `_site/` was committed for months; Pages published leftover files (`/CHANGELOG/`, `/assets/css/style.css`). Fixed by `git rm -r --cached _site`, `.gitignore`, and `exclude`. One orphan `/assets/css/style.css` still resolves (harmless, excluded from sitemap).
- **SystemVerilog code unhighlighted** — Rouge 3.26 lacks a `systemverilog` lexer; fences fell back to bare `<pre><code>`, and `syntax.css` gave bare `pre` light text without background. Fixed by using `verilog` fences and adding dark code-block styles.
- **Default GitHub 404** — `404.html` was rendered as `/404/` by `permalink: pretty`; adding `permalink: /404.html` restored the custom page.
- **Pagination** — the original theme paginated one post per page; it was raised to 5, then removed entirely when the homepage became a grouped index.

## Escalation evidence to collect

Commit sha, Actions run URL/status, build log excerpt, the exact URL and HTTP status, the relevant file with line numbers, and whether the working tree contains uncommitted user changes.
