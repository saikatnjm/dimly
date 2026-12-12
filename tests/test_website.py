"""Checks the website stays consistent: bilingual, and its search data matches the page."""

import importlib.util
import json
import re
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
PAGE = (DOCS / "index.html").read_text()


class WebsiteTest(unittest.TestCase):
    def test_every_english_text_has_a_bangla_twin(self):
        body = PAGE[PAGE.index("<body>"):]
        self.assertEqual(body.count('<span lang="en">'), body.count('<span lang="bn">'))

    def test_faq_data_matches_the_visible_faq(self):
        spec = importlib.util.spec_from_file_location("make_faq_data", DOCS / "make-faq-data.py")
        maker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(maker)
        self.assertEqual(maker.generate(PAGE), PAGE, "FAQ data is out of date: run docs/make-faq-data.py")

    def test_structured_data_is_valid_json(self):
        blocks = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', PAGE, re.S)
        self.assertEqual({json.loads(block)["@type"] for block in blocks}, {"SoftwareApplication", "FAQPage"})


    def test_download_links_fetch_the_file_itself(self):
        # Not the releases page: that makes you hunt for the file. CI uploads this name.
        links = re.findall(r"<a [^>]*data-download[^>]*>", PAGE)
        self.assertEqual(len(links), 3)
        for link in links:
            self.assertIn('href="https://github.com/saikatnjm/dimly/releases/latest/download/dimly_latest_all.deb"', link)
        self.assertIn("dimly_latest_all.deb", (DOCS.parent / ".github" / "workflows" / "ci.yml").read_text())


class GuidesTest(unittest.TestCase):
    GUIDES = sorted((DOCS / "guides").glob("*/index.html"))

    def test_there_are_guides(self):
        self.assertGreaterEqual(len(self.GUIDES), 5)

    def test_guides_are_bilingual_with_valid_data(self):
        for page in [DOCS / "guides" / "index.html", *self.GUIDES]:
            with self.subTest(page=page.parent.name):
                text = page.read_text()
                body = text[text.index("<body>"):]
                self.assertEqual(body.count('<span lang="en">'), body.count('<span lang="bn">'))
                for block in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', text, re.S):
                    json.loads(block)
                self.assertNotRegex(text, r"\b(SLUG|PLACEHOLDER|QUESTION|ANSWER)\b")

    def test_every_guide_is_linked_and_in_the_sitemap(self):
        sitemap = (DOCS / "sitemap.xml").read_text()
        index = (DOCS / "guides" / "index.html").read_text()
        for page in self.GUIDES:
            slug = page.parent.name
            with self.subTest(slug=slug):
                self.assertIn(f"/dimly/guides/{slug}/</loc>", sitemap)
                self.assertIn(f'href="{slug}/"', index)
                self.assertIn(f'href="guides/{slug}/"', PAGE)


if __name__ == "__main__":
    unittest.main()
