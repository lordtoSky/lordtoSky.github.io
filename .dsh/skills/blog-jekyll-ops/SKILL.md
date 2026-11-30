---
name: blog-jekyll-ops
description: Use when operating, configuring, or troubleshooting the lordtoSky Jekyll blog site on GitHub Pages — build or deployment failures, stale or ghost pages, sitemap and SEO metadata, comments/search settings, syntax highlighting, homepage grouping, theme layouts, or keeping README and CHANGELOG in sync.
---

# Blog site operations: Jekyll on GitHub Pages

Site <https://lordtosky.github.io/>, repo `lordtoSky/lordtoSky.github.io`, working copy `D:\onedrive\block`. Publishing is `git push origin main`; GitHub Pages builds the site. The repo's `README.md` is the authoritative manual — this skill is the fast operational index.

## Architecture facts

- Build: GitHub Pages "Deploy from a branch" → `main` / root, Jekyll 3.9 with the `github-pages` gem, **safe mode**: `_plugins/` and the repo `Gemfile` are not used; only whitelisted plugins run.
- Builds run only on push (or a manual re-run). Build timezone is **UTC**, Jekyll `future: false` skips posts dated later than the build.
- No `.nojekyll`, no custom Actions workflow, no CNAME: default domain, HTTPS on.
- Output: Jekyll renders `_posts` (recursively; date prefix required) and pages; anything in `exclude` is dropped.
- The homepage is a grouped index: `index.html` defines `sections = "目录名|显示名;..."`; posts are matched by `post.path contains "/目录/"`. A new folder needs a section row.
- Code highlighting: Rouge 3.26 knows `verilog` (including SystemVerilog keywords) and `text`, but **not `systemverilog`**; unknown languages render unstyled. `assets/css/syntax.css` colors `.highlight`; `assets/css/custom.css` supplies `pre` background/padding fallback.
- SEO: `_includes/head.html` emits description/canonical/OG from front matter `description`; `production_url` in `_config.yml` drives `sitemap.txt`, `atom.xml`, `rss.xml`; `sitemap.txt` filters out `.xml/.txt/.css` pages.
- Comments are disabled (`JB.comments.provider: false`); search is Google `site:lordtosky.github.io`; both configured in `_config.yml` / `assets/js/custom.js`.
- `_site/` is untracked and gitignored; `404.html` pins `permalink: /404.html`; `paginate` was removed (no `/blog/pageN/`).

## Triage first

1. What is broken: a single page, the homepage, assets, or the whole site?
2. Is the commit actually pushed? `git log origin/main..HEAD` and the Actions run for the HEAD sha.
3. Did the build succeed? GitHub → Actions → `pages build and deployment`; a failed build keeps the previous successful site.
4. Is the content in the built source? Check filename date prefix, folder, `published`, and `exclude`.
5. Is it a cache? Verify with a query string (`?v=<random>`) and hard refresh; HTML caches for minutes.

Common causes and fixes are in `references/troubleshooting.md`; site configuration map in `references/site-config.md`; the decision history (why the site looks like this) in `references/history.md`.

## Safe change pattern

- Read the target file before editing; change the smallest set of files.
- Append a `CHANGELOG.MD` entry for every change.
- Validate `_config.yml` before pushing (YAML syntax errors fail the whole build):
  ```powershell
  python -c "import yaml; yaml.safe_load(open('_config.yml', encoding='utf-8'))"
  ```
- Push; if the profile proxy is stale (`Failed to connect ... 127.0.0.1` / `Connection was reset`), retry `git -c http.proxy= -c https.proxy= push origin main`.
- After the build, run `scripts/verify_site.py` and check the affected page.

## Verify the site

```powershell
python <skill-dir>\scripts\verify_site.py
```

Checks homepage title and group totals, sitemap count/domain, key pages, `404.html`, custom 404 body, ghost paths (`/CHANGELOG/`, `/Gemfile`, `/tmp/*`, `/blog/page2/`), and the code-block stylesheet. Report exact status codes; a build "success" alone does not prove the page content.

## Known state (2026-11)

- 29 published posts; homepage groups: SystemVerilog 2, PCIe 15, AXI 3, 体系结构 2, RTL 1, HDMI 1, 算法 1, 随笔 2, 其他 2.
- `/assets/css/style.css` is an orphan from old deployments; harmless, already excluded from the sitemap.
- Several `_posts/SystemVerilog/*` drafts exist with `published: false`; do not publish without the author's approval.
- The user often has uncommitted drafts; never commit them.

## References

- `references/site-config.md` — config keys, files, templates, where each visual/text change lives.
- `references/troubleshooting.md` — symptom → cause → fix matrix, with the incidents already diagnosed.
- `references/history.md` — decisions and fixes with commit hashes, so a change is not undone by accident.
- `scripts/verify_site.py`.
