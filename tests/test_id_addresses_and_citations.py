"""Stories are addressed by id, and a citation is a superscript number to the References list, whose entries link to the source with the external-link icon.

Gherkin (the executable check of PPY-326f67):

  Scenario: A Story's address is its id
    Given the site's projection.json sets urls.storyAddress to "id"
    When a Story is projected
    Then its page is stored at <base>/<id>/index.html, its canonical link names /<base>/<id>/<slug>/, and the sitemap lists that address

  Scenario: A citation is a number that links to the References list, and the list links out with the icon
    Given the site's projection.json sets no citations style (Papyrus gives every site the same one)
    When a Story with a [@key] marker and a bibliography entry is projected
    Then the marker is the number linked to the entry under a "References" heading
    And the entry links to the source in a new tab and ends with the external-link icon
"""
import json
import re
import unittest

import support


class IdAddresses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projection = support.project_fixture()

    def test_the_settings_are_on(self):
        settings = json.loads((support.WEB / "projection.json").read_text())
        self.assertEqual(settings["urls"]["storyAddress"], "id")
        self.assertNotIn("inline", settings["citations"] if isinstance(settings["citations"], dict) else {})

    def test_a_story_is_stored_at_its_id_and_its_canonical_link_names_the_id_and_slug(self):
        address = self.projection.address("/articles/plain-article/")
        self.assertRegex(address, r"^/articles/[0-9a-f]{8}/plain-article/$")
        self.assertIn(address, self.projection.text("sitemap-0.xml"))
        self.assertTrue(self.projection.has_page(address.rsplit("/", 2)[0] + "/"))

    def test_the_slug_only_address_is_not_a_page(self):
        self.assertNotIn("articles/plain-article/index.html", self.projection.files)


class NumberedCitations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        body = (
            "---\ntitle: Cited\nslug: cited\nblurb: A cited story.\ntags: [articles]\n"
            "citations:\n  lovelace1843:\n    type: article-journal\n    title: Notes on the Analytical Engine\n    author: [Ada Lovelace]\n"
            "    issued: {date-parts: [[1843]]}\n    URL: https://example.org/notes\n"
            "  nourl:\n    type: book\n    title: A Book With No Address\n    issued: {date-parts: [[1850]]}\n---\n"
            "An early claim [@lovelace1843; @nourl], and the same source again [@lovelace1843].\n\n::citations\n"
        )
        projection = support.project_directory(support.corpus_with({"articles/cited.md": body}))
        cls.html = projection.page("/articles/cited/")
        cls.raw = projection.raw_page("/articles/cited/")

    def test_a_marker_is_the_number_linked_to_the_references_entry(self):
        self.assertIn('<span class="citation"><a href="#citation-1">1</a></span><span class="citation"><a href="#citation-2">2</a></span>', self.html)
        self.assertEqual(self.html.count('<a href="#citation-1">1</a>'), 2)   # a source cited twice keeps one number
        self.assertNotIn("citation-author-date", self.html)
        self.assertNotRegex(re.sub(r"<[^>]+>", "", self.html), r"\(Lovelace, 1843\)")

    def test_the_list_has_a_heading_and_links_out_with_the_icon_and_a_spoken_new_tab_note(self):
        self.assertIn('<h2 id="references">References</h2><ol class="citationslist">', self.html)
        link = re.search(r'<a class="citation-external" href="https://example.org/notes" target="_blank" rel="noopener noreferrer">.*?</a>', self.html).group(0)
        self.assertIn('data-icon="external-link"', link)
        self.assertIn('aria-hidden="true"', link)
        self.assertIn("(opens in a new tab)", link)
        self.assertIn('<span class="papyrus-external-note">', link)   # the class that hides the note from sight survives the article's class map
        self.assertIn('class="papyrus-external-icon"', link)

    def test_the_icon_stays_with_the_last_character_of_the_address(self):
        self.assertRegex(self.raw, r'https://example\.org/note<span class="papyrus-external-tail">s<span class="papyrus-external-note"> \(opens in a new tab\)</span><svg')

    def test_a_citation_with_no_address_is_plain_text_without_an_icon(self):
        entry = re.search(r'<li id="citation-2">(.*?)</li>', self.html).group(1)
        self.assertIn("A Book With No Address", entry)
        self.assertNotIn("<a", entry)
        self.assertNotIn("<svg", entry)

    def test_the_page_links_papyruss_citation_stylesheet_and_the_site_does_not_repeat_it(self):
        self.assertIn("/css/papyrus-links.css", self.html)
        css = (support.WEB / "css" / "site-theme.css").read_text()
        self.assertNotIn('.citation::before', css)
        self.assertNotIn("papyrus-external-icon", css)


class RewrittenOutsideLinks(unittest.TestCase):
    def test_an_article_link_the_site_turns_into_a_product_site_address_gets_the_icon(self):
        body = "---\ntitle: Linked\nslug: linked\nblurb: A story that links a product.\ntags: [articles]\n---\nSee [Chatticus](/platform/chatticus/) and [our guide](/articles/other/).\n"
        projection = support.project_directory(support.corpus_with({"articles/linked.md": body, "platform/chatticus.mdx": "---\ntitle: Chatticus\nslug: chatticus\nblurb: Chat.\n---\nChat.\n"}))
        html = projection.page("/articles/linked/")
        article = re.search(r"<article\b.*</article>", html, re.S).group(0)
        self.assertRegex(article, r'<a href="https://chattic\.us/">Chatticus<svg[^>]*data-icon="external-link"')
        self.assertNotRegex(article, r'our guide<svg')


if __name__ == "__main__":
    unittest.main()
