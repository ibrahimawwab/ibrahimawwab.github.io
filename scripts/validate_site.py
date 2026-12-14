#!/usr/bin/env python3
"""Dependency-free quality checks for the Ibrahim Awwab static website."""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = "https://ibrahimawwab.github.io"
PERSON_ID = SITE_URL + "/#person"
ALLOWED_SAME_AS = {
    "https://www.linkedin.com/in/ibrahimawwab/",
    "https://github.com/ibrahimawwab",
    "https://www.instagram.com/beingibrahimawwab/",
    "https://medium.com/@ibrahimawwab.com",
}
ERRORS: list[str] = []


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.canonicals: list[str] = []
        self.hrefs: list[str] = []
        self.srcs: list[str] = []
        self.jsonld: list[str] = []
        self._capture_jsonld = False
        self._jsonld_chunks: list[str] = []
        self._capture_title = False
        self._title_chunks: list[str] = []
        self.title_count = 0
        self.h1_count = 0
        self.lang = ""
        self.viewport = False
        self.images_without_alt: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        tag = tag.lower()
        if tag == "html":
            self.lang = a.get("lang") or ""
        if tag == "meta" and (a.get("name") or "").lower() == "viewport":
            self.viewport = True
        if tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            if a.get("href"):
                self.canonicals.append(a["href"])
        if tag in {"a", "link"} and a.get("href"):
            self.hrefs.append(a["href"])
        if a.get("src"):
            self.srcs.append(a["src"])
        if tag == "img" and "alt" not in a:
            self.images_without_alt.append(a.get("src") or "(image without src)")
        if tag == "h1":
            self.h1_count += 1
        if tag == "title":
            self.title_count += 1
            self._capture_title = True
            self._title_chunks = []
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self._capture_jsonld = True
            self._jsonld_chunks = []

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self._capture_title = False
        if tag == "script" and self._capture_jsonld:
            self.jsonld.append("".join(self._jsonld_chunks).strip())
            self._capture_jsonld = False

    def handle_data(self, data: str) -> None:
        if self._capture_jsonld:
            self._jsonld_chunks.append(data)
        if self._capture_title:
            self._title_chunks.append(data)


def fail(message: str) -> None:
    ERRORS.append(message)


