---
name: blog-jekyll-publish
description: Use when creating, editing, formatting, checking, or publishing an article on the lordtoSky Jekyll blog at D:\onedrive\block — drafting under _posts/<topic>/, validating front matter and Markdown, clearing published false and pushing to main, or verifying the live GitHub Pages page. Enforces the per-change CHANGELOG.MD rule.
---

# Blog publishing: Jekyll + GitHub Pages

Repo `D:\onedrive\block` → site <https://lordtosky.github.io/>. Articles are Markdown files in `_posts/`; `git push origin main` publishes. The full operational manual is the repo's `README.md`; read its current section before a non-trivial change.

## Hard rules

1. **Every change appends a `CHANGELOG.MD` entry at the top.** No exceptions: new post, edit, config, style, fix.
2. Filename must be `YYYY-MM-DD-slug.md`; a post without the date prefix is silently ignored.
3. A blank/incomplete post is a draft: `published: false`. Remove it only when publishing.
4. SystemVerilog code fences use the `verilog` language tag — GitHub Pages' Rouge 3.26 has no `systemverilog` lexer and falls back to unstyled text. Other safe languages: `text`, `bash`, `c`, `javascript`.
5. Do not change a published post's `date` or filename: the URL is `/YYYY/MM/DD/slug/` and both changes break links.
6. Never include unrelated working-tree changes in the commit; the user often has drafts in progress.

## Preflight

- Read `README.md` (structure, homepage groups, known issues) and the top of `CHANGELOG.MD`.
- Run `git status --short`; separate your target files from the user's uncommitted work.
- Identify the topic directory from the homepage section list in `index.html` (`sections` variable). Default folders: `PCIe`, `AXI`, `RTL`, `SystemVerilog`, `体系结构`, `HDMI`, `算法`, `随笔`, `其他`.
- A new topic folder also needs a row in `index.html`'s `sections` list and a README update; prefer an existing folder.

## New post

Create the file, then fill front matter:

```markdown
---
layout: post
title: "文章标题"
date: 2026-11-30
description: "一句话摘要，用于 meta description。"
tags: [SystemVerilog, RTL]
---
```

- Blank draft: same front matter plus `published: false`, empty body.
- `title`: Chinese is fine; quote it if it contains `:` or `#`.
- `date`: date-only (`2026-11-30`) or explicit offset (`2026-11-30 16:00:00 +0800`). Never a future time: Pages builds in UTC and Jekyll's `future: false` skips it. Keep a draft's date when publishing so the URL stays stable.
- `tags`: 3–6 from the existing taxonomy (see `references/frontmatter.md`).
- `math: true` adds MathJax. `description` feeds `<meta name="description">` and Open Graph.

## Formatting

- Body headings start at `##`; the layout renders `title` as the only H1. Never add a second H1.
- Tables: header separators and every row must have the same column count.
- Images: absolute paths under `/assets/images/...`; never relative paths.
- Links: external URLs with `https://`; internal pages as `/archive/` style paths.
- Code fences: always tag the language; no trailing whitespace; blank line before a fence that follows text.
- Keep one empty line between blocks; end the file with a newline.

## Validate before publishing

Run the bundled checker on the target file(s):

```powershell
python <skill-dir>\scripts\check_post.py "_posts/SystemVerilog/2026-11-30-example.md"
```

It checks encoding (UTF-8, no BOM), front matter keys, date/filename consistency, H1 duplication, fence balance/languages, table columns, and trailing spaces. Treat `FAIL` as blocking, `WARN` as review.

## Publish

1. Edit the post: set final content, remove `published: false` (or set `published: true`), update `description` if needed.
2. Append the `CHANGELOG.MD` entry at the top using the template in `references/publishing-checklist.md`.
3. Stage only the post and `CHANGELOG.MD`:
   ```powershell
   git add -- "_posts/<topic>/<file>.md" CHANGELOG.MD
   git commit -m "post: <short summary>"
   git push origin main
   ```
4. If push fails with `Failed to connect ... 127.0.0.1` or `Connection was reset`, the profile's stale proxy config is the cause: retry `git -c http.proxy= -c https.proxy= push origin main`, or retry normally a few times.
5. Wait for the `pages build and deployment` workflow (Actions/Deployments), then verify with `scripts/verify_live.py`.

## Verify

```powershell
python <skill-dir>\scripts\verify_live.py --path "/2026/11/30/<slug>/" --expect-text "<a phrase from the new body>"
```

Expect: page 200 with the new title/body; homepage total + group count increased; `/sitemap.txt` contains the URL; `/archive/` shows the date. Code blocks must render `<div class="highlight">` plus token spans. Details in `references/verification.md`.

## References

- `references/publishing-checklist.md` — exact step checklist, CHANGELOG template, commands.
- `references/frontmatter.md` — field rules, dates, tags taxonomy, drafts.
- `references/verification.md` — build/live verification and failure mapping.
- `scripts/check_post.py`, `scripts/verify_live.py`.
