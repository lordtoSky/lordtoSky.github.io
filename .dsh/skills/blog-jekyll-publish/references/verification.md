# Verification

## Build

1. `git push origin main` triggers the `pages build and deployment` workflow.
2. Watch GitHub → Actions (run for the pushed HEAD sha) or Deployments → `github-pages`.
3. A successful build replaces the site; a failed build keeps the previous successful version (the old page may still be live).
4. Typical duration: 1–3 minutes. The CDN additionally caches HTML/assets for minutes; verify with `?v=<random>`.

## Live checks

| Check | Expected |
|---|---|
| Article URL `/YYYY/MM/DD/slug/` | 200 |
| `<title>` / `post-title` | new title |
| `<meta name="description">` | new description |
| New body phrase | present |
| Code block | `<div class="highlight">` + `<span class="k">`-style tokens (not bare `<pre><code>`) |
| Tables | `<table>` count matches the article |
| Homepage | total count incremented; topic group count incremented |
| `/sitemap.txt` | contains the URL; post count incremented |
| `/archive/` | shows the post under its month |
| Draft (`published: false`) | its URL returns 404, absent from homepage/sitemap |

## Script

```powershell
python <skill-dir>\scripts\verify_live.py --path "/2026/11/30/example/" --expect-text "示例"
# optional: --group "SystemVerilog 与 UVM" --group-count 3
# draft check: --draft --path "/2026/11/30/example/"
```

Exit code 0 means all requested checks passed. The script prints each check with the observed value.

## Baseline (2026-11-30)

- 29 published posts; sitemap 33 entries (4 pages + 29 posts).
- Homepage groups: SystemVerilog 2, PCIe 15, AXI 3, 体系结构 2, RTL 1, HDMI 1, 算法 1, 随笔 2, 其他 2.
- After a normal publish, total +1, one group +1, sitemap posts +1.
- After publishing a post from a new folder, also add the folder to `index.html` `sections`, or its posts are invisible on the homepage while still being in the archive.

## Failure mapping

| Observation | Likely cause | Action |
|---|---|---|
| Page 404, build success | filename lacks date prefix, lies outside `_posts`, or `published: false` | fix filename/folder/flag |
| Build success, post missing from homepage | its folder has no `sections` row | add row |
| Build success, post missing everywhere | future date (UTC), or `published: false` | adjust date / flag |
| Whole site unchanged | build failed, push missing, or CDN cache | check Actions, `git log origin/main..HEAD`, hard refresh |
| Code block plain | language not in Rouge (e.g. `systemverilog`) | change to `verilog` |
| Page has no style | `_config.yml`/layout broken, or asset excluded | check build log, `exclude` |
| Sitemap missing/wrong domain | `production_url` wrong | fix `_config.yml` |
| Ghost pages (`/CHANGELOG/`, `/Gemfile`, `/tmp/*`) | files not excluded, or stale `_site` committed | add `exclude`, confirm `_site` untracked |

## Reporting

State the commit sha, build conclusion, exact URLs and status codes, and what was not verified. "Build passed" alone is not content verification.
