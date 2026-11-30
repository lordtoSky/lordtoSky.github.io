#!/usr/bin/env python3
"""Health-check the live lordtoSky Jekyll blog.

Usage: python verify_site.py [--base https://lordtosky.github.io]

Checks the homepage grouping, sitemap, key pages, ghost paths, custom 404,
and code-block stylesheet. Exit code 0 when all checks pass.
"""
import argparse
import re
import sys
import time
import urllib.error
import urllib.request

DEFAULT_BASE = "https://lordtosky.github.io"
GROUPS = [
    "SystemVerilog 与 UVM", "PCIe 协议栈", "AXI 与总线", "体系结构与存储",
    "RTL 与验证", "HDMI 项目日志", "算法与数据结构", "随笔与小说", "其他",
]
GHOST_PATHS = [
    "/CHANGELOG/", "/CHANGELOG.MD", "/Gemfile", "/serve.bat",
    "/tmp/mobile.png", "/blog/page2/",
]


def fetch(base, path, cache=True):
    separator = "&" if "?" in path else "?"
    url = base + path + (f"{separator}v={int(time.time())}" if cache else "")
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) dsh-blog-skill/1.0",
            "Cache-Control": "no-cache",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace") if exc.fp else ""
        return exc.code, body
    except Exception as exc:  # noqa: BLE001
        return None, f"<error {type(exc).__name__}: {exc}>"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=DEFAULT_BASE)
    args = parser.parse_args(argv)
    base = args.base.rstrip("/")
    failures = []

    def check(name, condition, detail=""):
        print(("PASS  " if condition else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))
        if not condition:
            failures.append(name)

    status, home = fetch(base, "/")
    check("homepage 200", status == 200, f"status {status}")
    title_match = re.search(r"<title>(.*?)</title>", home, re.S)
    title = " ".join(title_match.group(1).split()) if title_match else ""
    check("homepage title contains lordtoSky", "lordtoSky" in title, title)
    check("canonical present", 'rel="canonical"' in home)
    check("meta description present", 'name="description"' in home)

    total_match = re.search(r"共 (\d+) 篇", home)
    total = int(total_match.group(1)) if total_match else None
    check("homepage post count readable", total is not None, str(total))
    counts = {}
    for group in GROUPS:
        match = re.search(re.escape(group) + r"\s*<small>·\s*(\d+)\s*篇", home)
        if match:
            counts[group] = int(match.group(1))
        else:
            check(f"group present: {group}", False)
    if len(counts) == len(GROUPS) and total is not None:
        check("group counts sum to total", sum(counts.values()) == total, f"sum={sum(counts.values())} total={total}")
    print("INFO  groups: " + ", ".join(f"{k}={v}" for k, v in counts.items()))

    status, sitemap = fetch(base, "/sitemap.txt")
    check("sitemap 200", status == 200, f"status {status}")
    urls = [line.strip() for line in sitemap.splitlines() if line.strip().startswith("http")]
    bad_domain = [u for u in urls if not u.startswith(base)]
    check("sitemap URLs use production_url", not bad_domain, f"{len(bad_domain)} foreign URLs")
    non_html = [u for u in urls if re.search(r"\.(css|xml|txt|js|png|pptx|py)$", u)]
    check("sitemap has no non-HTML pages", not non_html, ", ".join(non_html[:4]))
    posts = len([u for u in urls if re.search(r"/20\d\d/\d\d/\d\d/", u)])
    print(f"INFO  sitemap: {len(urls)} URLs, {posts} posts")

    for path in ["/", "/archive/", "/tags/", "/404.html"]:
        page_status, _ = fetch(base, path)
        check(f"{path} returns 200", page_status == 200, f"status {page_status}")

    for path in GHOST_PATHS:
        page_status, _ = fetch(base, path)
        check(f"ghost {path} removed", page_status == 404, f"status {page_status}")

    missing_status, missing_body = fetch(base, "/this-page-does-not-exist-check")
    check("unknown URL returns 404", missing_status == 404, f"status {missing_status}")
    check("custom 404 body served", "Seems like you've hit a 404" in missing_body)

    css_status, css = fetch(base, "/assets/css/custom.css")
    check("custom.css 200", css_status == 200, f"status {css_status}")
    check("code-block fallback styles present", ".post-text pre" in css and "282c34" in css)

    print("\nresult:", "PASS" if not failures else f"FAIL ({len(failures)} checks)")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
