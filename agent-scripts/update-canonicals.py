#!/usr/bin/env python3
"""Update archived HTML canonical links and generate the production sitemap."""

import argparse
import re
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parent.parent / "_site"
ORIGIN = "https://www.gov39.archive.gov.ca.gov"
NON_HTML = {Path("feed/index.html"), Path("wp-json/index.html")}
CANONICAL = re.compile(rb'<link rel="canonical" href="([^"]*)" />')
HEAD = re.compile(rb"<head>", re.IGNORECASE)


def page_url(path):
    relative = path.relative_to(ROOT).as_posix()
    if path.name == "index.html":
        relative = relative[: -len("index.html")]
    return ORIGIN + "/" + quote(relative, safe="/")


def canonical_url(page, href):
    url = urlsplit(urljoin(page_url(page), href))
    if (url.scheme, url.netloc) != ("https", urlsplit(ORIGIN).netloc):
        raise ValueError(f"{page}: canonical URL is outside the production domain")
    if url.query or url.fragment:
        raise ValueError(f"{page}: canonical URL has a query or fragment")
    path = unquote(url.path)
    if path.endswith("/index.html"):
        path = path[: -len("index.html")]
    target = ROOT / path.lstrip("/")
    if path.endswith("/"):
        target /= "index.html"
    if not target.resolve().is_relative_to(ROOT.resolve()) or not target.is_file():
        raise ValueError(f"{page}: canonical target does not exist: {path}")
    return ORIGIN + quote(path, safe="/")


def update():
    changes = []
    sitemap_urls = []
    for page in sorted(ROOT.rglob("*.html")):
        relative = page.relative_to(ROOT)
        if relative in NON_HTML:
            continue
        content = page.read_bytes()
        matches = list(CANONICAL.finditer(content))
        if len(matches) > 1 or len(HEAD.findall(content)) != 1:
            raise ValueError(f"{page}: unexpected canonical or head markup")
        # The archived search page's old canonical points to a nonexistent file.
        if relative == Path("serp/serp.html"):
            canonical = page_url(page)
        elif matches:
            canonical = canonical_url(page, matches[0].group(1).decode("ascii"))
        else:
            canonical = page_url(page)
        tag = f'<link rel="canonical" href="{canonical}" />'.encode("ascii")
        if matches:
            match = matches[0]
            updated = content[: match.start()] + tag + content[match.end() :]
        else:
            head = HEAD.search(content)
            newline = b"\r\n" if b"\r\n" in content else b"\n"
            updated = content[: head.end()] + newline + tag + content[head.end() :]
        if updated != content:
            changes.append((page, updated))
        if canonical == page_url(page):
            sitemap_urls.append(canonical)

    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{escape(url)}</loc></url>\n" for url in sorted(sitemap_urls))
        + "</urlset>\n"
    ).encode("utf-8")
    sitemap_path = ROOT / "sitemap.xml"
    if not sitemap_path.exists() or sitemap_path.read_bytes() != sitemap:
        changes.append((sitemap_path, sitemap))
    return changes, len(sitemap_urls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report changes without writing files")
    args = parser.parse_args()
    changes, count = update()
    if args.check:
        print(f"{len(changes)} files need updates; {count} canonical sitemap URLs")
        raise SystemExit(bool(changes))
    for path, content in changes:
        path.write_bytes(content)
    print(f"Updated {len(changes)} files; {count} canonical sitemap URLs")


if __name__ == "__main__":
    main()
