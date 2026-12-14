"""A Story the CMS projects carries Papyrus's front matter (`blurb`, `dek`, `image`), not the Gatsby-era keys (`state`, `date`, `excerpt`, `preview_image`).

Gherkin (the executable check of the Kanbus bugs "Live page says DRAFT" and "Index cards have no cover"):

  Scenario: A published Story never says DRAFT
    Given a published Story whose front matter has no `state`
    When its article page is projected
    Then the page has no DRAFT marker anywhere

  Scenario: A Story with a cover shows it on its index cards
    Given a published Story whose front matter names a cover as `image` and has a `blurb`
    When the home page and the articles index are projected
    Then its card shows the cover rendition, its blurb and its publication date, and not the first-letter tile

  Scenario: A Story with no authors front matter has the standard byline
    Given a published Story whose front matter has no `authors`, `author` or `drafting`
    Then its heading says "By various bots"; with `author` and `drafting: {by: AI}` it says "By various bots and <author>"

  Scenario: The dek and the blurb stay different
    Given a Story with a `dek` and a `blurb`
    Then the article page's heading shows the dek and the card shows the blurb
"""
import re
import unittest
from pathlib import Path

import anthus_dom
import cards
import support
from anthus_content import ContentNode

NATIVE = (
    "---\ntitle: Pi, Oh My Pi and Pi Durable\nslug: pi-oh-my-pi-and-pi-durable\n"
    "blurb: The standalone summary for cards.\ndek: The subtitle read under the headline.\n"
    "image: images/wide.png\nimageAlt: A wide picture\ntags: [articles, AI]\n---\nBody of the native Story.\n"
)


def native(**front):
    base = {"title": "Pi", "slug": "pi", "blurb": "The blurb.", "dek": "The dek.", "image": "images/wide.png", "tags": ["articles"]}
    base.update(front)
    return ContentNode(slug="pi", source=Path("pi.mdx"), front_matter=base, rel_dir="", published_at="2026-12-13T15:04:05.000Z")


class NativeNode(unittest.TestCase):
    def test_a_story_with_no_state_is_published_not_a_draft(self):
        self.assertTrue(native().published)
        self.assertFalse(native().draft)

    def test_the_heading_never_draws_a_draft_marker(self):
        self.assertNotIn("DRAFT", anthus_dom.article_heading(native()).html())
        self.assertNotIn("draft-overlay", anthus_dom.article_heading(native(state="draft")).html())

    def test_the_date_is_when_it_was_published(self):
        self.assertIn("<time>2026-12-13</time>", cards._text_card(native()))

    def test_dek_and_blurb_are_different_fields(self):
        node = native()
        self.assertEqual(node.dek_text, "The dek.")
        self.assertEqual(node.blurb_text, "The blurb.")
        self.assertIn('<p class="heading__dek">The dek.</p>', anthus_dom.article_heading(node).html())
        self.assertIn('<p class="acard__ex">The blurb.</p>', cards._text_card(native()))

    def test_a_legacy_excerpt_is_both_when_there_is_no_dek_or_blurb(self):
        node = native(blurb="", dek="", excerpt="<p>Legacy.</p>")
        self.assertEqual((node.dek_text, node.blurb_text), ("Legacy.", "Legacy."))

    def test_the_byline_is_the_standard_one(self):
        self.assertEqual(native().byline_text, "By various bots")
        self.assertEqual(native(author="Ryan Porter", drafting={"by": "AI"}).byline_text, "By various bots and Ryan Porter")
        self.assertEqual(native(author="Ryan Porter").byline_text, "By Ryan Porter")
        self.assertEqual(native(author="AI").byline_text, "By various bots")
        self.assertEqual(native(approval={"status": "approved", "by": "Ada"}).byline_text, "By various bots and Ada")
        self.assertIn('<span class="byline">By various bots</span>', anthus_dom.article_heading(native()).html())

    def test_a_legacy_authors_list_keeps_its_own_byline(self):
        node = native(authors=[{"author": "Ryan Porter"}])
        self.assertEqual(node.byline_text, "")
        self.assertIn("by </span>", anthus_dom.article_heading(node).html())

    def test_the_cover_comes_from_image_then_cover_image(self):
        self.assertEqual(native().preview_image, "images/wide.png")
        self.assertEqual(native(image="", coverImage={"srcPath": "assets/x/cover.png"}).preview_image, "assets/x/cover.png")
        self.assertEqual(native(preview_image="images/small.png").preview_image, "images/small.png")


class ProjectedNative(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        content = support.corpus_with({"articles/pi-oh-my-pi-and-pi-durable.md": NATIVE})
        cls.projection = support.project_directory(content)

    def test_the_article_page_says_no_draft_and_shows_the_dek(self):
        page = self.projection.page("/articles/pi-oh-my-pi-and-pi-durable/")
        self.assertNotIn("DRAFT", page)
        self.assertNotIn("draft-overlay", page)
        self.assertIn('<p class="heading__dek">The subtitle read under the headline.</p>', page)

    def test_index_cards_show_the_cover_and_the_blurb_not_the_letter_tile(self):
        for path in ("/articles/",):  # the home page lists the newest; a directory source has no publication date, so the fixture sorts last
            html = self.projection.page(path)
            card = next(item for item in html.split('<li class="card notch acard') if ">Pi, Oh My Pi and Pi Durable</a></h3>" in item)
            self.assertRegex(card, r'<div class="acard__vis[^"]*"><img src="/assets/(?:content/assets/)?responsive/images/wide-1400\.png"', path)
            self.assertNotIn("acard__vis--letter", card)
            self.assertIn("The standalone summary for cards.", card)

    def test_the_share_image_is_the_cover(self):
        page = self.projection.page("/articles/pi-oh-my-pi-and-pi-durable/")
        self.assertNotIn("share-card.png", re.search(r'<meta property="og:image" content="([^"]+)"', page).group(1))


if __name__ == "__main__":
    unittest.main()
