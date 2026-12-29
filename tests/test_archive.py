import importlib.util
import json
import subprocess
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("build_archive", ROOT / "tools" / "build_archive.py")
archive = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(archive)


class Ids(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        identifier = dict(attrs).get("id")
        if identifier:
            self.ids.add(identifier)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"href", "src"} and value:
                self.urls.append(value)


class Frames(HTMLParser):
    def __init__(self):
        super().__init__()
        self.frames = []

    def handle_starttag(self, tag, attrs):
        if tag == "iframe":
            self.frames.append(dict(attrs))


class ArchiveTests(unittest.TestCase):
    def test_preparation_preserves_existing_anchors_and_is_idempotent(self):
        original = (
            '<html><head><meta charset="UTF-8"></head><body>'
            '<a name="old-anchor"></a><h2 id="old-story">First</h2>'
            '<h2>Second</h2><h2 id="verhaal-2000-001">Third</h2>'
            '<h2 id=legacy>Fourth</h2></body></html>'
        )
        prepared = archive.prepare_page(original, 2000)
        self.assertIn('name="old-anchor"', prepared)
        self.assertIn('id="old-story"', prepared)
        self.assertIn('id="verhaal-2000-002"', prepared)
        self.assertIn('<h2 id=legacy>Fourth</h2>', prepared)
        self.assertEqual(prepared.count('src="js/archive-media.js"'), 1)
        self.assertIn('aria-label="Main navigation"', prepared)
        self.assertIn('href="index.html#verhalen">Stories</a>', prepared)
        self.assertEqual(prepared, archive.prepare_page(prepared, 2000))

    def test_preparation_rejects_conflicting_or_malformed_heading_ids(self):
        for heading in ('<h2 id=old id="new">Title</h2>', '<h2 id=old">Title</h2>'):
            with self.subTest(heading=heading), self.assertRaises(ValueError):
                archive.prepare_page(f'<head></head><body>{heading}</body>', 2000)

    def test_malformed_consecutive_headings_do_not_capture_article_text(self):
        headings = archive.Headings()
        headings.feed('<h2 id="one">First<h2 id="two">Second<p>Long article text')
        headings.finish()
        self.assertEqual(headings.headings, [("one", "First"), ("two", "Second")])

    def test_categories_handle_mixed_case_and_unknown_titles(self):
        self.assertEqual(archive.category("Trailrun in Bouillon"), "trail")
        self.assertEqual(archive.category("Bike to Tallinn"), "fiets")
        self.assertEqual(archive.category("Trekking in Corsica"), "bergen")
        self.assertEqual(archive.category("A concert"), "overig")

    def test_index_is_current_and_all_story_links_resolve(self):
        subprocess.run(
            [sys.executable, str(ROOT / "tools" / "build_archive.py"), "--check"],
            check=True,
            capture_output=True,
            text=True,
        )
        stories = json.loads((ROOT / "data" / "archive.json").read_text(encoding="utf-8"))
        self.assertGreater(len(stories), 0)
        page_ids = {}
        for story in stories:
            filename, identifier = story["url"].split("#", 1)
            if filename not in page_ids:
                page = Ids()
                page.feed((ROOT / filename).read_text(encoding="utf-8"))
                page_ids[filename] = page.ids
            self.assertIn(identifier, page_ids[filename], story["url"])

    def test_every_year_remains_linked_from_home(self):
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        for year in range(1988, 2026):
            filename = (
                "verhalen-2025.html" if year == 2025
                else f"{year}.{'html' if year >= 2014 else 'htm'}"
            )
            self.assertIn(f'href="{filename}"', home)
            self.assertTrue((ROOT / filename).is_file())

    def test_home_and_archive_navigation_use_english(self):
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('<html lang="en-GB">', home)
        self.assertIn("Search the stories", home)
        self.assertIn("Story titles remain in their original language", home)
        self.assertIn("34 kilometres", home)
        for year, path in archive.page_paths():
            with self.subTest(page=path.name):
                page = path.read_text(encoding="utf-8")
                self.assertIn(archive.TOPBAR.strip(), page)
                self.assertNotIn("YouTube-video uit het Berggeit-archief", page)
                self.assertNotIn("Bekijk de video op YouTube", page)

    def test_calculators_keep_existing_controls_in_english(self):
        page = (ROOT / "calculators.htm").read_text(encoding="utf-8")
        self.assertIn('<html lang="en-GB">', page)
        for action in ("compute_vo2max", "compute_vetpercent", "compute_energy", "compute"):
            self.assertIn(f'onclick="{action}(this.form)"', page)
        self.assertIn('value="Calculate BMI"', page)
        self.assertIn('name=sex value="vrouw"> F', page)

    def test_homepage_local_links_and_fragments_exist(self):
        home = ROOT / "index.html"
        links = Links()
        links.feed(home.read_text(encoding="utf-8"))
        for url in links.urls:
            parts = urlsplit(url)
            if parts.scheme or parts.netloc:
                continue
            target = ROOT / unquote(parts.path) if parts.path else home
            self.assertTrue(target.is_file(), url)
            if parts.fragment:
                page = Ids()
                page.feed(target.read_text(encoding="utf-8"))
                self.assertIn(parts.fragment, page.ids, url)

    def test_archive_embeds_have_accessible_titles_and_lazy_loading(self):
        frames = Frames()
        for _, path in archive.page_paths():
            frames.feed(path.read_text(encoding="utf-8"))
        self.assertGreater(len(frames.frames), 0)
        for frame in frames.frames:
            self.assertTrue(frame.get("title"), frame.get("src"))
            self.assertEqual(frame.get("loading"), "lazy", frame.get("src"))
        self.assertTrue(any("youtube-nocookie.com/embed/" in frame.get("src", "") for frame in frames.frames))

    def test_nested_archive_uses_the_site_root_as_its_base(self):
        nested = (ROOT / "images" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<base href="../">', nested)
        self.assertIn('src="js/archive-media.js"', nested)
        self.assertTrue((ROOT / "css" / "stylesheet2.css").is_file())
        self.assertTrue((ROOT / "images" / "header.png").is_file())


if __name__ == "__main__":
    unittest.main()
