# Site history and decisions

Kept so future changes do not silently undo past fixes. Dates are Beijing time; hashes are short.

## Timeline

| Date | Change | Commit |
|---|---|---|
| 2026-07-29 | Bootstrapped the blog from the Soot Spirits theme; first local build's `_site/` was committed by mistake | `261f7bb`, `7a81c5b` |
| 2026-08 | PCIe/DLL/CRC/ECRC articles, homepage greeting, layout/table/feed tweaks | many, `bdce600` batch |
| 2026-11-02 | Batch of PCIe replay/DMA/HDMI notes, slides and images | `bdce600` |
| 2026-11-05 | RTL FSM article added; naive `16:00` date made it "future" for UTC builds, so it stayed unpublished | `b057aa2`, `f162f08` |
| 2026-11-27 | Fixed theme-author leftovers: `production_url`, title/author, nav/footer, search domain, Disqus off, `exclude`, `_site` untracked + `.gitignore`, SEO meta, custom 404, sitemap filter, code-block CSS, pagination removed | `0ce74e3`, `3bcc6b0`, `3870ef5` |
| 2026-11-28 | Homepage became a grouped index by `_posts` topic folders; SystemVerilog/virtual and function/task published; AXI + 体系结构 notes published; `systemverilog` fences changed to `verilog` because Rouge has no SV lexer | `ebd104e`, `3f9d186`, `507cc8f`, `7588296` |
| 2026-11-29/30 | CHANGELOG discipline recorded; SystemVerilog drafts created (static/automatic, Moore/Mealy, FSM types, pipeline, metastability, async FIFO, setup/hold) with `published: false` | `18d4c70`, `3f76282`, `ff11a5e`, `3e2e8d9`, `15407e3`, `2a73dce`, `602d11b` |

## Decisions to preserve

- **One source of truth for deploy**: push to `main`; no custom Actions, no `gh-pages` branch, no CNAME.
- **`production_url` = `https://lordtosky.github.io`**; changing it breaks sitemap/feeds.
- **Comments off** until the owner registers a Disqus shortname; never reuse the theme author's.
- **No pagination**; the homepage is the grouped index. Do not re-add `paginate` without reworking `index.html`.
- **`_site/` untracked**; never commit build output.
- **Code fences**: SystemVerilog → `verilog`; unknown languages stay readable via `custom.css`.
- **Custom 404** requires `permalink: /404.html` in `404.html`.
- **Sitemap** excludes non-HTML pages; keep the filter.
- **Drafts** are `published: false`; publishing is an explicit decision by the author.
- **CHANGELOG.MD** is append-only and part of every change.

## Layout of topics

`_posts/{PCIe,AXI,RTL,SystemVerilog,体系结构,HDMI,算法,随笔,其他}`. Folder names do not enter URLs; they only drive the homepage grouping. Moving a file between folders is URL-safe; renaming it or changing its date is not.
