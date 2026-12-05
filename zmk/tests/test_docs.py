"""The documentation of both layouts is reachable, its references resolve and its diagrams exist."""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
DOCS = [
    "readme.md",
    "docs/index.md",
    "docs/magic-caster-alt-repeat-benchmark.md",
    "docs/magic-caster-chords.md",
    "docs/magic-caster-validation.md",
    "editors/README.md",
    "zmk/tests/README.md",
]
CASTER_PNGS = sorted(path.name for path in (ROOT / "docs/img/diagrams/caster").glob("*.png"))


def text(name):
    return (ROOT / name).read_text()


def references(markdown):
    """Targets of markdown links and images and of html src/href attributes."""
    found = re.findall(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", markdown)
    return found + re.findall(r"""(?:src|href)=["']([^"']+)["']""", markdown)


def slug(heading):
    """GitHub's anchor for a heading."""
    words = re.sub(r"[^\w\- ]", "", heading.strip().lower().replace("`", ""))
    return words.replace(" ", "-")


def anchors(markdown):
    return {slug(match) for match in re.findall(r"^#{1,6}\s+(.+?)\s*$", markdown, re.M)}


class ReferenceTests(unittest.TestCase):
    def test_every_relative_link_and_image_resolves(self):
        for name in DOCS:
            for target in references(text(name)):
                if re.match(r"(https?:|mailto:)", target):
                    continue
                path, _, anchor = target.partition("#")
                with self.subTest(doc=name, target=target):
                    resolved = (ROOT / name).parent / unquote(path) if path else ROOT / name
                    self.assertTrue(resolved.exists(), f"{target} does not exist")
                    if anchor and resolved.suffix == ".md":
                        self.assertIn(anchor, anchors(resolved.read_text()))


class BothLayoutsTests(unittest.TestCase):
    def test_every_caster_diagram_is_shown_somewhere(self):
        shown = "".join(text(name) for name in ("readme.md", "docs/index.md", "editors/README.md"))
        self.assertTrue(CASTER_PNGS)
        for png in CASTER_PNGS:
            with self.subTest(png=png):
                self.assertIn(f"diagrams/caster/{png}", shown)

    def test_readme_and_site_describe_both_layouts_and_keep_romak_the_default(self):
        for name in ("readme.md", "docs/index.md"):
            doc = text(name)
            with self.subTest(doc=name):
                self.assertIn("Magic Romak", doc)
                self.assertIn("Magic Caster", doc)
                self.assertRegex(doc, r"(?i)romak[^\n]{0,80}default|default[^\n]{0,80}romak")
                self.assertIn("--layout caster", doc)

    def test_readme_documents_selection_artifacts_and_flashing(self):
        readme = text("readme.md")
        for needle in ("--layout romak", "-caster-zmk.uf2", "_rafaelromao-caster.hex", "Flashing", "scripts/draw.sh"):
            with self.subTest(needle=needle):
                self.assertIn(needle, readme)

    def test_the_decisions_the_benchmark_chords_and_validation_are_discoverable(self):
        for name in ("readme.md", "docs/index.md"):
            doc = text(name)
            for page in ("magic-caster-alt-repeat-benchmark.md", "magic-caster-chords.md", "magic-caster-validation.md"):
                with self.subTest(doc=name, page=page):
                    self.assertIn(page, doc)

    def test_the_site_separates_tap_hold_one_shot_and_adaptive_behaviors(self):
        site = text("docs/index.md")
        for term in ("**Tap**", "**Hold**", "**One shot**", "**Adaptive**"):
            with self.subTest(term=term):
                self.assertIn(term, site)

    def test_the_validation_report_records_the_hud_result_and_its_downstream_blocker(self):
        hud = text("docs/magic-caster-validation.md").split("## HUD")[1].split("\n## ")[0].lower()
        for needle in ("positions", "layer ids", "keymap-drawer.yaml", "downstream"):
            with self.subTest(needle=needle):
                self.assertIn(needle, hud)

    def test_the_test_readme_names_the_diagram_checks(self):
        readme = text("zmk/tests/README.md")
        for name in ("test_diagrams.py", "test_draw.py", "test_docs.py"):
            with self.subTest(test=name):
                self.assertIn(name, readme)


if __name__ == "__main__":
    unittest.main()
