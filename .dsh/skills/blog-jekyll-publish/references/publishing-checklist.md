# Publishing checklist

Repo root: `D:\onedrive\block`. Branch: `main`. Live: <https://lordtosky.github.io/>.

## 1. Before touching files

```powershell
cd D:\onedrive\block
git status --short
git log --oneline -3
```

- Note any file you did not create: it is the author's work in progress. Leave it uncommitted.
- Read the top of `CHANGELOG.MD` and the relevant README section.

## 2. Draft or post

A new article is a draft until the author says publish:

```markdown
---
layout: post
title: "文章标题"
date: 2026-11-30
description: "一句话摘要。"
tags: [SystemVerilog, RTL]
published: false
---
```

Write in an existing topic folder (`_posts/SystemVerilog/`, `_posts/PCIe/`, ...). A brand-new folder also needs a row in `index.html`'s `sections`.

## 3. Front matter checks

- `layout: post`; `title`; `date`; `description`; `tags` (3–6); `published` only when drafting/hiding.
- Filename date == front-matter `date`; both are `YYYY-MM-DD`.
- Never a future date/time; Pages builds in UTC and `future: false` skips it. Date-only is safest.
- Keep the draft's date when publishing: changing it changes the URL.

## 4. Markdown checks

- Start at `##`; the title is the only H1.
- Code fences have a language; SystemVerilog uses `verilog`.
- Tables have equal column counts.
- Images use `/assets/images/...`; links are absolute.
- No trailing whitespace; no stray `{{` / `{%` outside code.
- Run `scripts/check_post.py` and fix every FAIL.

## 5. Publish

```powershell
# 1) remove published: false / set published: true
# 2) add the CHANGELOG entry at the top
git add -- "_posts/<topic>/<file>.md" CHANGELOG.MD
git commit -m "post: <short summary>"
git push origin main
```

Push failure modes:

| Error | Cause | Retry |
|---|---|---|
| `Failed to connect to github.com port 443 via 127.0.0.1` | stale `http.proxy` config, proxy not running | `git -c http.proxy= -c https.proxy= push origin main` |
| `Recv failure: Connection was reset` | transient network | retry direct, then proxy, a few times |

## 6. CHANGELOG template

```markdown
## YYYY-MM-DD · 类型（新增文章 / 修改内容 / 样式 / 配置 / 修复 / 文档）

- 内容：改了什么、为什么。
- 文件：涉及文件。
- 验证：本地检查 / 线上页面 / 构建日志。
- 提交：本次推送或短 hash。
```

Newest entry on top; never delete old entries; corrections are appended.

## 7. Verify

```powershell
python <skill-dir>\scripts\verify_live.py --path "/YYYY/MM/DD/<slug>/" --expect-text "<new phrase>"
```

Then confirm the Actions run for HEAD succeeded (a failed build keeps the previous site, so the page may still look old).

## 8. Rollback

```powershell
git revert <commit>   # keeps history
git push origin main
```

Do not force-push `main`.

## Never

- Commit the author's unrelated drafts.
- Change a published post's `date` or filename without accepting a URL change.
- Publish an empty draft by removing `published: false`.
- Touch `_site/` or `_config.yml` `paginate` settings (pagination is intentionally off).
