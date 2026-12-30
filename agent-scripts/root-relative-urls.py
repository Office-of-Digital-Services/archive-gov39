#!/usr/bin/env python3
"""Convert archived HTML and CSS resource URLs to root-relative URLs."""

import argparse
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit


ROOT = Path(__file__).resolve().parent.parent / "_site"
ORIGIN = "https://archive.invalid"
NON_HTML = {Path("feed/index.html"), Path("wp-json/index.html")}
URL_ATTRIBUTES = {"href", "src", "action", "formaction", "poster", "data"}
ATTRIBUTE = re.compile(
    r"""\s*([^\s"'<>/=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?"""
)
CSS_URL = re.compile(r"""url\(\s*(["']?)(.*?)\1\s*\)""", re.IGNORECASE | re.DOTALL)


def root_relative(value, base):
    if not value or value.startswith(("/", "#", "?")) or urlsplit(value).scheme:
        return value
    resolved = urljoin(base, value)
    parsed = urlsplit(resolved)
    if (parsed.scheme, parsed.netloc) != ("https", "archive.invalid"):
        raise ValueError(f"Unexpected URL {value!r} relative to {base}")
    result = resolved[len(ORIGIN) :]
    if urljoin(base, result) != resolved:
        raise ValueError(f"URL conversion changed destination: {value!r}")
    return result


def css_urls(text, base):
    def replace(match):
        value = match.group(2)
        converted = root_relative(value, base)
        start, end = match.span(2)
        return match.group()[: start - match.start()] + converted + match.group()[end - match.start() :]

    return CSS_URL.sub(replace, text)


def srcset_urls(value, base):
    if "data:" in value.lower():
        raise ValueError("Data URLs in srcset require a dedicated parser")
    return ",".join(
        re.sub(r"^(\s*)(\S+)", lambda m: m.group(1) + root_relative(m.group(2), base), item)
        for item in value.split(",")
    )


class HTMLURLs(HTMLParser):
    def __init__(self, content, base):
        super().__init__(convert_charrefs=False)
        self.content = content
        self.base = base
        self.line_starts = [0] + [m.end() for m in re.finditer("\n", content)]
        self.changes = []
        self.in_style = False

    def position(self):
        line, column = self.getpos()
        return self.line_starts[line - 1] + column

    def handle_starttag(self, tag, attrs):
        if tag == "base":
            raise ValueError(f"Unexpected base element in {self.base}")
        if tag == "style":
            self.in_style = True
        raw = self.get_starttag_text()
        start = self.position()
        if self.content[start : start + len(raw)] != raw:
            raise ValueError(f"Could not locate HTML tag in {self.base}")
        position = re.match(r"<[^\s/>]+", raw).end()
        while position < len(raw):
            match = ATTRIBUTE.match(raw, position)
            if not match:
                if raw[position:].strip() not in (">", "/>"):
                    raise ValueError(f"Unexpected HTML attribute syntax in {self.base}: {raw[position:position + 80]!r}")
                break
            position = match.end()
            name = match.group(1).lower()
            group = next((i for i in (2, 3, 4) if match.group(i) is not None), None)
            if group is None:
                continue
            value = match.group(group)
            if name in URL_ATTRIBUTES:
                converted = root_relative(value, self.base)
            elif name == "srcset":
                converted = srcset_urls(value, self.base)
            elif name == "style":
                converted = css_urls(value, self.base)
            else:
                continue
            if converted != value:
                self.changes.append((start + match.start(group), start + match.end(group), converted))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag == "style":
            self.in_style = False

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            converted = css_urls(data, self.base)
            if converted != data:
                start = self.position()
                self.changes.append((start, start + len(data), converted))

    def result(self):
        self.feed(self.content)
        self.close()
        result = self.content
        for start, end, value in reversed(self.changes):
            result = result[:start] + value + result[end:]
        return result


def updates():
    changes = []
    for path in sorted(ROOT.rglob("*")):
        if path.suffix not in (".html", ".css") or path.relative_to(ROOT) in NON_HTML:
            continue
        content = path.read_bytes().decode("utf-8")
        base = ORIGIN + "/" + quote(path.relative_to(ROOT).as_posix(), safe="/")
        updated = HTMLURLs(content, base).result() if path.suffix == ".html" else css_urls(content, base)
        if updated != content:
            changes.append((path, updated.encode("utf-8")))
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report changes without writing files")
    args = parser.parse_args()
    changes = updates()
    if args.check:
        print(f"{len(changes)} files need updates")
        raise SystemExit(bool(changes))
    for path, content in changes:
        path.write_bytes(content)
    print(f"Updated {len(changes)} files")


if __name__ == "__main__":
    main()
