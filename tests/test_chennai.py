import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parent.parent
PAGES = ("chennai_index.htm", "chennai.htm", "chennai_2009.htm", "chennai_2009_2.htm")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = set()
        self.urls = []
        self.frames = []
        self.images = []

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
        if tag == "img":
            self.images.append(attrs)


class ChennaiTests(unittest.TestCase):
    def test_india_2000_has_photo_preview_and_full_album_link(self):
        index = (ROOT / "chennai_index.htm").read_text(encoding="utf-8")
        section = index.split('id="CHENNAI_2000"', 1)[1].split("</article>", 1)[0]
        page = Page()
        page.feed(section)
        self.assertIn("https://photos.app.goo.gl/GKWRUbpKmZFHicZ96", page.urls)
        self.assertGreaterEqual(len(page.images), 4)
        for image in page.images:
            with self.subTest(image=image.get("src")):
                self.assertTrue(image.get("alt"))
                self.assertEqual(image.get("loading"), "lazy")
                self.assertTrue((ROOT / image["src"]).is_file())
        self.assertNotIn("No photos, no videos", section)

    def test_nagala_trek_has_photo_preview_and_full_album_link(self):
        story = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_NAGALA17"></a>', 1)[1].split(
            '<a name="CHENNAI_HOLE"></a>', 1
        )[0]
        gallery = section.split('<div class="chennai-photo-grid"', 1)[1].split("</div>", 1)[0]
        page = Page()
        page.feed(gallery)
        self.assertIn("https://photos.app.goo.gl/UAvaT1iAy1yuukqW8", section)
        self.assertGreaterEqual(len(page.images), 4)
        for image in page.images:
            with self.subTest(image=image.get("src")):
                self.assertTrue(image.get("alt"))
                self.assertEqual(image.get("loading"), "lazy")
                self.assertTrue((ROOT / image["src"]).is_file())
        self.assertNotIn("Flickr photo album (link removed)", section)

    def test_building_entries_include_context_and_correct_egmore_architects(self):
        spring = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        autumn = (ROOT / "chennai_2009_2.htm").read_text(encoding="utf-8")
        for text, anchor, detail in (
            (spring, "CHENNAI_BHARAT_ASSURANCE_BUILDING", "Kardyl Building"),
            (spring, "CHENNAI_STUDENTS_HOME", "students of limited means"),
            (spring, "CHENNAI_RAMAKRISHNA", "several religious traditions"),
            (autumn, "CHENNAI_CENTRAL_STATION", "opened in 1873"),
            (autumn, "CHENNAI_RAJAJI_SALAI", "formerly First Line Beach"),
            (autumn, "CHENNAI_GENERAL_POST_OFFICE", "opened in 1884"),
            (autumn, "CHENNAI_VICTORIA_HALL", "former town hall"),
            (autumn, "CHENNAI_EGMORE", "Henry Irwin and E. C. Bird"),
        ):
            with self.subTest(entry=anchor):
                section = text.split(f'<a name="{anchor}"></a>', 1)[1].split("<h2", 2)[1]
                self.assertIn(detail, section)

    def test_homepage_highlights_chennai_blogs(self):
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        nav = home.split('<nav class="site-nav"', 1)[1].split("</nav>", 1)[0]
        hero = home.split('<section class="hero"', 1)[1].split("</section>", 1)[0]
        feature = home.split('<section class="chennai-feature"', 1)[1].split("</section>", 1)[0]
        for area in (nav, hero, feature):
            self.assertIn('href="chennai_index.htm"', area)
        self.assertIn('src="mamma4.JPG"', feature)
        self.assertTrue((ROOT / "mamma4.JPG").is_file())
        self.assertLess(home.index('class="chennai-feature"'), home.index('id="archief"'))

    def test_navigation_and_footer_are_in_english(self):
        for filename in PAGES:
            with self.subTest(page=filename):
                text = (ROOT / filename).read_text(encoding="utf-8")
                self.assertIn('href="index.html#archief">Archive</a>', text)
                self.assertIn("STORIES FROM THE ROAD", text)
                self.assertIn("Stories from the road · Since 1988", text)

    def test_archive_notice_is_removed(self):
        for filename in PAGES:
            with self.subTest(page=filename):
                text = (ROOT / filename).read_text(encoding="utf-8")
                self.assertNotIn('class="chennai-notice"', text)

    def test_representative_corrections(self):
        story = (ROOT / "chennai.htm").read_text(encoding="utf-8")
        self.assertIn("The breakfast isn't good either", story)
        self.assertIn("customs vary from person to person and place to place", story)
        self.assertNotRegex(story, r"Indi[eë]rs kunnen niet zwemmen")
        self.assertNotIn("gehandicapten parias", story)

        later = (ROOT / "chennai_2009_2.htm").read_text(encoding="utf-8")
        self.assertIn("personal space and respect for each other's boundaries", later)
        self.assertNotIn("Groot eergevoel ook wel die", later)

    def test_autumn_2009_story_is_translated(self):
        story = (ROOT / "chennai_2009_2.htm").read_text(encoding="utf-8")
        self.assertIn('<html lang="en">', story)
        self.assertIn("Frederik starts the 2010 cycling season", story)
        self.assertIn("dividing 3 bats among the young kids", story)
        self.assertIn("Finishing time: 1 hour 34 minutes (21 km)", story)

    def test_spring_2009_uses_responsive_media_layout(self):
        story = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        self.assertIn('class="main chennai-article chennai-spring"', story)
        section = story.split('<a name="CHENNAI_KALAKSHETRA"></a>', 1)[1].split(
            '<a name="CHENNAI_THEOSOPHICAL_SOCIETY"></a>', 1
        )[0]
        self.assertIn("</iframe></td></tr></table>", section)
        self.assertNotIn("</iframe>td>", section)

    def test_ramakrishna_temple_section_embeds_video(self):
        story = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_RAMAKRISHNA"></a>', 1)[1].split(
            '<a name="CHENNAI_1000_LIGHTS"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/iDnv0bUOO0g",
            [frame.get("src") for frame in page.frames],
        )

    def test_high_court_section_uses_playlist_without_duplicate_video(self):
        story = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_HIGHCOURT"></a>', 1)[1].split(
            '<a name="CHENNAI_EPICENTER"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn(
            "https://www.youtube.com/embed/videoseries?list=PL0A62A1E5E2B2954F",
            [frame.get("src") for frame in page.frames],
        )
        self.assertNotIn("https://www.youtube-nocookie.com/embed/o0JeBFRJWpA", page.urls)

    def test_parthasarathy_temple_uses_playlist_without_duplicate_video(self):
        story = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_PARTHASARATHY"></a>', 1)[1].split(
            '<a name="CHENNAI_MARKET"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/videoseries?list=PL31B92489E7AADCC8",
            [frame.get("src") for frame in page.frames],
        )
        self.assertNotIn("https://www.youtube-nocookie.com/embed/O_3SE_KS-I4", page.urls)

    def test_market_playlist_replaces_duplicate_individual_embeds(self):
        story = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_MARKET"></a>', 1)[1].split(
            '<a name="CHENNAI_BHARAT_ASSURANCE_BUILDING"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/videoseries?list=PLAD88F1277B168D45",
            [frame.get("src") for frame in page.frames],
        )
        for video in ("quaFKQ2OU1o", "dSgSwENFkss", "6kik0_ZvXDI"):
            self.assertNotIn(f"https://www.youtube.com/embed/{video}", page.urls)

    def test_2009_playlists_have_visible_labels_and_matching_links(self):
        for filename in ("chennai_2009.htm", "chennai_2009_2.htm"):
            story = (ROOT / filename).read_text(encoding="utf-8")
            page = Page()
            page.feed(story)
            playlist_frames = [
                frame for frame in page.frames
                if urlsplit(frame.get("src", "")).path == "/embed/videoseries"
            ]
            blocks = re.findall(
                r'<div class="chennai-playlist">.*?</iframe>\s*</div>', story, re.DOTALL
            )
            with self.subTest(page=filename):
                self.assertEqual(len(blocks), len(playlist_frames))
                self.assertGreater(len(blocks), 0)
            for block in blocks:
                with self.subTest(page=filename, block=block):
                    group = Page()
                    group.feed(block)
                    self.assertEqual(len(group.frames), 1)
                    playlist = parse_qs(urlsplit(group.frames[0]["src"]).query)["list"][0]
                    self.assertIn("Video playlist:", block)
                    self.assertIn("See all videos on YouTube", block)
                    self.assertIn(f"https://www.youtube.com/playlist?list={playlist}", group.urls)

    def test_chennai_playlists_are_available_in_relevant_sections(self):
        story = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        index = (ROOT / "chennai_index.htm").read_text(encoding="utf-8")
        sections = (
            (story.split('<a name="CHENNAI_MARKET"></a>', 1)[1].split(
                '<a name="CHENNAI_BHARAT_ASSURANCE_BUILDING"></a>', 1
            )[0], "PLAD88F1277B168D45"),
            (story.split('<a name="T_NAGAR"></a>', 1)[1].split("<h2", 1)[1].split(
                "<h2", 1
            )[0], "PL6EF37A05364CA410"),
            (index.split('id="CHENNAI_2009"', 1)[1].split("</article>", 1)[0],
             "PL897D7D2936C6A590"),
        )
        for section, playlist in sections:
            with self.subTest(playlist=playlist):
                page = Page()
                page.feed(section)
                self.assertIn(
                    f"https://www.youtube-nocookie.com/embed/videoseries?list={playlist}",
                    [frame.get("src") for frame in page.frames],
                )
                self.assertIn(f"https://www.youtube.com/playlist?list={playlist}", page.urls)

    def test_half_marathon_section_embeds_race_videos(self):
        story = (ROOT / "chennai_2009_2.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_MARATHON_DAY"></a>', 1)[1].split(
            '<a name="CHENNAI_EGMORE"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/cM1FGUARmi0",
            [frame.get("src") for frame in page.frames],
        )
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/uC5xqJlGrCY",
            [frame.get("src") for frame in page.frames],
        )

    def test_nagala_trek_section_embeds_video(self):
        story = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_NAGALA17"></a>', 1)[1].split(
            '<a name="CHENNAI_HOLE"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/jDFRPVNJPpA",
            [frame.get("src") for frame in page.frames],
        )

    def test_akshay_fashion_week_entry_uses_replacement_video(self):
        story = (ROOT / "chennai_2009.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_UNBUTTONED"></a>', 1)[1].split(
            '<a name="CHENNAI_YEVANO"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn("https://www.youtube.com/watch?v=ytIm5z7T54g", page.urls)
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/ytIm5z7T54g",
            [frame.get("src") for frame in page.frames],
        )
        self.assertFalse(any("mYhytQIKjnY" in url for url in page.urls))

    def test_kalakshetra_section_embeds_dance_videos(self):
        story = (ROOT / "chennai_2009_2.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_KALASHETRA"></a>', 1)[1].split(
            '<a name="CHENNAI_MAMALLAPURAM"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        paths = [urlsplit(frame["src"]).path for frame in page.frames]
        for video in ("TdBQ1Est1PA", "rITvpo2cdNk", "KQIvlCv1iQM"):
            with self.subTest(video=video):
                self.assertEqual(paths.count(f"/embed/{video}"), 1)

    def test_prem_joshua_section_has_available_replacement_video(self):
        story = (ROOT / "chennai_2009_2.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_PREM_JOSHUA"></a>', 1)[1].split(
            '<a name="CHENNAI_MARATHON_DAY"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/UzVY1AIMI78",
            [frame.get("src") for frame in page.frames],
        )
        self.assertIn("https://www.youtube.com/watch?v=UzVY1AIMI78", page.urls)
        self.assertNotIn("https://www.youtube-nocookie.com/embed/92R9AM96AX4", page.urls)

    def test_2008_diary_uses_existing_photo_and_replacement_videos(self):
        story = (ROOT / "chennai.htm").read_text(encoding="utf-8")
        page = Page()
        page.feed(story)
        self.assertIn("mamma4.JPG", page.urls)
        self.assertTrue((ROOT / "mamma4.JPG").is_file())
        frames = {urlsplit(frame["src"]).path for frame in page.frames}
        self.assertIn("/embed/lAR9fuqaf8c", frames)
        self.assertIn("/embed/EDwb9jOVRtU", frames)
        self.assertNotIn("/embed/m-hCuYjvw2I", frames)
        self.assertNotIn("/embed/NUXO8gjTom8", frames)

    def test_2008_diary_remaining_entries_are_translated(self):
        story = (ROOT / "chennai.htm").read_text(encoding="utf-8")
        self.assertIn('<html lang="en">', story)
        self.assertIn("Tuesday - a walk along the sea", story)
        self.assertIn("Sunday excursion to", story)
        self.assertIn("the turn-off to Fisherman's Cove is on the right", story)
        self.assertIn("how best to help", story)

    def test_jai_ho_concert_embeds_playlist(self):
        story = (ROOT / "chennai_2009_2.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_ARRAHMAN"></a>', 1)[1].split(
            '<a name="CHENNAI_MARATHON"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/videoseries?list=PL04763FDA0280E3D3",
            [frame.get("src") for frame in page.frames],
        )
        self.assertIn("https://www.youtube.com/playlist?list=PL04763FDA0280E3D3", page.urls)
        self.assertNotIn("https://www.youtube-nocookie.com/embed/dDW2Q8Lhb3Y", page.urls)

    def test_frank_vandenbroucke_tribute(self):
        story = (ROOT / "chennai_2009_2.htm").read_text(encoding="utf-8")
        section = story.split('<a name="CHENNAI_VDB"></a>', 1)[1].split(
            '<a name="CHENNAI_JAI_HO"></a>', 1
        )[0]
        page = Page()
        page.feed(section)
        self.assertIn(
            "https://www.youtube-nocookie.com/embed/dR7xJpBkHxY",
            [frame.get("src") for frame in page.frames],
        )
        self.assertIn("https://www.youtube.com/watch?v=dR7xJpBkHxY", page.urls)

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

    def test_autumn_overview_has_replacement_video(self):
        index = (ROOT / "chennai_index.htm").read_text(encoding="utf-8")
        card = index.split('id="CHENNAI_2009_2"', 1)[1].split("</article>", 1)[0]
        page = Page()
        page.feed(card)
        self.assertEqual(len(page.frames), 1)
        self.assertEqual(urlsplit(page.frames[0]["src"]).path, "/embed/4iYpF8XlLu4")

    def test_eastern_body_book_cover_links_to_publisher(self):
        index = (ROOT / "chennai_index.htm").read_text(encoding="utf-8")
        self.assertIn(
            '<a href="https://www.penguinrandomhouse.com/books/197177/'
            'eastern-body-western-mind-by-anodea-judith/"><img src="eastern_body.jpg"',
            index,
        )

    def test_chennai_trekkers_links_point_to_club_page(self):
        for filename in ("chennai_index.htm", "chennai_2009.htm", "fashion.htm"):
            with self.subTest(page=filename):
                page = Page()
                page.feed((ROOT / filename).read_text(encoding="utf-8"))
                self.assertIn("https://www.strava.com/clubs/chennaitrekkingclub", page.urls)
                self.assertFalse(any("chennaitrekkers.org" in url for url in page.urls))


if __name__ == "__main__":
    unittest.main()
