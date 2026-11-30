#!/usr/bin/env python3
"""Verify a live article or draft on the lordtoSky Jekyll blog.

Usage:
  python verify_live.py --path "/2026/11/30/example/" --expect-text "示例"
  python verify_live.py --draft --path "/2026/11/30/example/"
  python verify_live.py --group "SystemVerilog 与 UVM" --group-count 3

Exit code 0 when every requested check passes.
"""
import argparse
import re
import sys
import time
import urllib.error
import urllib.request

DEFAULT_BASE = "https://lordtosky.github.io"


def fetch(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "dsh-blog-skill/1.0", "Cache-Control": "no-cache"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception as exc:  # noqa: BLE001 - report any transport failure
        return None, f"<error {type(exc).__name__}: {exc}>"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=DEFAULT_BASE)
    parser.add_argument("--path", help="site-relative article path, e.g. /2026/11/30/slug/")
    parser.add_argument("--expect-text", help="phrase that must appear in the article HTML")
    parser.add_argument("--group", help="homepage group label, e.g. 'SystemVerilog 与 UVM'")
    parser.add_argument("--group-count", type=int, help="expected post count in that group")
    parser.add_argument("--min-total", type=int, help="minimum homepage post count")
    parser.add_argument("--draft", action="store_true", help="the path must be unpublished (404)")
    args = parser.parse_args(argv)

    base = args.base.rstrip("/")
    cache_buster = f"?v={int(time.time())}"
    failures = []

    def check(name, condition, detail=""):
        print(("PASS  " if condition else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))
        if not condition:
            failures.append(name)

    home_status, home = fetch(base + "/" + cache_buster)
    check("homepage reachable", home_status == 200, f"status {home_status}")
    title_match = re.search(r"<title>(.*?)</title>", home, re.S)
    title = " ".join(title_match.group(1).split()) if title_match else ""
    check("homepage title contains lordtoSky", "lordtoSky" in title, title)

    total_match = re.search(r"共 (\d+) 篇", home)
    total = int(total_match.group(1)) if total_match else None
    check("homepage post count readable", total is not None, str(total))
    if args.min_total is not None and total is not None:
        check(f"homepage total >= {args.min_total}", total >= args.min_total, str(total))

    if args.group:
        match = re.search(re.escape(args.group) + r"\s*<small>·\s*(\d+)\s*篇", home)
        observed = int(match.group(1)) if match else None
        check(f"group present: {args.group}", match is not None, f"{observed} posts")
        if args.group_count is not None and observed is not None:
            check("group count matches", observed == args.group_count, str(observed))

    path = None
    if args.path:
        path = args.path if args.path.startswith("/") else "/" + args.path
        status, body = fetch(base + path + cache_buster)
        if args.draft:
            check("draft URL returns 404", status == 404, f"status {status}")
            slug = path.rstrip("/").rsplit("/", 1)[-1]
            check("draft absent from homepage", slug not in home)
            check("draft absent from sitemap", slug not in (fetch(base + "/sitemap.txt" + cache_buster)[1]))
        else:
            check("article URL reachable", status == 200, f"status {status}")
            heading = re.search(r'<h1 class="post-title">(.*?)</h1>', body, re.S)
            if heading:
                print("INFO  title: " + " ".join(heading.group(1).split()))
            description = re.search(r'<meta name="description" content="(.*?)"', body, re.S)
            if description:
                print("INFO  description: " + description.group(1)[:80])
            if args.expect_text:
                check("body contains expected text", args.expect_text in body)
            highlights = len(re.findall(r'<div class="highlight', body))
            tokens = len(re.findall(r'<span class="[a-z]{1,3}">', body))
            fallback = len(re.findall(r'<pre><code class="language-', body))
            print(f"INFO  code: {highlights} highlight blocks, {tokens} token spans, {fallback} unstyled blocks")
            print(f"INFO  tables: {len(re.findall(r'<table', body))}")
            if fallback:
                check("no unstyled code blocks", False, f"{fallback} bare <pre><code>")
            if path:
                sitemap_status, sitemap = fetch(base + "/sitemap.txt" + cache_buster)
                check("sitemap reachable", sitemap_status == 200, f"status {sitemap_status}")
                check("sitemap contains article path", path in sitemap)
                print(f"INFO  sitemap posts: {len(re.findall(r'/20[0-9][0-9]/[0-9][0-9]/[0-9][0-9]/', sitemap))}")

    print("\nresult:", "PASS" if not failures else f"FAIL ({len(failures)} checks)")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
