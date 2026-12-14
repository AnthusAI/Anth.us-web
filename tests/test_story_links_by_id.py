"""Every link to a Story names it by its id (the projector's address), never by its slug.

Gherkin (the executable check of the bug "the home page links a Story by /articles/<slug>/"):

  Scenario: The home page, the articles index and an article link Stories by id
    Given the site's projection.json sets urls.storyAddress to "id"
    When the home page, /articles/, /platform/ and an article page are projected
    Then every href to an article or a platform Story is /<base>/<id>/<slug>/, and none is /<base>/<slug>/ or /blog/<slug>/
"""
import re
import unittest

import support

ID = re.compile(r"^[0-9a-f]{8}$")
NOT_STORIES = {"page", "tags", "index.html"}


def story_hrefs(html):
    for href in support.anchors(html):
        path = href.split("#", 1)[0].split("?", 1)[0]
        match = re.fullmatch(r"/(articles|platform|blog)/([^/]+)/(?:[^/]+/)?", path)
        if match and match.group(2) not in NOT_STORIES:
            yield href, match.group(1), match.group(2)


class StoryLinksById(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projection = support.project_fixture()

    def test_no_page_links_a_story_by_its_slug(self):
        checked = 0
        slugs = set()
        for key in self.projection.files:
            if re.fullmatch(r"(?:articles|platform)/[0-9a-f]{8}/index\.html", key):
                found = re.search(r'rel="canonical" href="[^"]*/[0-9a-f]{8}/([^/"]+)/"', self.projection.text(key))
                slugs.add(found.group(1) if found else "")
        pages = ["/", "/articles/", "/platform/", "/ai-solutions/", "/tags/ai/", self.projection.address("/articles/plain-article/")]
        for path in pages:
            if not self.projection.has_page(path):
                continue
            for href, base, first in story_hrefs(self.projection.page(path)):
                if not ID.match(first) and first not in slugs:
                    continue   # a name no Story of the fixture has (an authored page's old link): nothing to name by id
                checked += 1
                self.assertNotEqual(base, "blog", f"{path} links {href}")
                self.assertRegex(first, ID, f"{path} links the Story {href} by its slug")
        self.assertGreater(checked, 5)

    def test_the_card_of_a_story_links_its_id_address(self):
        address = self.projection.address("/articles/plain-article/")
        self.assertIn(f'href="{address}"', self.projection.page("/articles/"))


if __name__ == "__main__":
    unittest.main()
