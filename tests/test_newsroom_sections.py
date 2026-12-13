"""An article saved in a newsroom Section is an article of the site, wherever it was filed."""
import unittest

import support

NEWSROOM_SECTIONS = ("agent-security", "agent-engineering", "models-and-evaluation", "work-and-judgment")


def article_text(title):
    return f"---\ntitle: {title}\nslug: filed-in-a-section\ndate: '2026-12-13'\nstate: published\ntype: article\n---\nBody of the article.\n"


class NewsroomSectionArticles(unittest.TestCase):
    def test_an_article_in_each_newsroom_section_gets_an_article_page_and_a_card(self):
        for section in NEWSROOM_SECTIONS:
            with self.subTest(section=section):
                content = support.corpus_with({f"{section}/filed-in-a-section.md": article_text("Filed In A Section")})
                projection = support.project_directory(content)
                self.assertTrue(projection.has_page("/articles/filed-in-a-section/"))
                self.assertIn("Filed In A Section", projection.page("/articles/"))


if __name__ == "__main__":
    unittest.main()
