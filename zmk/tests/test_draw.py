"""`scripts/draw.sh` renders the diagrams of either layout (run against stub yq, keymap and inkscape)."""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DRAWER = "docs/img/diagrams/keymap-drawer"

ROMAK_IMAGES = [
    "all", "shortcutcombos", "navcombos", "overview", "alphas", "cedil", "toggles", "shifted", "vim", "alpha1", "numbers", "symbols",
    "functions", "shortcuts", "mehs", "nav", "text", "media", "macros", "intellij", "vscode", "nvim", "mehs_excalidraw", "meh-morphs", "window",
]
# What Caster draws differently; the layout-independent diagrams are drawn once, for Romak.
CASTER_IMAGES = [
    "all", "overview", "alphas", "cedil", "shifted", "vim", "alpha1", "symbols", "mehs", "intellij", "vscode", "nvim", "mehs_excalidraw",
]


class DrawTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / "scripts").mkdir()
        for name in ("draw.sh", "draw-image.sh", "layout.sh"):
            shutil.copy(ROOT / "scripts" / name, self.root / "scripts" / name)
        (self.root / DRAWER).mkdir(parents=True)
        for path in (ROOT / DRAWER).glob("keymap-drawer*.yaml"):
            shutil.copy(path, self.root / DRAWER / path.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "tools.log"
        for tool in ("yq", "keymap", "inkscape"):
            (self.bin / tool).write_text(f'#!/bin/bash\nprintf "{tool} %s\\n" "$*" >> "{self.log}"\n')
            (self.bin / tool).chmod(0o755)

    def draw(self, *args):
        result = subprocess.run(
            ["bash", "scripts/draw.sh", *args], cwd=self.root, text=True, capture_output=True, env={"PATH": f"{self.bin}:/usr/bin:/bin"}
        )
        calls = self.log.read_text().splitlines() if self.log.exists() else []
        return result, calls

    @staticmethod
    def exports(calls):
        return [m.group(1) for line in calls if (m := re.search(r"--export-filename (\S+)", line))]

    def test_romak_is_the_default_and_keeps_its_png_paths(self):
        result, calls = self.draw()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.exports(calls), [f"docs/img/diagrams/{name}.png" for name in ROMAK_IMAGES])
        self.assertFalse([line for line in calls if "caster" in line])
        self.assertEqual(self.draw("--layout", "romak")[1], calls + calls)  # same calls again, appended to the log

    def test_caster_draws_what_differs_into_its_own_folder(self):
        result, calls = self.draw("--layout", "caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.exports(calls), [f"docs/img/diagrams/caster/{name}.png" for name in CASTER_IMAGES])

    def test_caster_merges_its_overlay_onto_the_romak_drawing_before_drawing(self):
        _, calls = self.draw("--layout", "caster")
        merge = calls[0]
        self.assertTrue(merge.startswith("yq -i .layers += load("), merge)
        self.assertIn(f"{DRAWER}/keymap-drawer-caster.yaml", merge)
        self.assertTrue(merge.endswith("tmp/keymap-drawer-caster.yaml"), merge)
        # the images are drawn from copies of that merged drawing, not from the Romak file
        self.assertEqual((self.root / "tmp/keymap-drawer.yaml").read_text(), (self.root / "tmp/keymap-drawer-caster.yaml").read_text())
        self.assertEqual(self.draw_sources(calls), {"tmp/keymap-drawer.yaml", "tmp/keymap-drawer-noseparatecombos.yaml"})

    @staticmethod
    def draw_sources(calls):
        return {line.split()[-1] for line in calls if line.startswith("keymap ")}

    def test_an_unknown_layout_is_rejected_before_any_tool_runs(self):
        result, calls = self.draw("--layout", "qwerty")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown layout", result.stderr)
        self.assertEqual(calls, [])


    def test_the_real_yq_merge_equals_the_merge_the_diagram_tests_read(self):
        """Runs draw.sh with the real yq (mikefarah, as in the toolchain container and CI); skipped where yq is another tool."""
        yq = shutil.which("yq")
        if not yq or "mikefarah" not in subprocess.run([yq, "--version"], text=True, capture_output=True).stdout:
            self.skipTest("mikefarah yq not installed")
        for tool in ("keymap", "inkscape"):
            (self.bin / tool).write_text("#!/bin/bash\nexit 0\n")
        (self.bin / "yq").unlink()
        (self.bin / "yq").symlink_to(yq)
        result, _ = self.draw("--layout", "caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        import test_diagrams

        drawn = yaml.safe_load((self.root / "tmp/keymap-drawer-caster.yaml").read_text())
        merged = test_diagrams.merged()
        self.assertEqual(drawn["layers"], merged["layers"])
        self.assertEqual(drawn["combos"], merged["combos"])


if __name__ == "__main__":
    unittest.main()
