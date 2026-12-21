"""Crawler-visible tags stay consistent across both page templates."""
import json
import unittest
from html.parser import HTMLParser
from importlib import import_module

from site_chrome import SITE, head


class Head(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.meta = {}
        self.links = {}
        self.schema = ""
        self.in_schema = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta":
            key = attrs.get("property") or attrs.get("name")
            if key:
                self.meta.setdefault(key, []).append(attrs.get("content"))
        elif tag == "link":
            self.links.setdefault(attrs.get("rel"), []).append(attrs.get("href"))
        elif tag == "script":
            self.in_schema = attrs.get("type") == "application/ld+json"

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False

    def handle_data(self, data):
        if self.in_schema:
            self.schema += data


class SocialMetadataTest(unittest.TestCase):
    def social(self, output, route, title, desc, kind):
        parser = Head(output)
        url = f"{SITE}/{route}"
        image = f"{SITE}/assets/social/wpai-share.png"
        for key, value in {
            "og:title": title, "og:description": desc, "og:url": url,
            "og:type": kind, "og:site_name": "WordPress Agent Experience",
            "og:locale": "en_US", "og:image": image, "og:image:width": "1200",
            "og:image:height": "630", "og:image:type": "image/png",
            "twitter:card": "summary_large_image", "twitter:image": image,
            "twitter:title": title, "twitter:description": desc, "twitter:site": "@patilswapnilv",
        }.items():
            self.assertEqual(parser.meta.get(key), [value], key)
        self.assertEqual(parser.meta["og:image:alt"], parser.meta["twitter:image:alt"])
        self.assertEqual(parser.links["canonical"], [url])
        self.assertEqual(parser.links["manifest"], [f"{SITE}/site.webmanifest"])
        self.assertEqual(parser.links["apple-touch-icon"], [f"{SITE}/apple-touch-icon.png"])
        self.assertEqual(set(parser.links["icon"]), {f"{SITE}/favicon.svg", f"{SITE}/favicon-32x32.png"})
        data = json.loads(parser.schema)
        self.assertEqual((data["name"], data["description"], data["url"]), (title, desc, url))

    def test_generated_home_and_nested_doc(self):
        self.social(head("WPAI", ".", "Open research", ""), "", "WPAI", "Open research", "website")
        title = "Docs & notes"
        desc = 'A "quoted" summary with </script> inside'
        self.social(head(title, "..", desc, "docs/guide.html"), "docs/guide.html", title, desc, "website")

    def test_legacy_report_uses_its_own_title_and_canonical(self):
        html = '<head><title>Choices &amp; evidence</title><meta name="description" content="Notes &amp; data"></head><body></body>'
        output = import_module("build-pages").with_site_chrome(html, "benchmarks/pilot/index.html")
        self.social(output, "benchmarks/pilot/", "Choices & evidence", "Notes & data", "article")
