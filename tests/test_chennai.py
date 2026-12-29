import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent.parent
PAGES = ("chennai_index.htm", "chennai.htm", "chennai_2009.htm", "chennai_2009_2.htm")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = set()
        self.urls = []
        self.frames = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("id", "name"):
            if attrs.get(key):
                self.anchors.add(attrs[key])
        for key in ("href", "src"):
            if attrs.get(key):
                self.urls.append(attrs[key])
        if tag == "iframe":
            self.frames.append(attrs)


class ChennaiTests(unittest.TestCase):
    def test_existing_chennai_fragments_still_resolve(self):
        expected = {
            "chennai_index.htm": {"CHENNAI_2009_2", "CHENNAI_2009", "CHENNAI_2008", "CHENNAI_2001", "CHENNAI_2000"},
            "chennai.htm": {"CHENNAI_CROREPATI", "CHENNAI_RUNNERS"},
            "chennai_2009.htm": {"CHENNAI_HOLE_FIXED", "CHENNAI_PARTHASARATHY"},
            "chennai_2009_2.htm": {"CHENNAI_YOUTUBE_HITS", "CHENNAI_KALASHETRA"},
        }
        for filename, anchors in expected.items():
            with self.subTest(page=filename):
                page = Page()
                page.feed((ROOT / filename).read_text(encoding="utf-8"))
                self.assertTrue(anchors.issubset(page.anchors))

    def test_flickr_media_and_links_are_removed(self):
        for filename in PAGES:
            page = Page()
            page.feed((ROOT / filename).read_text(encoding="utf-8"))
            with self.subTest(page=filename):
                self.assertFalse([url for url in page.urls if "flickr" in url.casefold()])

    def test_chennai_navigation_and_videos_remain_available(self):
        index = Page()
        index.feed((ROOT / PAGES[0]).read_text(encoding="utf-8"))
        for filename in PAGES[1:]:
            self.assertIn(filename, index.urls)
            self.assertTrue((ROOT / filename).is_file())
        self.assertEqual(len(index.frames), 3)
        for filename in PAGES:
            page = Page()
            page.feed((ROOT / filename).read_text(encoding="utf-8"))
            for frame in page.frames:
                self.assertTrue(frame.get("title"), filename)
                self.assertEqual(frame.get("loading"), "lazy", filename)
                if "youtube" in urlsplit(frame.get("src", "")).netloc:
                    self.assertTrue(urlsplit(frame["src"]).path.startswith("/embed/"), filename)


if __name__ == "__main__":
    unittest.main()