def walk_json(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk_json(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_json(child)


def local_target(raw_url: str) -> Path | None:
    parts = urlsplit(raw_url)
    if parts.scheme or parts.netloc or raw_url.startswith("//"):
        return None
    path = parts.path
    if not path:
        return None
    target = (ROOT / path.lstrip("/")).resolve()
    if not target.is_relative_to(ROOT.resolve()):
        return None
    if path.endswith("/") or target.is_dir():
        target = target / "index.html"
    return target


def main() -> int:
    html_files = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
    if not html_files:
        fail("No HTML pages were found.")

    all_canonicals: list[str] = []
    all_internal_refs: list[tuple[Path, str]] = []
    jsonld_count = 0

    for path in html_files:
        relative = path.relative_to(ROOT)
        source = path.read_text(encoding="utf-8")
        if r"\n" in source:
            fail(f"{relative}: literal escaped newline sequence remains.")
        if re.search(r"Muhammad Ibrahim Awwab|Dr\.\s+Muhammad Ibrahim|known online as Ibrahim Awwab|By Muhammad Ibrahim", source, re.I):
            fail(f"{relative}: legacy or combined name form remains in public page content.")

        parser = PageParser()
        try:
            parser.feed(source)
            parser.close()
        except Exception as exc:
            fail(f"{relative}: HTML parser error: {exc}")
            continue

        if not parser.lang:
            fail(f"{relative}: missing html lang attribute.")
        if not parser.viewport:
            fail(f"{relative}: missing viewport meta tag.")
        if parser.title_count != 1:
            fail(f"{relative}: expected exactly one title element, found {parser.title_count}.")
        if not parser.canonicals or len(parser.canonicals) != 1:
            fail(f"{relative}: expected exactly one canonical URL, found {len(parser.canonicals)}.")
        else:
            canonical = parser.canonicals[0]
            all_canonicals.append(canonical)
            if not canonical.startswith(SITE_URL + "/"):
                fail(f"{relative}: canonical URL is outside the official site: {canonical}")
        if parser.h1_count < 1:
            fail(f"{relative}: no H1 heading found.")
        for image in parser.images_without_alt:
            fail(f"{relative}: image missing alt attribute: {image}")

        for ref in parser.hrefs + parser.srcs:
            all_internal_refs.append((relative, ref))

        for block in parser.jsonld:
            jsonld_count += 1
            try:
                data = json.loads(block)
            except json.JSONDecodeError as exc:
                fail(f"{relative}: invalid JSON-LD: {exc}")
                continue
            for obj in walk_json(data):
                if obj.get("@type") == "Person":
                    if obj.get("name") != "Ibrahim Awwab":
                        fail(f"{relative}: Person.name must be 'Ibrahim Awwab', found {obj.get('name')!r}.")
                    if obj.get("@id") and obj["@id"] != PERSON_ID:
                        fail(f"{relative}: Person @id is not canonical: {obj['@id']}")
                if "sameAs" in obj and obj.get("@type") == "Person":
                    values = obj["sameAs"]
                    if not isinstance(values, list):
                        values = [values]
                    unknown = sorted(set(values) - ALLOWED_SAME_AS)
                    if unknown:
                        fail(f"{relative}: unreviewed sameAs URLs: {unknown}")

    if len(all_canonicals) != len(set(all_canonicals)):
        fail("Duplicate canonical URLs were found across HTML pages.")

    for page, raw_ref in all_internal_refs:
        target = local_target(raw_ref)
        if target is not None and not target.exists():
            fail(f"{page}: broken local reference {raw_ref!r} (expected {target.relative_to(ROOT) if target.is_relative_to(ROOT) else target}).")

    sitemap_path = ROOT / "sitemap.xml"
    sitemap_urls: list[str] = []
    try:
        sitemap_root = ET.parse(sitemap_path).getroot()
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        sitemap_urls = [node.text or "" for node in sitemap_root.findall("sm:url/sm:loc", ns)]
        if not sitemap_urls:
            fail("sitemap.xml contains no URL entries.")
        if len(sitemap_urls) != len(set(sitemap_urls)):
            fail("sitemap.xml contains duplicate URLs.")
        missing = sorted(set(all_canonicals) - set(sitemap_urls))
        extra = sorted(set(sitemap_urls) - set(all_canonicals))
        if missing or extra:
            fail(f"sitemap.xml does not match page canonicals. Missing: {missing}; extra: {extra}")
    except (OSError, ET.ParseError) as exc:
        fail(f"sitemap.xml is not valid XML: {exc}")

    feed_path = ROOT / "newsroom" / "feed.xml"
    try:
        feed_root = ET.parse(feed_path).getroot()
        items = feed_root.findall("./channel/item")
        if not items:
            fail("newsroom/feed.xml contains no RSS items.")
        sitemap_set = set(sitemap_urls)
        for item in items:
            link = item.findtext("link", default="")
            if link not in sitemap_set:
                fail(f"RSS item URL is missing from sitemap.xml: {link}")
    except (OSError, ET.ParseError) as exc:
        fail(f"newsroom/feed.xml is not valid XML: {exc}")

    robots = ROOT / "robots.txt"
    if not robots.exists() or "Sitemap: " + SITE_URL + "/sitemap.xml" not in robots.read_text(encoding="utf-8"):
        fail("robots.txt does not reference the canonical sitemap.")

    legacy_fragment = ROOT / "ibrahimawwab"
    if legacy_fragment.exists():
        fragment = legacy_fragment.read_text(encoding="utf-8")
        if r"\n" in fragment or re.search(r"Muhammad Ibrahim Awwab|Dr\.\s+Muhammad Ibrahim", fragment, re.I):
            fail("Legacy profile fragment contains escaped newlines or an unsupported combined name.")

    if ERRORS:
        print("SITE VALIDATION FAILED")
        for error in ERRORS:
            print(" - " + error)
        return 1

    print(
        f"SITE VALIDATION PASSED: {len(html_files)} HTML pages, "
        f"{jsonld_count} JSON-LD blocks, {len(sitemap_urls)} sitemap URLs, "
        f"{len(items)} RSS items, local references resolved."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
