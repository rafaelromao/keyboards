"""Build-time layout selection and path isolation contracts."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HELPER = ROOT / "scripts/layout.sh"


def run_helper(script):
    return subprocess.run(
        ["bash", "-c", f"source {HELPER}; {script}"],
        text=True,
        capture_output=True,
    )


class LayoutHelperTests(unittest.TestCase):
    def test_romak_is_the_supported_default(self):
        result = run_helper("layout_validate romak")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_caster_is_rejected_as_unimplemented(self):
        result = run_helper("layout_validate caster")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("caster", result.stderr)
        self.assertIn("not implemented", result.stderr)
        self.assertIn("romak", result.stderr)

    def test_unknown_layout_is_rejected(self):
        result = run_helper("layout_validate qwerty")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown layout", result.stderr)
        self.assertIn("qwerty", result.stderr)

    def test_missing_layout_is_rejected(self):
        result = run_helper("layout_validate")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing layout value", result.stderr)

    def test_romak_has_no_path_suffix(self):
        result = run_helper("layout_suffix romak")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_non_default_layout_has_an_isolated_path_suffix(self):
        result = run_helper("layout_suffix caster")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "-caster")


class ZmkLayoutTests(unittest.TestCase):
    """Run zmk.sh against stub git/west so selection is observed without a build."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/zmk.sh", self.root / "scripts/zmk.sh")
        shutil.copy(HELPER, self.root / "scripts/layout.sh")
        (self.root / "modules/zmkfirmware/zmk").mkdir(parents=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.logs = self.root / "logs"
        self.logs.mkdir()
        (self.bin / "git").write_text(
            "#!/bin/bash\n"
            'printf "git %s\\n" "$*" >> "$STUB_LOG_DIR/git.log"\n'
            "case \"$1\" in\n"
            "  rev-parse) printf 'deadbeef\\n' ;;\n"
            "  symbolic-ref) exit 1 ;;\n"
            "esac\n"
            "exit 0\n"
        )
        (self.bin / "west").write_text(
            "#!/bin/bash\n"
            'printf "west %s\\n" "$*" >> "$STUB_LOG_DIR/west.log"\n'
            "if [[ \"$1\" == \"build\" ]]; then\n"
            "  previous=\"\"\n"
            "  for argument in \"$@\"; do\n"
            "    if [[ \"$previous\" == \"--build-dir\" ]]; then\n"
            "      mkdir -p \"$argument/zephyr\"\n"
            "      : > \"$argument/zephyr/zmk.uf2\"\n"
            "    fi\n"
            "    previous=\"$argument\"\n"
            "  done\n"
            "fi\n"
            "exit 0\n"
        )
        for command in ("git", "west"):
            (self.bin / command).chmod(0o755)

    def tearDown(self):
        self.directory.cleanup()

    def run_zmk(self, *args):
        for log in ("west.log", "git.log"):
            (self.logs / log).unlink(missing_ok=True)
        result = subprocess.run(
            ["bash", "scripts/zmk.sh", *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            env={
                **os.environ,
                "PATH": f"{self.bin}:{os.environ['PATH']}",
                "STUB_LOG_DIR": str(self.logs),
            },
        )
        west = (self.logs / "west.log").read_text() if (self.logs / "west.log").exists() else ""
        git = (self.logs / "git.log").read_text() if (self.logs / "git.log").exists() else ""
        artifacts = sorted(path.name for path in (self.root / "build/artifacts").glob("*.uf2"))
        return result, west, git, artifacts

    def test_default_build_and_explicit_romak_are_equivalent(self):
        default, default_west, default_git, default_artifacts = self.run_zmk("rafaelromao/diamond", "cl")
        explicit, explicit_west, explicit_git, explicit_artifacts = self.run_zmk(
            "--layout", "romak", "rafaelromao/diamond", "cl"
        )
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(explicit.returncode, 0, explicit.stderr)
        self.assertEqual(explicit_west, default_west)
        self.assertEqual(explicit_git, default_git)
        self.assertEqual(explicit_artifacts, default_artifacts)
        self.assertEqual(default_artifacts, ["diamond_central_left-zmk.uf2"])
        self.assertIn("Layout: romak", default.stdout)
        self.assertIn("Layout: romak", explicit.stdout)

    def test_selector_forms_are_accepted_before_and_after_positionals(self):
        forms = [
            ("rafaelromao/diamond", "cl", "--layout", "romak"),
            ("rafaelromao/diamond", "cl", "--layout=romak"),
            ("rafaelromao/diamond", "cl", "-l", "romak"),
            ("--layout", "romak", "rafaelromao/diamond", "cl"),
        ]
        expected = self.run_zmk("rafaelromao/diamond", "cl")[1]
        for args in forms:
            with self.subTest(args=args):
                result, west, _, artifacts = self.run_zmk(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(west, expected)
                self.assertEqual(artifacts, ["diamond_central_left-zmk.uf2"])

    def test_caster_fails_before_any_build_side_effect(self):
        result, west, git, artifacts = self.run_zmk("rafaelromao/diamond", "cl", "--layout", "caster")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("caster", result.stderr)
        self.assertIn("not implemented", result.stderr)
        self.assertEqual(west, "")
        self.assertEqual(git, "")
        self.assertEqual(artifacts, [])

    def test_unknown_and_missing_layouts_fail_before_any_build_side_effect(self):
        for args, message in (
            (("rafaelromao/diamond", "cl", "--layout", "qwerty"), "Unknown layout"),
            (("--layout",), "Missing layout value"),
            (("--layout=",), "Missing layout value"),
        ):
            with self.subTest(args=args):
                result, west, git, artifacts = self.run_zmk(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertEqual(west, "")
                self.assertEqual(git, "")
                self.assertEqual(artifacts, [])

    def test_usage_documents_the_selector(self):
        result = subprocess.run(
            ["bash", "scripts/zmk.sh", "-h"], cwd=self.root, text=True, capture_output=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--layout", result.stdout)
        self.assertIn("romak", result.stdout)


if __name__ == "__main__":
    unittest.main()
