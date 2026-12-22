"""Regression tests for bounded, public-only discovery notifications."""
import unittest
from tools.notify_discovery import BASE, canonical_urls, select_urls


class DiscoveryTests(unittest.TestCase):
    def test_sitemap_and_changed_article(self):
        urls=[BASE,BASE+"topics/",BASE+"connections/",BASE+"articles/new/",BASE+"articles/other/"]
        xml='<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in urls)+'</urlset>'
        self.assertEqual(canonical_urls(xml),urls)
        self.assertEqual(select_urls(urls,["articles/new/article.md"]),urls[:-1])
        self.assertEqual(select_urls(urls,["engine/semantic.py"]),urls)
        self.assertEqual(select_urls(urls,["README.md"]),[])
        self.assertEqual(select_urls(urls,None),urls)

    def test_rejects_outside_project_and_duplicates(self):
        for url in ("https://example.invalid/cerebro/", "https://khalid-saqr.github.io/", BASE+"?draft=1"):
            xml='<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+url+'</loc></url></urlset>'
            with self.assertRaises(ValueError):
                canonical_urls(xml)
        with self.assertRaises(ValueError):
            canonical_urls('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+BASE+'</loc></url><url><loc>'+BASE+'</loc></url></urlset>')


if __name__=="__main__":
    unittest.main()
