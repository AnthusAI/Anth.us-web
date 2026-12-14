"""Stories are addressed by id, and a citation marker reads as author and year.

Gherkin (the executable check of PPY-326f67):

  Scenario: A Story's address is its id
    Given the site's projection.json sets urls.storyAddress to "id"
    When a Story is projected
    Then its page is stored at <base>/<id>/index.html, its canonical link names /<base>/<id>/<slug>/, and the sitemap lists that address

  Scenario: A citation marker reads as author and year
    Given the site's projection.json sets citations.inline to "author-date"
    When a Story with a [@key] marker and a bibliography entry is projected
    Then the marker reads "(Author, Year)" and not a bracketed number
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
        self.assertEqual(settings["citations"]["inline"], "author-date")

    def test_a_story_is_stored_at_its_id_and_its_canonical_link_names_the_id_and_slug(self):
        address = self.projection.address("/articles/plain-article/")
        self.assertRegex(address, r"^/articles/[0-9a-f]{8}/plain-article/$")
        self.assertIn(address, self.projection.text("sitemap-0.xml"))
        self.assertTrue(self.projection.has_page(address.rsplit("/", 2)[0] + "/"))

    def test_the_slug_only_address_is_not_a_page(self):
        self.assertNotIn("articles/plain-article/index.html", self.projection.files)


class AuthorDateCitations(unittest.TestCase):
    def test_a_marker_reads_as_author_and_year(self):
        body = (
            "---\ntitle: Cited\nslug: cited\nblurb: A cited story.\ntags: [articles]\n"
            "citations:\n  lovelace1843:\n    type: article-journal\n    title: Notes on the Analytical Engine\n    author: [Ada Lovelace]\n"
            "    issued: {date-parts: [[1843]]}\n---\n"
            "An early claim [@lovelace1843].\n\n::citations\n"
        )
        projection = support.project_directory(support.corpus_with({"articles/cited.md": body}))
        html = projection.page("/articles/cited/")
        self.assertNotIn(">[1]<", html)
        self.assertRegex(re.sub(r"<[^>]+>", "", html), r"\(Lovelace, 1843\)")


if __name__ == "__main__":
    unittest.main()
