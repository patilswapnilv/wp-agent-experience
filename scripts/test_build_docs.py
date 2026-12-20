import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from build_docs import build_docs, kit_markdown, render_markdown


class HandbookTests(unittest.TestCase):
    def test_heading_ids_do_not_collide_with_existing_suffixes_or_page_id(self):
        text = "# A\n# A\n# A-1\n# A\n# Main\n"
        html, toc = render_markdown(Path.cwd(), "README.md", "docs/test.html", {}, text)
        for anchor in ("a", "a-1", "a-1-1", "a-2", "main-1"):
            self.assertEqual(html.count(f'id="{anchor}"'), 1)
            self.assertEqual(toc.count(f'href="#{anchor}"'), 1)
        self.assertNotIn('id="main"', html)

    def test_hub_route_cannot_be_overwritten_by_manifest(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "site").mkdir()
            (root / "site/docs-manifest.json").write_text(json.dumps({"Guides": {"docs/index.md": "Clash"}}))
            with self.assertRaisesRegex(ValueError, "not reserved"):
                build_docs(root, root / "out")

    def test_kit_rewrites_only_missing_destinations(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tools").mkdir()
            source = (
                '[Guide](./docs/guide.md#intro) [Missing](./LICENSE "License")\n'
                '[Tool directory](./tools/) [Guide folder](./docs/) [Anchor](#top)\n'
                '[Reference][cap]\n\n[cap]: <registry/data.json?format=raw#key>\n\n'
                '`[Example](./LICENSE)`\n\n'
                '```md\n[Example](./LICENSE)\n```\n'
            )
            actual = kit_markdown(root, "README.md", source, {"README.md", "docs/guide.md", "docs/README.md"})
            expected = (source
                .replace('[Missing](./LICENSE', '[Missing](https://github.com/patilswapnilv/wp-agent-experience/blob/main/LICENSE')
                .replace('[Tool directory](./tools/)', '[Tool directory](https://github.com/patilswapnilv/wp-agent-experience/tree/main/tools)')
                .replace('[Guide folder](./docs/)', '[Guide folder](docs/README.md)')
                .replace('<registry/data.json?format=raw#key>',
                         '<https://github.com/patilswapnilv/wp-agent-experience/blob/main/registry/data.json?format=raw#key>'))
            self.assertEqual(actual, expected)

    def test_kit_preserves_unmodified_text(self):
        s = "No links here.\n\n[Local](#scroll) and [External](https://example.com/).\n"
        self.assertEqual(kit_markdown(Path.cwd(), "README.md", s, {"README.md"}), s)
