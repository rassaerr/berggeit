#!/usr/bin/env python3
"""Prepare the annual pages and build the static, searchable story index."""

import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
HEADING = re.compile(r"<h2\b[^>]*>", re.IGNORECASE)
ID = re.compile(r"""(?<![\w-])id\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE)
OLD_META = re.compile(
    r"""[ \t]*<meta\s+http-equiv=["']Content-Type["'][^>]*>\s*""",
    re.IGNORECASE,
)
TOPBAR = (
    '\n<nav class="archive-topbar" lang="en-GB" aria-label="Main navigation">'
    '<a class="archive-brand" href="index.html">BERG<span>GEIT</span></a>'
    '<div><a href="index.html#verhalen">Stories</a>'
    '<a href="index.html#archief">Archive</a></div></nav>\n'
)


def decode_page(data):
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1252")


def prepare_page(text, year):
    used = {
        next(value for value in match.groups() if value is not None).lower()
        for match in ID.finditer(text)
    }
    number = 0

    def add_id(match):
        nonlocal number
        tag = match.group()
        identifiers = list(ID.finditer(tag))
        if len(identifiers) > 1:
            raise ValueError(f"Heading has multiple IDs: {tag}")
        if identifiers:
            unquoted = identifiers[0].group(3)
            if unquoted and ('"' in unquoted or "'" in unquoted):
                raise ValueError(f"Heading has a malformed ID: {tag}")
            return tag
        while True:
            number += 1
            identifier = f"verhaal-{year}-{number:03}"
            if identifier.lower() not in used:
                used.add(identifier.lower())
                return tag[:-1] + f' id="{identifier}">'

    text = HEADING.sub(add_id, text)
    text = OLD_META.sub("", text)
    text = re.sub(
        r"""(<a\s+href=["'])index\.html(["']\s*>\s*2025\s*</a>)""",
        r"\1verhalen-2025.html\2", text, flags=re.IGNORECASE
    )
    if "css/legacy.css" not in text:
        text = re.sub(
            r"</head\s*>",
            '  <link rel="stylesheet" href="css/legacy.css">\n</head>',
            text, count=1, flags=re.IGNORECASE,
        )
    if "js/archive-media.js" not in text:
        text = re.sub(
            r"</head\s*>",
            '  <script src="js/archive-media.js" defer></script>\n</head>',
            text, count=1, flags=re.IGNORECASE,
        )
    if 'class="archive-topbar"' not in text:
        text = re.sub(
            r"<body\b[^>]*>", lambda match: match.group() + TOPBAR,
            text, count=1, flags=re.IGNORECASE,
        )
    return text


def category(title):
    text = title.casefold()
    if re.search(r"\b(trail|trailrun|trailrunning)\b", text):
        return "trail"
    if re.search(r"\b(mtb|bike|mountainbike|gravel|fietsen|fiets|koers|cycling|cyclo|race)\b", text):
        return "fiets"
    if re.search(r"\b(run|running|lopen|loop|marathon|jogging)\b", text):
        return "lopen"
    if re.search(r"\b(trekking|wandelen|wandel|hike|hiking|peak|piek|berg|reis|travel)\b", text):
        return "bergen"
    return "overig"


class Headings(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.current = None
        self.headings = []

    def finish(self):
        if self.current:
            identifier, parts = self.current
            title = " ".join("".join(parts).split())
            if identifier and title and title.casefold() not in {"archief", "archive"}:
                self.headings.append((identifier, title))
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "h2":
            self.finish()
            self.current = (dict(attrs).get("id"), [])
        elif self.current:
            if tag in {"p", "div", "table", "ul", "ol", "section", "article"}:
                self.finish()
            elif tag in {"span", "br"}:
                self.current[1].append(" ")

    def handle_endtag(self, tag):
        if tag == "h2":
            self.finish()
        elif tag == "span" and self.current:
            self.current[1].append(" ")

    def handle_data(self, data):
        if self.current:
            self.current[1].append(data)


def page_paths():
    for year in range(2025, 1987, -1):
        filename = "verhalen-2025.html" if year == 2025 else f"{year}.{'html' if year >= 2014 else 'htm'}"
        yield year, ROOT / filename
        if year == 2025:
            yield year, ROOT / "2025.html"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check that the archive is up to date.")
    args = parser.parse_args()
    stories = []
    changed = []
    for year, path in page_paths():
        original = path.read_bytes()
        prepared = prepare_page(decode_page(original), year)
        encoded = prepared.encode("utf-8")
        if encoded != original:
            changed.append(path.relative_to(ROOT))
            if not args.check:
                path.write_bytes(encoded)
        headings = Headings()
        headings.feed(prepared)
        headings.finish()
        for identifier, title in headings.headings:
            stories.append({
                "year": year,
                "title": title,
                "category": category(title),
                "url": f"{path.name}#{identifier}",
            })
    index = ROOT / "data" / "archive.json"
    content = json.dumps(stories, ensure_ascii=False, indent=2) + "\n"
    if not index.exists() or index.read_text(encoding="utf-8") != content:
        changed.append(index.relative_to(ROOT))
        if not args.check:
            index.parent.mkdir(parents=True, exist_ok=True)
            index.write_text(content, encoding="utf-8")
    if args.check and changed:
        raise SystemExit("Archive is out of date: " + ", ".join(map(str, changed)))
    print(f"{len(stories)} stories indexed across 39 archive pages.")


if __name__ == "__main__":
    main()
