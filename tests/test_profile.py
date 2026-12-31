from datetime import date
from pathlib import Path
import re
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from generate_metrics import summarize, render, THEMES

DAY = date(2026, 12, 31)


class ProfileTests(unittest.TestCase):
    def test_scope_and_recent_window(self):
        def repo(name, pushed="2026-12-31T10:00:00Z", **kwargs):
            return {"name": name, "language": "Shell", "pushed_at": pushed, **kwargs}
        repos = [
            repo("dqdq2608"),
            repo("fork", fork=True),
            repo("private", private=True),
            repo("archived", archived=True),
            repo("recent", pushed="2026-10-03T00:00:00Z"),
            repo("old", pushed="2026-10-02T23:59:59Z"),
            repo("future", pushed="2027-01-01T00:00:00Z"),
        ]
        self.assertEqual(summarize(repos, "dqdq2608", DAY), (4, 1, [("Shell", 4)]))

    def test_render_valid_xml_and_escaped_labels(self):
        for theme in THEMES:
            svg = render((4, 2, [("a&b", 2), ("C++", 1), ("Shell", 1)]), DAY, theme)
            root = ET.fromstring(svg)
            self.assertIn("svg", root.tag)
            self.assertIn("a&amp;b", svg)
            self.assertIn("UTC 2026-12-31", svg)

    def test_no_languages_and_grouped_languages(self):
        for theme in THEMES:
            self.assertIn("No detected", render((0, 0, []), DAY, theme))
            svg = render((10, 2, [("A", 4), ("B", 3), ("C", 1), ("D", 1), ("E", 1)]), DAY, theme)
            self.assertIn(">Other<", svg)
            ET.fromstring(svg)

    def test_readme_references_exist(self):
        md = (ROOT / "README.md").read_text()
        paths = re.findall(r'(?:src|srcset)="(assets/[^"]+)"', md)
        self.assertEqual(len(paths), 12)
        self.assertEqual(len(set(paths)), len(paths))
        for path in paths:
            p = ROOT / path
            self.assertTrue(p.is_file(), path)
            ET.parse(p)

    def test_featured_project_links(self):
        md = (ROOT / "README.md").read_text()
        for name, slug in [("claude-ai-workflow", "workflow"), ("nvim", "nvim"), ("dotfiles", "dotfiles")]:
            pattern = r'<a href="https://github.com/dqdq2608/' + re.escape(name) + r'">\s*<picture>.*?assets/project-' + slug + r'-dark\.svg'
            self.assertRegex(md, re.compile(pattern, re.DOTALL))
        self.assertIn("<details>", md)
        self.assertIn("assets/contribution-dark.svg", md)


if __name__ == "__main__":
    unittest.main()
