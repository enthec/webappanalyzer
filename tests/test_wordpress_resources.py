"""Regression cases for resource-based WordPress matches in issue #223."""

import json
from pathlib import Path
import re
import unittest

from bs4 import BeautifulSoup


CATALOG = Path(__file__).resolve().parents[1] / "src/technologies/w.json"
WORDPRESS = json.loads(CATALOG.read_text(encoding="utf-8"))["WordPress"]


def matches_resource_rules(html):
    page = BeautifulSoup(html, "html.parser")
    if any(page.select_one(selector) for selector in WORDPRESS["dom"]):
        return True
    if any(re.search(pattern, html, re.I) for pattern in WORDPRESS.get("html", [])):
        return True
    return any(
        re.search(pattern, script["src"], re.I)
        for script in page.select("script[src]")
        for pattern in WORDPRESS["scriptSrc"]
    )


class WordPressResourceTests(unittest.TestCase):
    content = '<link rel="stylesheet" href="https://cdn.example/wp-content/theme.css">'
    includes = '<link rel="stylesheet" href="/wp-includes/css/blocks.css">'

    def test_isolated_resources(self):
        for html in (
            self.content,
            self.includes,
            '<link rel="preconnect" href="https://s1.wp.com">',
            '<script src="https://cdn.example/wp-content/widget.js"></script>',
            self.content + self.content,
        ):
            with self.subTest(html=html):
                self.assertFalse(matches_resource_rules(html))

    def test_corroborating_stylesheets_in_either_order(self):
        for first, last in ((self.content, self.includes), (self.includes, self.content)):
            with self.subTest(first=first):
                self.assertTrue(matches_resource_rules(first + '<meta charset="utf-8">' + last))

    def test_block_editor_markup(self):
        self.assertTrue(matches_resource_rules(
            '<div class="wp-block-group"><div class="wp-block-image"></div></div>'
        ))

    def test_script_filename_and_hostname_boundaries(self):
        cases = {
            "/wp-includes/js/wp-embed.min.js?ver=6.8": True,
            "wp-embed.min.js": True,
            "//wp-static.assets.sh/theme.js": True,
            "/theme/wp-embed.min.js.map": False,
            "/assets/backup-wp-embed.min.js": False,
            "/analytics.js?file=/wp-embed.min.js": False,
            "https://other.example/wp-static.assets.sh/widget.js": False,
            "https://other-wp-static.assets.sh/widget.js": False,
        }
        for src, expected in cases.items():
            with self.subTest(src=src):
                self.assertEqual(matches_resource_rules(f'<script src="{src}"></script>'), expected)
