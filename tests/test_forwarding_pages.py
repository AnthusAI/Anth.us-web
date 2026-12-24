"""The forwarding pages of the old exact addresses (bin/write_forwarding_pages.py, PPY-f1df00)."""
import json
import sys
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY / "bin"))

import write_forwarding_pages as forwarding  # noqa: E402


class ForwardingPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.legacy, cls.patterns = forwarding.load()

    def test_the_committed_pages_are_what_the_script_writes(self):
        self.assertEqual(forwarding.main(["--check"]), 0, "run python3 bin/write_forwarding_pages.py and commit the result")

    def test_every_old_page_address_is_answered_by_a_pattern_or_a_page_or_is_retired(self):
        for source, target in forwarding.exact_rules(self.legacy).items():
            if source.startswith("/static/"):
                continue  # image files, not pages
            if target in forwarding.RETIRED_TARGETS:
                continue
            if forwarding.resolve(self.patterns, source) == target:
                continue
            directory = source[: source.rindex("/") + 1]
            page = forwarding.path_of(directory)
            self.assertTrue(page.is_file(), f"{source} -> {target} has no pattern and no forwarding page")
            self.assertIn(target if target.startswith("http") else forwarding.PRODUCTION + target, page.read_text(encoding="utf-8"))

    def test_a_forwarding_page_never_sits_where_the_site_renders_a_page(self):
        projection = json.loads((forwarding.WEB / "projection.json").read_text(encoding="utf-8"))
        rendered = {entry["path"].strip("/") for entry in projection["pages"]}
        rendered |= {section["base"].strip("/") for section in projection["urls"]["sections"].values()}
        rendered |= {"posts", "tags", "platform", "articles", "index.html", "404.html"}
        for page in forwarding.existing():
            relative = page.parent.relative_to(forwarding.STATIC_ROOT).as_posix()
            self.assertNotIn(relative, rendered, relative)
            self.assertNotEqual(relative.split("/")[0], "assets", relative)
            segments = relative.split("/")
            if segments[0] in {"articles", "platform"} and len(segments) > 1:  # a Story's own address is its 8-hex id
                self.assertNotRegex(segments[1], r"^[0-9a-f]{8}$", relative)

    def test_the_old_blog_listing_and_tag_addresses_resolve_by_pattern_at_the_edge(self):
        """The edge answers only pattern rules (first match wins), so these old addresses must be reachable by them."""
        for source, target in (("/blog/", "/articles/"), ("/blog/index.html", "/articles/"), ("/blog/page/1/", "/articles/"),
                               ("/blog/page/1/index.html", "/articles/"), ("/blog/page/2/", "/articles/page/2/"),
                               ("/blog/solutions/", "/tags/solutions/"), ("/blog/research/index.html", "/tags/research/"),
                               ("/blog/reading/", "/tags/reading/"), ("/blog/posts/", "/tags/posts/"),
                               ("/blog/plain-article/", "/articles/plain-article/"),
                               ("/posts/3/", "/posts/page/3/"), ("/posts/1/", "/posts/")):
            self.assertEqual(forwarding.resolve(self.patterns, source), target, source)


if __name__ == "__main__":
    unittest.main()
