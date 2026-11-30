# Front matter reference

## Fields

| Field | Required | Rule |
|---|---|---|
| `layout` | yes | always `post` |
| `title` | yes | Chinese allowed; quote if it contains `:` `#` `"` |
| `date` | yes | `YYYY-MM-DD` or `YYYY-MM-DD HH:MM:SS +0800`; must match filename; never in the future |
| `description` | recommended | one sentence; used by `<meta name="description">` and Open Graph |
| `tags` | recommended | 3–6; drives `/tags/`; keep spelling stable |
| `math` | optional | `true` loads MathJax |
| `published` | optional | `false` hides the post; the only draft mechanism |
| `categories` | optional | enters the URL placeholder if `permalink` uses it; normally omit |
| `permalink` | optional | per-post override; only with a reason |

## Dates and time zones

- GitHub Pages builds in UTC. A naive datetime is treated as UTC.
- A post dated `2026-11-05 16:00:00` pushed at 16:49 Beijing (08:49 UTC) is a *future* post: the build succeeds, the post is skipped, and it stays invisible until a later push after 16:00 UTC.
- Safest: `date: 2026-11-05` (date-only) or an explicit offset `2026-11-05 16:00:00 +0800`.
- The front-matter `date` wins over the filename date for sorting and the URL. Keep them equal.
- A post whose date passes only after this build will appear only on the next build; triggering one means a new push.

## URL stability

`permalink: pretty` → `/YYYY/MM/DD/<slug>/`, where `<slug>` is the filename minus the date prefix. Changing filename or `date` breaks existing links. Files moved between `_posts/<topic>/` folders keep their URL (folder names are not categories in Jekyll 3.9).

## Drafts

- Draft = `published: false` and (usually) empty body.
- Not rendered, not in the homepage/sitemap/archive, but still built as a document; front matter must stay valid.
- Publishing = remove the field. Do not "publish" an empty body.

## Tags in use

`PCIe`, `TLP`, `DLL`, `Retry`, `AXI`, `CHI`, `RTL`, `FSM`, `SystemVerilog`, `Verification`, `UVM`, `FPGA`, `HDMI`, `体系结构`, `算法`, `随笔`, `面试`, `项目日志`, `Coding-Style`, `OOP`, `static`, `automatic`, `Moore`, `Mealy`, `CDC`, `FIFO`, `时序`, `STA`, `流水线`, `亚稳态`.

Rule of thumb: prefer English tag names for protocols/tools, Chinese for broad topics; never invent near-duplicates (`SystemVerilog` vs `systemverilog`).

## Encoding

UTF-8 without BOM. A BOM before `---` can hide the front matter from Jekyll. Avoid GBK/ANSI editing.

## Filename

`YYYY-MM-DD-slug.md` where slug is ASCII/kebab-case; Chinese filenames work but produce percent-encoded URLs. No spaces, `&`, `#`, `%` in new filenames. Reuse the date of the draft when publishing so the URL is stable.
