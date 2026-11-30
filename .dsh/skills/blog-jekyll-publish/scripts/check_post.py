#!/usr/bin/env python3
"""Validate a Jekyll blog post for the lordtoSky blog.

Usage: python check_post.py <post.md> [more.md ...]

Checks encoding, front matter, date/filename consistency, H1 duplication,
code-fence balance and languages, table column counts, trailing whitespace,
and accidental Liquid syntax. Exit code 1 when any FAIL is found.
"""
import re
import sys
import datetime

ALLOWED_LANGS = {
    "verilog", "text", "plaintext", "bash", "sh", "shell", "powershell",
    "c", "cpp", "c++", "python", "javascript", "js", "json", "yaml",
    "xml", "html", "css", "sql", "makefile", "ini", "toml", "diff",
}
REQUIRED = ("layout", "title", "date")
FILENAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(.+)\.(md|markdown)$")
DATE_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}:\d{2})(?:\s*([+-]\d{2}:?\d{2}))?)?$"
)


def split_front_matter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, lines
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], lines[i + 1:]
    return None, lines


def parse_front_matter(lines):
    data = {}
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            continue
        data[key.strip()] = value.strip()
    return data


def unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def check(path):
    results = []

    def add(level, message):
        results.append((level, message))

    try:
        raw = open(path, "rb").read()
    except OSError as exc:
        add("FAIL", f"cannot read: {exc}")
        return results

    if raw.startswith(b"\xef\xbb\xbf"):
        add("FAIL", "file starts with a UTF-8 BOM (Jekyll may miss the front matter)")
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        add("FAIL", f"not valid UTF-8: {exc}")
        return results
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    match = FILENAME_RE.match(name)
    if not match:
        add("FAIL", "filename must be YYYY-MM-DD-slug.md")
        filename_date = None
    else:
        filename_date = match.group(1)

    fm_lines, body_lines = split_front_matter(text)
    if fm_lines is None:
        add("FAIL", "missing YAML front matter delimited by --- lines")
        return results
    data = parse_front_matter(fm_lines)
    for key in REQUIRED:
        if not data.get(key):
            add("FAIL", f"front matter missing required key: {key}")

    if data.get("layout", "").strip() not in ("post", '"post"', "'post'"):
        add("FAIL", f"layout should be post, got {data.get('layout')!r}")

    title = unquote(data.get("title", ""))
    if title and (":" in title or "#" in title) and not (data.get("title", "").strip()[:1] in "\"'"):
        add("WARN", "title contains ':' or '#' but is not quoted")

    if not data.get("description"):
        add("WARN", "missing description (used by meta description / Open Graph)")

    tags_raw = data.get("tags", "")
    tags = [t.strip() for t in tags_raw.strip("[]").split(",") if t.strip()]
    if not tags:
        add("WARN", "no tags")
    elif len(tags) > 8:
        add("WARN", f"{len(tags)} tags; prefer 3-6")

    date_raw = unquote(data.get("date", ""))
    dm = DATE_RE.match(date_raw) if date_raw else None
    if date_raw and not dm:
        add("FAIL", f"date format not recognised: {date_raw!r}")
    if dm:
        date_part = dm.group(1)
        if filename_date and date_part != filename_date:
            add("FAIL", f"front-matter date {date_part} != filename date {filename_date}")
        try:
            d = datetime.date.fromisoformat(date_part)
            if d > datetime.date.today():
                add("WARN", f"date {date_part} is in the future; UTC builds skip future posts")
        except ValueError:
            add("FAIL", f"invalid calendar date: {date_part}")
        if dm.group(2) and not dm.group(3):
            add("WARN", "date has a time but no timezone; GitHub Pages treats it as UTC")

    if unquote(data.get("published", "")).lower() == "false":
        add("INFO", "draft (published: false)")

    in_fence = False
    fence_lang = None
    h1 = 0
    fence_count = 0
    langs = []
    table_block = []

    def flush_table():
        if not table_block:
            return
        counts = {line.count("|") for _, line in table_block}
        if len(counts) > 1:
            add("FAIL", f"table near line {table_block[0][0]} has inconsistent column counts {sorted(counts)}")
        elif len(table_block) >= 2:
            second = table_block[1][1]
            if not re.match(r"^\|?[\s:|-]+\|[\s:|-]*$", second.strip()):
                add("WARN", f"table near line {table_block[0][0]} has no header separator row")
        table_block.clear()

    for idx, line in enumerate(body_lines, start=(len(fm_lines) + 2)):
        if line.startswith("```"):
            if in_fence:
                in_fence = False
                fence_lang = None
            else:
                in_fence = True
                fence_count += 1
                rest = line[3:].lstrip("`").strip()
                fence_lang = rest.split()[0].lower() if rest else ""
                if not fence_lang:
                    add("WARN", f"line {idx}: code fence without a language")
                elif fence_lang == "systemverilog":
                    add("FAIL", f"line {idx}: use ```verilog, not ```systemverilog (Rouge has no such lexer)")
                elif fence_lang not in ALLOWED_LANGS:
                    add("WARN", f"line {idx}: unknown fence language {fence_lang!r}")
            flush_table()
            continue
        if in_fence:
            continue
        if line.startswith("# "):
            h1 += 1
        if line.strip().startswith("|"):
            table_block.append((idx, line))
        else:
            flush_table()
        if line != line.rstrip():
            add("WARN", f"line {idx}: trailing whitespace")
        if "{{" in line or "{%" in line:
            add("WARN", f"line {idx}: possible Liquid syntax in prose")

    flush_table()
    if in_fence:
        add("FAIL", "unclosed code fence")
    if h1:
        add("FAIL", f"{h1} H1 heading(s); the layout renders the title as the only H1 (use ##)")
    if fence_count == 0:
        add("INFO", "no code blocks")
    return results


def main(argv):
    if len(argv) < 2:
        print("usage: python check_post.py <post.md> [more.md ...]")
        return 2
    failed = 0
    warned = 0
    for path in argv[1:]:
        results = check(path)
        print(f"\n== {path}")
        if not results:
            print("  PASS  all checks")
        for level, message in results:
            print(f"  {level:<4}  {message}")
            if level == "FAIL":
                failed += 1
            elif level == "WARN":
                warned += 1
    print(f"\nsummary: {failed} FAIL, {warned} WARN")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
